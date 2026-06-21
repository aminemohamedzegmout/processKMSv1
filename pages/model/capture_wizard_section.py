import tkinter as tk
from tkinter import ttk, messagebox

from services.database_compat import (
    ROLES,
    compute_next_review_date,
    get_access_groups,
    get_all_employees,
    get_knowledge_asset,
    get_process_catalog,
    insert_knowledge_asset,
    log_audit,
    normalize_role,
    update_adr_content,
    update_aar_content,
    update_checklist_content,
    update_faq_content,
    update_ka_content,
    update_knowledge_asset_status,
    update_sop_content,
)
from governance import can_submit_asset_for_review
from policy.rbac import CLASSIFICATIONS
from services.workflows.process_wizard import process_wizard_auto_number
from ui_components.design_system import create_help_button
from ui_shared.shared_ui import compute_missing_prereqs, set_tooltip

from ui_components.scrollable_frame import ScrollableFrame

PADX, PADY = 12, 8

# Visual tokens for the wizard step list
WIZARD_ICON_DONE = '✓'
WIZARD_ICON_CURRENT = '▶'
WIZARD_ICON_FUTURE = '○'
WIZARD_COLOR_DONE = '#198754'
WIZARD_COLOR_CURRENT = '#0d6efd'
WIZARD_COLOR_FUTURE = '#94a3b8'

# Asset type catalog used by the descriptive cards on Capture Wizard step 1.
CAPTURE_ASSET_TYPE_CATALOG = [
    ('KA', '📖', 'Knowledge Article',
     'General informational content covering a topic in depth.',
     'tutorials, references, troubleshooting guides'),
    ('ADR', '🎯', 'Decision Record',
     'Captures an important choice and the reasoning behind it.',
     'architecture decisions, vendor selection, policy changes'),
    ('SOP', '📋', 'Standard Procedure (SOP)',
     'Step-by-step instructions for routine tasks.',
     'operational procedures, compliance workflows'),
    ('FAQ', '❓', 'FAQ — Frequently Asked Question',
     'Common question with its answer.',
     'quick answers to recurring user questions'),
    ('CHECKLIST', '✅', 'Checklist / Procedure List',
     'Verification or compliance list of items to confirm.',
     'pre-flight checks, audit readiness'),
    ('AAR', '💡', 'Lessons Learned (After-Action Review)',
     'Insights captured after an event or project.',
     'post-incident reviews, project retrospectives'),
]


class CaptureWizardSectionMixin:
    def _wizard_blank_draft(self):
        return {
            'asset_type': 'KA',
            'title': '', 'classification': 'Internal', 'access_group': 'None',
            'tags': '', 'acronyms': '', 'synonyms': '', 'process': '',
            'owner': '', 'validator': '', 'effective_date': '', 'review_frequency_months': '', 'next_review_date': '',
            'content': {
                # KA fields
                'problem': '', 'symptoms': '', 'environment': '', 'root_cause': '', 'resolution_steps': '', 'workarounds': '', 'verification': '', 'references': '',
                # ADR fields
                'context': '', 'decision': '', 'rationale': '', 'options_considered': '', 'consequences': '',
                # SOP fields
                'purpose': '', 'scope': '', 'responsibilities': '', 'procedure_steps': '',
                # FAQ fields
                'question': '', 'answer': '', 'category': '', 'related_assets': '',
                # CHECKLIST fields
                'checklist_title': '', 'checklist_items': '', 'checklist_context': '',
                # AAR fields
                'event_description': '', 'what_was_planned': '', 'what_happened': '', 'lessons_learned': '', 'recommendations': '',
            }
        }

    def _build_wizard_shell(self, parent, title, steps, on_back, on_next, on_save, on_submit, on_cancel,
                            intro_lines=None, total_steps=None):
        """Build the wizard chrome (left step panel + right content panel + bottom bar).

        ``intro_lines`` is a list of plain strings shown in the intro card above the
        form. ``total_steps`` lets the progress indicator know how many steps the
        wizard has (defaults to len(steps)).
        """
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        # Outer container card (PART 10): subtle border + padding so the wizard
        # reads as a focused, contained workflow.
        wizard = ttk.Frame(parent, style='Card.TFrame', padding=18)
        wizard.grid(row=0, column=0, sticky='nsew', padx=PADX, pady=PADY)
        wizard.grid_rowconfigure(0, weight=1)
        wizard.grid_columnconfigure(0, weight=0, minsize=260)
        wizard.grid_columnconfigure(1, weight=1)

        step_panel = ttk.Frame(wizard, style='Card.TFrame', padding=12, width=260)
        step_panel.grid(row=0, column=0, sticky='ns', padx=(0, 12), pady=(0, 10))
        step_panel.grid_propagate(False)
        step_panel.grid_columnconfigure(0, weight=1)
        ttk.Label(step_panel, text=title, style='Title.TLabel').grid(row=0, column=0, sticky='w', pady=(0, 8))

        # Progress bar + percentage caption (PART 1).
        total_steps = int(total_steps or len(steps))
        progress_caption_var = tk.StringVar(value='')
        ttk.Label(step_panel, textvariable=progress_caption_var, style='Muted.TLabel').grid(row=1, column=0, sticky='w', pady=(0, 2))
        progress_bar = ttk.Progressbar(step_panel, orient='horizontal', mode='determinate', maximum=100, length=220)
        progress_bar.grid(row=2, column=0, sticky='ew', pady=(0, 10))

        # Step rows with icon + name (PART 1). Each row is a small frame so the
        # icon and label can be coloured independently.
        step_list_frame = ttk.Frame(step_panel)
        step_list_frame.grid(row=3, column=0, sticky='nw')
        step_list_frame.grid_columnconfigure(1, weight=1)
        step_rows = []
        for i, name in enumerate(steps, start=1):
            row_frame = ttk.Frame(step_list_frame)
            row_frame.grid(row=i, column=0, sticky='w', pady=3)
            icon_lbl = tk.Label(row_frame, text=WIZARD_ICON_FUTURE, fg=WIZARD_COLOR_FUTURE, bd=0, padx=0, pady=0)
            icon_lbl.grid(row=0, column=0, sticky='w', padx=(0, 6))
            name_lbl = tk.Label(row_frame, text=name, fg=WIZARD_COLOR_FUTURE, bd=0, padx=0, pady=0, anchor='w', justify='left')
            name_lbl.grid(row=0, column=1, sticky='w')
            step_rows.append({'frame': row_frame, 'icon': icon_lbl, 'name': name_lbl, 'text': name})

        content_panel = ttk.Frame(wizard, style='Card.TFrame', padding=12)
        content_panel.grid(row=0, column=1, sticky='nsew', pady=(0, 10))
        content_panel.grid_rowconfigure(2, weight=1)
        content_panel.grid_columnconfigure(0, weight=1)

        # Wizard intro card (PART 2).
        intro_frame = None
        if intro_lines:
            intro_frame = ttk.Frame(content_panel, style='Card.TFrame', padding=10)
            intro_frame.grid(row=0, column=0, sticky='ew', pady=(0, 10))
            for idx, line in enumerate(intro_lines):
                lbl = ttk.Label(intro_frame, text=line, justify='left', wraplength=600)
                lbl.grid(row=idx, column=0, sticky='w', pady=(0, 2))

        heading_var = tk.StringVar(value='')
        ttk.Label(content_panel, textvariable=heading_var, style='Subtitle.TLabel').grid(row=1, column=0, sticky='w', pady=(0, 8))

        content_scroll = ScrollableFrame(content_panel)
        content_scroll.grid(row=2, column=0, sticky='nsew')
        content_scroll.content.grid_rowconfigure(0, weight=1)
        content_scroll.content.grid_columnconfigure(0, weight=1)

        bottom_bar = ttk.Frame(wizard, style='Card.TFrame', padding=10)
        bottom_bar.grid(row=1, column=0, columnspan=2, sticky='ew')
        bottom_bar.grid_columnconfigure(0, weight=1)

        error_var = tk.StringVar(value='')
        ttk.Label(bottom_bar, textvariable=error_var, style='Muted.TLabel').grid(row=0, column=0, sticky='w')

        action_wrap = ttk.Frame(bottom_bar)
        action_wrap.grid(row=0, column=1, sticky='e')

        nav = ttk.Frame(action_wrap)
        nav.grid(row=0, column=0, sticky='e', padx=(0, 8))
        btn_back = ttk.Button(nav, text=self.tr('model.capture_wizard.btn.back', default='Back'), command=on_back)
        btn_back.grid(row=0, column=0, padx=(0, 4))
        btn_next = ttk.Button(nav, text=self.tr('model.capture_wizard.btn.next', default='Next'), command=on_next)
        btn_next.grid(row=0, column=1)

        primary = ttk.Frame(action_wrap)
        primary.grid(row=0, column=1, sticky='e')
        btn_save = ttk.Button(primary, text=self.tr('model.capture_wizard.btn.save_draft', default='Save Draft'), command=on_save)
        btn_save.grid(row=0, column=0, padx=(0, 4))
        btn_submit = ttk.Button(primary, text=self.tr('model.capture_wizard.btn.save_submit', default='Save & Submit'), command=on_submit)
        btn_submit.grid(row=0, column=1, padx=(0, 4))
        btn_cancel = ttk.Button(primary, text=self.tr('model.capture_wizard.btn.cancel', default='Cancel'), command=on_cancel)
        btn_cancel.grid(row=0, column=2)

        # Tooltips on action buttons (PART 7).
        set_tooltip(btn_save, self.tr('wizard.v2.tooltip.save_draft',
                                      default='Save your progress and close. You can resume from My Tasks.'))
        set_tooltip(btn_submit, self.tr('wizard.v2.tooltip.save_submit',
                                        default='Save and submit for review. Editors will not be able to edit during review.'))
        set_tooltip(btn_cancel, self.tr('wizard.v2.tooltip.cancel',
                                        default='Discard all changes and close the wizard.'))
        set_tooltip(btn_back, self.tr('wizard.v2.tooltip.back', default='Go back to the previous step.'))
        set_tooltip(btn_next, self.tr('wizard.v2.tooltip.next', default='Go to the next step.'))

        return {
            'step_rows': step_rows,
            'progress_bar': progress_bar,
            'progress_caption_var': progress_caption_var,
            'total_steps': total_steps,
            'intro_frame': intro_frame,
            'heading_var': heading_var,
            'content_scroll': content_scroll,
            'error_var': error_var,
            'btn_back': btn_back,
            'btn_next': btn_next,
            'btn_save': btn_save,
            'btn_submit': btn_submit,
            'btn_cancel': btn_cancel,
        }

    def _wizard_update_step_progress(self, step_rows, total_steps, progress_bar, progress_caption_var,
                                     current_step):
        """Refresh the step list visuals + progress bar to reflect ``current_step``."""
        if total_steps <= 0:
            return
        for i, row in enumerate(step_rows, start=1):
            try:
                if i < current_step:
                    row['icon'].configure(text=WIZARD_ICON_DONE, fg=WIZARD_COLOR_DONE,
                                          font=('TkDefaultFont', 9, 'normal'))
                    row['name'].configure(text=row['text'], fg=WIZARD_COLOR_DONE,
                                          font=('TkDefaultFont', 9, 'overstrike'))
                elif i == current_step:
                    row['icon'].configure(text=WIZARD_ICON_CURRENT, fg=WIZARD_COLOR_CURRENT,
                                          font=('TkDefaultFont', 9, 'bold'))
                    row['name'].configure(text=row['text'], fg=WIZARD_COLOR_CURRENT,
                                          font=('TkDefaultFont', 9, 'bold'))
                else:
                    row['icon'].configure(text=WIZARD_ICON_FUTURE, fg=WIZARD_COLOR_FUTURE,
                                          font=('TkDefaultFont', 9, 'normal'))
                    row['name'].configure(text=row['text'], fg=WIZARD_COLOR_FUTURE,
                                          font=('TkDefaultFont', 9, 'normal'))
            except (tk.TclError, RuntimeError):
                pass
        try:
            pct = int(round((current_step / float(total_steps)) * 100))
            progress_bar.configure(value=pct)
            progress_caption_var.set(self.tr(
                'wizard.v2.progress_caption',
                default='Step {current} of {total} — {pct}% complete',
                current=current_step, total=total_steps, pct=pct,
            ))
        except (tk.TclError, RuntimeError):
            pass

    def _wizard_help_icon(self, parent, key, default_text):
        """Build a small ``?`` button that pops up a help message when clicked."""
        text = self.tr(key, default=default_text)

        def _show(_event=None):
            try:
                messagebox.showinfo(
                    self.tr('wizard.v2.help.dialog_title', default='Help'),
                    text,
                    parent=parent.winfo_toplevel(),
                )
            except Exception:
                messagebox.showinfo(self.tr('wizard.v2.help.dialog_title', default='Help'), text)

        btn = create_help_button(parent, on_click=_show, size='tiny')
        set_tooltip(btn, text)
        return btn

    def _wizard_field_label(self, parent, label_text, help_key=None, help_default=None, required=False):
        """Build a label cell that includes the field label, optional ``*`` marker
        and an optional ``?`` help-icon button.
        """
        cell = ttk.Frame(parent)
        cell.grid_columnconfigure(0, weight=0)
        cell.grid_columnconfigure(1, weight=0)
        cell.grid_columnconfigure(2, weight=0)
        display = label_text + (' *' if required else '')
        ttk.Label(cell, text=display).grid(row=0, column=0, sticky='e')
        if help_key:
            help_btn = self._wizard_help_icon(cell, help_key, help_default or '')
            help_btn.grid(row=0, column=1, sticky='w', padx=(4, 0))
        return cell

    def _wizard_has_unsaved_changes(self):
        return bool(getattr(self, '_wizard_dirty', False) or getattr(self, '_process_wizard_dirty', False))

    def _wizard_confirm_leave(self):
        """PART 9 — confirm before leaving the wizard with unsaved changes.

        Returns True if the navigation may proceed, False if the user chose
        to stay. ``Save as Draft`` triggers the appropriate wizard's save flow.
        """
        if not self._wizard_has_unsaved_changes():
            return True
        title = self.tr('wizard.v2.leave.title', default='Unsaved changes')
        message = self.tr(
            'wizard.v2.leave.message',
            default=(
                'You have unsaved changes. Are you sure you want to leave? '
                'Your work will be lost.'
            ),
        )
        save_label = self.tr('wizard.v2.leave.btn.save', default='Save as Draft')
        discard_label = self.tr('wizard.v2.leave.btn.discard', default='Discard and Leave')
        stay_label = self.tr('wizard.v2.leave.btn.stay', default='Stay')

        # Custom three-button dialog (messagebox can only show 2-3 stock buttons).
        try:
            top = self.winfo_toplevel()
        except Exception:
            top = None
        dlg = tk.Toplevel(top) if top is not None else tk.Toplevel()
        dlg.title(title)
        dlg.transient(top) if top is not None else None
        dlg.grab_set()
        ttk.Label(dlg, text=message, wraplength=420, justify='left').pack(padx=18, pady=(18, 12), anchor='w')
        button_row = ttk.Frame(dlg)
        button_row.pack(padx=18, pady=(0, 14), anchor='e')
        result = {'choice': 'stay'}

        def _choose(value):
            result['choice'] = value
            try:
                dlg.grab_release()
            except Exception:
                pass
            dlg.destroy()

        ttk.Button(button_row, text=save_label, command=lambda: _choose('save')).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(button_row, text=discard_label, command=lambda: _choose('discard')).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(button_row, text=stay_label, command=lambda: _choose('stay')).grid(row=0, column=2)
        dlg.protocol('WM_DELETE_WINDOW', lambda: _choose('stay'))
        try:
            dlg.update_idletasks()
            if top is not None:
                px, py = top.winfo_rootx(), top.winfo_rooty()
                pw, ph = top.winfo_width(), top.winfo_height()
                dw, dh = dlg.winfo_width(), dlg.winfo_height()
                dlg.geometry(f'+{px + (pw - dw) // 2}+{py + (ph - dh) // 3}')
        except Exception:
            pass
        dlg.wait_window()

        choice = result['choice']
        if choice == 'stay':
            return False
        if choice == 'save':
            if getattr(self, '_wizard_dirty', False) and hasattr(self, '_wizard_save_draft'):
                self._wizard_save_draft()
            if getattr(self, '_process_wizard_dirty', False) and hasattr(self, '_process_wizard_save_draft'):
                self._process_wizard_save_draft()
            # Save flow already clears the dirty flags.
            return True
        # discard
        self._wizard_dirty = False
        self._process_wizard_dirty = False
        return True

    def _wizard_required_field_note(self, parent):
        """Standardised 'Fields marked with * are required' helper (PART 6)."""
        return ttk.Label(
            parent,
            text=self.tr('wizard.v2.required_note', default='Fields marked with * are required'),
            foreground=WIZARD_COLOR_FUTURE,
        )

    def _capture_wizard_step_heading(self, step):
        return {
            1: self.tr('model.capture_wizard.heading.1', default='Select asset type'),
            2: self.tr('model.capture_wizard.heading.2', default='Title + classification'),
            3: self.tr('model.capture_wizard.heading.3', default='Link context'),
            4: self.tr('model.capture_wizard.heading.4', default='Content template'),
            5: self.tr('model.capture_wizard.heading.5', default='Governance assignment'),
            6: self.tr('model.capture_wizard.heading.6', default='Review & confirm'),
        }.get(step, '')

    def _process_wizard_step_heading(self, step):
        return {
            1: self.tr('model.process_wizard.heading.1', default='Basics'),
            2: self.tr('model.process_wizard.heading.2', default='Governance'),
            3: self.tr('model.process_wizard.heading.3', default='Tasks'),
            4: self.tr('model.process_wizard.heading.4', default='Quality checks'),
            5: self.tr('model.process_wizard.heading.5', default='Review & confirm'),
        }.get(step, '')

    def _build_capture_wizard_tab(self, frm):
        self.wizard_draft = self._wizard_blank_draft()
        self._wizard_current_step = 1
        self._wizard_dirty = False
        self._wizard_selectors_loaded = getattr(self, '_wizard_selectors_loaded', None) or {'processes': False, 'actors': False}
        self.wizard_steps = [
            self.tr('model.capture_wizard.step.1', default='1) Choose type'),
            self.tr('model.capture_wizard.step.2', default='2) Title + classification'),
            self.tr('model.capture_wizard.step.3', default='3) Link context'),
            self.tr('model.capture_wizard.step.4', default='4) Content template'),
            self.tr('model.capture_wizard.step.5', default='5) Governance assignment'),
            self.tr('model.capture_wizard.step.6', default='6) Review & confirm'),
        ]
        intro_lines = [
            self.tr('wizard.v2.capture.intro.line1',
                    default='This wizard helps you create a knowledge asset in 6 steps.'),
            self.tr('wizard.v2.capture.intro.line2',
                    default='⏱ Estimated time: 5-10 minutes'),
            self.tr('wizard.v2.capture.intro.line3',
                    default='💾 You can save a draft and finish later anytime.'),
        ]
        shell = self._build_wizard_shell(
            frm,
            self.tr('model.capture_wizard.title', default='Capture Wizard'),
            self.wizard_steps,
            self._wizard_back,
            self._wizard_next,
            self._wizard_save_draft,
            lambda: self._wizard_save_draft(submit=True),
            self._wizard_cancel,
            intro_lines=intro_lines,
            total_steps=6,
        )
        self.wizard_step_rows = shell['step_rows']
        self.wizard_progress_bar = shell['progress_bar']
        self.wizard_progress_caption_var = shell['progress_caption_var']
        self.wizard_total_steps = shell['total_steps']
        self.wizard_heading_var = shell['heading_var']
        self.wizard_content = shell['content_scroll']
        self.wizard_content_host = self.wizard_content.content
        self.wizard_error_var = shell['error_var']
        self.wizard_btn_back = shell['btn_back']
        self.wizard_btn_next = shell['btn_next']
        self.wizard_btn_save = shell['btn_save']
        self.wizard_btn_submit = shell['btn_submit']
        self.wizard_btn_cancel = shell['btn_cancel']
        # Keyboard shortcuts (PART 7) — Ctrl+S saves, Enter advances. Tab focus
        # navigation is provided by Tk by default.
        try:
            top = frm.winfo_toplevel()
            top.bind('<Control-s>', self._wizard_keyboard_save, add='+')
            top.bind('<Control-S>', self._wizard_keyboard_save, add='+')
            top.bind('<Return>', self._wizard_keyboard_next, add='+')
        except Exception:
            pass
        self._refresh_capture_wizard_ui()

    def _wizard_keyboard_save(self, _event=None):
        if self._is_capture_wizard_active():
            self._wizard_save_draft()
            return 'break'
        if self._is_process_wizard_active():
            self._process_wizard_save_draft()
            return 'break'

    def _wizard_keyboard_next(self, event=None):
        # Don't hijack Enter inside Text widgets so multi-line content can break lines.
        if event is not None and isinstance(getattr(event, 'widget', None), tk.Text):
            return
        if self._is_capture_wizard_active():
            self._wizard_next()
            return 'break'
        if self._is_process_wizard_active():
            self._process_wizard_next()
            return 'break'

    def _is_capture_wizard_active(self):
        return getattr(self, 'model_single_tab_mode', None) == 'Capture Wizard' or getattr(self, 'current_page_name', '') == 'Capture Wizard'

    def _is_process_wizard_active(self):
        return getattr(self, 'model_single_tab_mode', None) == 'Process Wizard' or getattr(self, 'current_page_name', '') == 'Process Wizard'

    def _refresh_capture_wizard_ui(self):
        if not hasattr(self, 'wizard_content'):
            return
        self.wizard_heading_var.set(self._capture_wizard_step_heading(self._wizard_current_step))
        self._wizard_update_step_progress(
            self.wizard_step_rows,
            self.wizard_total_steps,
            self.wizard_progress_bar,
            self.wizard_progress_caption_var,
            self._wizard_current_step,
        )
        self._wizard_render_step()
        self.wizard_btn_back.configure(state='normal' if self._wizard_current_step > 1 else 'disabled')
        # PART 7: Disable Next when current step is incomplete; tooltip explains.
        next_ok, next_reason = self._wizard_step_complete()
        if self._wizard_current_step >= 6:
            self.wizard_btn_next.configure(state='disabled')
            set_tooltip(self.wizard_btn_next,
                        self.tr('wizard.v2.tooltip.next_last_step',
                                default='You are on the last step. Use Save & Submit.'))
        elif not next_ok:
            self.wizard_btn_next.configure(state='disabled')
            set_tooltip(self.wizard_btn_next,
                        next_reason or self.tr('wizard.v2.tooltip.next_disabled',
                                               default='Fill required fields to continue.'))
        else:
            self.wizard_btn_next.configure(state='normal')
            set_tooltip(self.wizard_btn_next,
                        self.tr('wizard.v2.tooltip.next', default='Go to the next step.'))
        is_viewer = self._current_user_role() == ROLES['VIEWER']
        can_edit = self._current_user_role() in (ROLES['ADMIN'], ROLES['EDITOR'])
        self.wizard_btn_save.configure(state='normal' if can_edit else 'disabled')
        self.wizard_btn_submit.configure(state='normal' if self._wizard_can_submit()[0] else 'disabled')
        if is_viewer:
            self.wizard_error_var.set(self.tr('model.capture_wizard.error.view_only', default='View-only. Ask Admin for edit.'))

    def _wizard_render_step(self):
        for ch in self.wizard_content_host.winfo_children():
            ch.destroy()
        step = self._wizard_current_step
        d = self.wizard_draft
        self.wizard_content_host.grid_columnconfigure(0, weight=1)
        f = ttk.Frame(self.wizard_content_host, padding=8)
        f.grid(row=0, column=0, sticky='nsew')
        f.grid_columnconfigure(1, weight=1)

        # Required-field note (PART 6) shown above all editable steps.
        if step in (1, 2, 3, 4, 5):
            self._wizard_required_field_note(f).grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 8))

        if step == 1:
            self.wizard_type_var = tk.StringVar(value=d['asset_type'])
            self._wizard_type_cards = {}
            self._wizard_build_asset_type_cards(f, start_row=1)
        elif step == 2:
            group_values = ['None'] + [name for _gid, name in get_access_groups()]
            self.wz_title = tk.StringVar(value=d['title'])
            self.wz_tags = tk.StringVar(value=d['tags'])
            self.wz_acr = tk.StringVar(value=d['acronyms'])
            self.wz_syn = tk.StringVar(value=d['synonyms'])
            self.wz_class = tk.StringVar(value=d['classification'])
            self.wz_group = tk.StringVar(value=d['access_group'])
            self.wz_title.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            self.wz_tags.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            self.wz_acr.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            self.wz_syn.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            self.wz_class.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            self.wz_group.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())

            self._wizard_field_label(
                f,
                self.tr('model.capture_wizard.field.title', default='Title'),
                help_key='wizard.v2.help.capture.title',
                help_default="Clear, descriptive title that summarizes the asset (avoid generic names like 'New Article')",
                required=True,
            ).grid(row=1, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_title, width=56).grid(row=1, column=1, sticky='w', pady=4)

            self._wizard_field_label(
                f,
                self.tr('model.capture_wizard.field.classification', default='Classification'),
                help_key='wizard.v2.help.capture.classification',
                help_default='Information sensitivity. Public (anyone), Internal (staff only), Confidential (specific groups), Restricted (highest security)',
            ).grid(row=2, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Combobox(f, textvariable=self.wz_class, state='readonly', values=CLASSIFICATIONS).grid(row=2, column=1, sticky='w', pady=4)

            ttk.Label(f, text=self.tr('model.capture_wizard.field.access_group', default='Access Group')).grid(row=3, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Combobox(f, textvariable=self.wz_group, state='readonly', values=group_values).grid(row=3, column=1, sticky='w', pady=4)
            ttk.Label(f, text=self.tr('model.capture_wizard.field.tags', default='Tags')).grid(row=4, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_tags, width=56).grid(row=4, column=1, sticky='w', pady=4)
            ttk.Button(f, text=self.tr('model.capture_wizard.btn.suggest_tags', default='Suggest tags'), command=self._wizard_suggest_tags).grid(row=4, column=2, sticky='w', padx=(8, 0))
            ttk.Label(f, text=self.tr('model.capture_wizard.field.acronyms', default='Acronyms')).grid(row=5, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_acr, width=56).grid(row=5, column=1, sticky='w', pady=4)
            ttk.Label(f, text=self.tr('model.capture_wizard.field.synonyms', default='Synonyms')).grid(row=6, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_syn, width=56).grid(row=6, column=1, sticky='w', pady=4)

        elif step == 3:
            if not self._wizard_selectors_loaded['processes']:
                self._wizard_process_values = [''] + [f"{p['id']}: {p['name']}" for p in get_process_catalog()]
                self._wizard_selectors_loaded['processes'] = True
            self.wz_process = tk.StringVar(value=d['process'])
            self.wz_process.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())
            ttk.Label(f, text=self.tr('model.capture_wizard.field.link_process', default='Link to Process (optional)')).grid(row=1, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Combobox(f, textvariable=self.wz_process, state='readonly', values=self._wizard_process_values).grid(row=1, column=1, sticky='w', pady=4)
        elif step == 4:
            self.wizard_content_widgets = {}
            asset_type = d['asset_type']
            if asset_type == 'KA':
                fields = [
                    ('problem', self.tr('model.capture_wizard.field.ka.problem', default='Problem')),
                    ('symptoms', self.tr('model.capture_wizard.field.ka.symptoms', default='Symptoms')),
                    ('environment', self.tr('model.capture_wizard.field.ka.environment', default='Environment')),
                    ('root_cause', self.tr('model.capture_wizard.field.ka.root_cause', default='Root cause')),
                    ('resolution_steps', self.tr('model.capture_wizard.field.ka.resolution_steps', default='Resolution')),
                    ('workarounds', self.tr('model.capture_wizard.field.ka.workarounds', default='Workaround')),
                    ('verification', self.tr('model.capture_wizard.field.ka.verification', default='Verification')),
                    ('references', self.tr('model.capture_wizard.field.references', default='References')),
                ]
            elif asset_type == 'SOP':
                fields = [
                    ('purpose', self.tr('model.capture_wizard.field.sop.purpose', default='Purpose')),
                    ('scope', self.tr('model.capture_wizard.field.sop.scope', default='Scope')),
                    ('responsibilities', self.tr('model.capture_wizard.field.sop.responsibilities', default='Responsibilities')),
                    ('procedure_steps', self.tr('model.capture_wizard.field.sop.procedure_steps', default='Procedure steps')),
                    ('references', self.tr('model.capture_wizard.field.references', default='References')),
                ]
            elif asset_type == 'FAQ':
                fields = [
                    ('question', self.tr('model.capture_wizard.field.faq.question', default='Question')),
                    ('answer', self.tr('model.capture_wizard.field.faq.answer', default='Answer')),
                    ('category', self.tr('model.capture_wizard.field.faq.category', default='Category')),
                    ('related_assets', self.tr('model.capture_wizard.field.faq.related_assets', default='Related assets')),
                ]
            elif asset_type == 'CHECKLIST':
                fields = [
                    ('checklist_title', self.tr('model.capture_wizard.field.checklist.title', default='Title')),
                    ('checklist_items', self.tr('model.capture_wizard.field.checklist.items', default='Checklist items (one per line or JSON array)')),
                    ('checklist_context', self.tr('model.capture_wizard.field.checklist.context', default='Context')),
                    ('references', self.tr('model.capture_wizard.field.references', default='References')),
                ]
            elif asset_type == 'AAR':
                fields = [
                    ('event_description', self.tr('model.capture_wizard.field.aar.event_description', default='Event description')),
                    ('what_was_planned', self.tr('model.capture_wizard.field.aar.what_was_planned', default='What was planned')),
                    ('what_happened', self.tr('model.capture_wizard.field.aar.what_happened', default='What happened')),
                    ('lessons_learned', self.tr('model.capture_wizard.field.aar.lessons_learned', default='Lessons learned')),
                    ('recommendations', self.tr('model.capture_wizard.field.aar.recommendations', default='Recommendations')),
                    ('references', self.tr('model.capture_wizard.field.references', default='References')),
                ]
            else:
                fields = [
                    ('context', self.tr('model.capture_wizard.field.adr.context', default='Context')),
                    ('decision', self.tr('model.capture_wizard.field.adr.decision', default='Decision')),
                    ('rationale', self.tr('model.capture_wizard.field.adr.rationale', default='Rationale')),
                    ('options_considered', self.tr('model.capture_wizard.field.adr.options', default='Options')),
                    ('consequences', self.tr('model.capture_wizard.field.adr.consequences', default='Consequences')),
                    ('references', self.tr('model.capture_wizard.field.references', default='References')),
                ]
            row_offset = 1
            for i, (k, lbl) in enumerate(fields):
                ttk.Label(f, text=lbl).grid(row=row_offset + i, column=0, sticky='ne', padx=(0, 8), pady=4)
                t = tk.Text(f, height=3, wrap='word')
                t.grid(row=row_offset + i, column=1, sticky='ew', pady=4)
                t.insert('1.0', d['content'].get(k, '') or '')
                t.bind('<KeyRelease>', lambda _e: self._mark_capture_wizard_dirty(), add='+')
                self.wizard_content_widgets[k] = t
            if asset_type in ('KA', 'SOP'):
                ttk.Button(f, text=self.tr('model.capture_wizard.btn.autonumber', default='Auto-number steps'),
                           command=self._wizard_autonumber_resolution).grid(row=99, column=1, sticky='w', pady=(8, 0))
        elif step == 5:
            if not self._wizard_selectors_loaded['actors']:
                self._wizard_actor_values = [f'{eid}: {nm}' for eid, nm, *_ in get_all_employees()]
                self._wizard_selectors_loaded['actors'] = True
            self.wz_owner = tk.StringVar(value=d['owner'])
            self.wz_validator = tk.StringVar(value=d['validator'])
            self.wz_eff = tk.StringVar(value=d['effective_date'])
            self.wz_freq = tk.StringVar(value=d['review_frequency_months'])
            self.wz_next = tk.StringVar(value=d['next_review_date'])
            for var in (self.wz_owner, self.wz_validator, self.wz_eff, self.wz_freq, self.wz_next):
                var.trace_add('write', lambda *_: self._mark_capture_wizard_dirty())

            self._wizard_field_label(
                f, self.tr('model.capture_wizard.field.owner', default='Owner'),
                help_key='wizard.v2.help.capture.owner',
                help_default='The person responsible for keeping this asset accurate and up to date',
            ).grid(row=1, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Combobox(f, textvariable=self.wz_owner, values=self._wizard_actor_values, state='readonly').grid(row=1, column=1, sticky='w', pady=4)

            self._wizard_field_label(
                f, self.tr('model.capture_wizard.field.validator', default='Validator'),
                help_key='wizard.v2.help.capture.validator',
                help_default='The person who must approve before this becomes published. Different from Owner.',
            ).grid(row=2, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Combobox(f, textvariable=self.wz_validator, values=self._wizard_actor_values, state='readonly').grid(row=2, column=1, sticky='w', pady=4)

            ttk.Label(f, text=self.tr('model.capture_wizard.field.effective_date', default='Effective Date')).grid(row=3, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_eff).grid(row=3, column=1, sticky='w', pady=4)
            ttk.Label(f, text=self.tr('model.capture_wizard.field.review_frequency', default='Review Frequency (months)')).grid(row=4, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_freq).grid(row=4, column=1, sticky='w', pady=4)
            ttk.Label(f, text=self.tr('model.capture_wizard.field.next_review_date', default='Next Review Date')).grid(row=5, column=0, sticky='e', padx=(0, 8), pady=4)
            ttk.Entry(f, textvariable=self.wz_next).grid(row=5, column=1, sticky='w', pady=4)
            self.wz_freq.trace_add('write', lambda *_: self._wizard_calc_next_review())
            self.wz_eff.trace_add('write', lambda *_: self._wizard_calc_next_review())
            self._wizard_calc_next_review()
        else:
            self._wizard_render_review_step(f)

    def _wizard_build_asset_type_cards(self, parent, start_row=1):
        """Render Capture Wizard step 1 as a grid of clickable cards (PART 3).

        Each card shows: icon + bold name + description + 'Best for' line.
        Selected card gets a primary-coloured border.
        """
        for i, (code, icon, name_text, desc, best_for) in enumerate(CAPTURE_ASSET_TYPE_CATALOG):
            row = start_row + (i // 2)
            col = i % 2
            card = tk.Frame(
                parent,
                bd=1, relief='solid',
                background='#ffffff',
                highlightthickness=2,
                highlightbackground='#cbd5e1',
                highlightcolor='#cbd5e1',
                padx=12, pady=10,
            )
            card.grid(row=row, column=col, sticky='nsew', padx=6, pady=6)
            parent.grid_columnconfigure(col, weight=1)
            head = tk.Frame(card, background='#ffffff')
            head.pack(fill='x', anchor='w')
            tk.Label(head, text=icon, background='#ffffff', font=('TkDefaultFont', 14)).pack(side='left', padx=(0, 6))
            tk.Label(
                head,
                text=self.tr(f'wizard.v2.capture.type.{code}.name', default=name_text),
                background='#ffffff',
                font=('TkDefaultFont', 10, 'bold'),
            ).pack(side='left')
            tk.Label(
                card,
                text=self.tr(f'wizard.v2.capture.type.{code}.desc', default=desc),
                background='#ffffff',
                wraplength=320,
                justify='left',
            ).pack(anchor='w', pady=(4, 0))
            tk.Label(
                card,
                text=self.tr(
                    'wizard.v2.capture.type.best_for_fmt',
                    default='Best for: {examples}',
                    examples=self.tr(f'wizard.v2.capture.type.{code}.best_for', default=best_for),
                ),
                background='#ffffff',
                foreground='#475569',
                wraplength=320,
                justify='left',
                font=('TkDefaultFont', 9, 'italic'),
            ).pack(anchor='w', pady=(2, 0))

            def _select(_event=None, c=code):
                self.wizard_type_var.set(c)
                self.wizard_draft['asset_type'] = c
                self._mark_capture_wizard_dirty()
                self._wizard_refresh_type_card_borders()

            for w in (card, head, *head.winfo_children(), *card.winfo_children()):
                try:
                    w.bind('<Button-1>', _select, add='+')
                    w.configure(cursor='hand2')
                except Exception:
                    pass
            self._wizard_type_cards[code] = card
        self._wizard_refresh_type_card_borders()

    def _wizard_refresh_type_card_borders(self):
        if not getattr(self, '_wizard_type_cards', None):
            return
        try:
            selected = self.wizard_type_var.get()
        except Exception:
            selected = self.wizard_draft.get('asset_type', 'KA')
        for code, card in self._wizard_type_cards.items():
            try:
                if code == selected:
                    card.configure(highlightbackground=WIZARD_COLOR_CURRENT,
                                   highlightcolor=WIZARD_COLOR_CURRENT)
                else:
                    card.configure(highlightbackground='#cbd5e1', highlightcolor='#cbd5e1')
            except (tk.TclError, RuntimeError):
                pass

    def _mark_capture_wizard_dirty(self):
        self._wizard_dirty = True

    def _wizard_step_complete(self):
        """Return ``(ok, reason)`` indicating whether the current step is complete
        enough to advance. Used to disable the Next button (PART 7).
        """
        d = getattr(self, 'wizard_draft', None) or {}
        step = self._wizard_current_step
        if step == 2:
            title = (getattr(self, 'wz_title', None).get().strip()
                     if hasattr(self, 'wz_title') else d.get('title', ''))
            if not title:
                return False, self.tr('wizard.v2.tooltip.next_disabled',
                                       default='Fill required fields to continue.')
        elif step == 4:
            atype = d.get('asset_type', 'KA')
            content = d.get('content', {})
            if hasattr(self, 'wizard_content_widgets'):
                content = {k: w.get('1.0', 'end').strip() for k, w in self.wizard_content_widgets.items()}
            required_map = {
                'KA': ['resolution_steps'],
                'ADR': ['decision', 'rationale'],
                'SOP': ['procedure_steps'],
                'FAQ': ['question', 'answer'],
                'CHECKLIST': ['checklist_items'],
                'AAR': ['what_happened', 'lessons_learned'],
            }
            for k in required_map.get(atype, []):
                if not content.get(k, '').strip():
                    return False, self.tr('wizard.v2.tooltip.next_disabled',
                                           default='Fill required fields to continue.')
        return True, ''

    def _wizard_render_review_step(self, parent):
        """PART 8 — comprehensive read-only preview of all captured fields.

        Sections show their values, missing values get a visual marker, and
        action buttons (Save as Draft / Submit for Review) are presented.
        """
        d = self.wizard_draft
        # Pull latest values from any in-memory widgets first.
        self._wizard_sync_current_step_data()
        missing = compute_missing_prereqs(d.get('owner'), d.get('validator'), d.get('effective_date'))
        can_submit, reason = self._wizard_can_submit()
        dash = self.tr('model.capture_wizard.review.em_dash', default='—')

        ttk.Label(
            parent,
            text=self.tr('wizard.v2.review.intro',
                         default='Review your entries below. Click Back to change a step.'),
            justify='left',
        ).grid(row=1, column=0, columnspan=2, sticky='w', pady=(0, 8))

        sections = [
            (self.tr('wizard.v2.review.section.basics', default='Basics'), [
                (self.tr('wizard.v2.review.field.type', default='Type'), d.get('asset_type') or dash),
                (self.tr('wizard.v2.review.field.title', default='Title'), d.get('title') or dash),
            ]),
            (self.tr('wizard.v2.review.section.classification', default='Classification & access'), [
                (self.tr('wizard.v2.review.field.classification', default='Classification'), d.get('classification') or dash),
                (self.tr('wizard.v2.review.field.access_group', default='Access group'), d.get('access_group') or dash),
                (self.tr('wizard.v2.review.field.tags', default='Tags'), d.get('tags') or dash),
            ]),
            (self.tr('wizard.v2.review.section.context', default='Linked context'), [
                (self.tr('wizard.v2.review.field.linked_process', default='Linked process'), d.get('process') or dash),
            ]),
            (self.tr('wizard.v2.review.section.governance', default='Governance'), [
                (self.tr('wizard.v2.review.field.owner', default='Owner'), d.get('owner') or dash),
                (self.tr('wizard.v2.review.field.validator', default='Validator'), d.get('validator') or dash),
                (self.tr('wizard.v2.review.field.effective_date', default='Effective date'), d.get('effective_date') or dash),
                (self.tr('wizard.v2.review.field.review_freq', default='Review frequency (months)'), d.get('review_frequency_months') or dash),
                (self.tr('wizard.v2.review.field.next_review', default='Next review'), d.get('next_review_date') or dash),
            ]),
        ]

        row_idx = 2
        for title, rows in sections:
            section = ttk.Frame(parent, style='Card.TFrame', padding=10)
            section.grid(row=row_idx, column=0, columnspan=2, sticky='ew', pady=(0, 8))
            section.grid_columnconfigure(1, weight=1)
            ttk.Label(section, text=title, font=('TkDefaultFont', 10, 'bold')).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 4))
            for r, (label, value) in enumerate(rows, start=1):
                marker = '⚠ ' if value in (dash, '', 'None') else ''
                fg = '#b54708' if marker else '#0f172a'
                ttk.Label(section, text=f'{label}:').grid(row=r, column=0, sticky='ne', padx=(0, 8), pady=2)
                tk.Label(section, text=f'{marker}{value}', background='#ffffff' if not marker else '#fff7ed',
                         foreground=fg, anchor='w', justify='left', wraplength=560).grid(row=r, column=1, sticky='ew', pady=2)
            row_idx += 1

        # Missing prerequisites callout
        missing_frame = ttk.Frame(parent, style='Card.TFrame', padding=10)
        missing_frame.grid(row=row_idx, column=0, columnspan=2, sticky='ew', pady=(0, 8))
        if missing:
            tk.Label(missing_frame,
                     text=self.tr('wizard.v2.review.missing_fmt',
                                   default='⚠ Missing publish prerequisites: {fields}',
                                   fields=', '.join(missing)),
                     foreground='#b54708', anchor='w', justify='left').pack(anchor='w')
        else:
            tk.Label(missing_frame,
                     text=self.tr('wizard.v2.review.missing_none',
                                   default='✓ All publish prerequisites met'),
                     foreground='#198754', anchor='w', justify='left').pack(anchor='w')
        row_idx += 1

        # Submit eligibility note
        eligibility = ttk.Label(parent,
                                text=self.tr('wizard.v2.review.submit_eligibility_fmt',
                                              default='Submit for review: {state} — {reason}',
                                              state=self.tr('wizard.v2.review.yes', default='Yes') if can_submit
                                              else self.tr('wizard.v2.review.no', default='No'),
                                              reason=reason),
                                justify='left')
        eligibility.grid(row=row_idx, column=0, columnspan=2, sticky='w', pady=(4, 8))
        row_idx += 1

        # Inline action buttons (PART 8)
        actions = ttk.Frame(parent)
        actions.grid(row=row_idx, column=0, columnspan=2, sticky='w', pady=(4, 0))
        btn_save = ttk.Button(actions,
                              text=self.tr('wizard.v2.review.btn.save_draft',
                                            default='Save as Draft'),
                              command=self._wizard_save_draft)
        btn_save.grid(row=0, column=0, padx=(0, 8))
        set_tooltip(btn_save, self.tr('wizard.v2.tooltip.save_draft',
                                       default='Save your progress and close. You can resume from My Tasks.'))
        btn_submit = ttk.Button(actions,
                                text=self.tr('wizard.v2.review.btn.submit',
                                              default='Submit for Review'),
                                command=lambda: self._wizard_save_draft(submit=True))
        btn_submit.grid(row=0, column=1)
        set_tooltip(btn_submit, self.tr('wizard.v2.tooltip.save_submit',
                                         default='Save and submit for review. Editors will not be able to edit during review.'))
        if not can_submit:
            btn_submit.configure(state='disabled')

    def _wizard_sync_current_step_data(self):
        if not hasattr(self, 'wizard_draft'):
            return
        d = self.wizard_draft
        step = self._wizard_current_step
        if step == 2 and hasattr(self, 'wz_title'):
            d.update({'title': self.wz_title.get().strip(), 'classification': self.wz_class.get() or 'Internal', 'access_group': self.wz_group.get() or 'None', 'tags': self.wz_tags.get().strip(), 'acronyms': self.wz_acr.get().strip(), 'synonyms': self.wz_syn.get().strip()})
        elif step == 3 and hasattr(self, 'wz_process'):
            d['process'] = self.wz_process.get().strip()
        elif step == 4 and hasattr(self, 'wizard_content_widgets'):
            for k, w in self.wizard_content_widgets.items():
                d['content'][k] = w.get('1.0', 'end').strip()
        elif step == 5 and hasattr(self, 'wz_owner'):
            d.update({'owner': self.wz_owner.get().strip(), 'validator': self.wz_validator.get().strip(), 'effective_date': self.wz_eff.get().strip(), 'review_frequency_months': self.wz_freq.get().strip(), 'next_review_date': self.wz_next.get().strip()})

    def _wizard_validate_current_step(self):
        self._wizard_sync_current_step_data()
        d = self.wizard_draft
        self.wizard_error_var.set('')
        if self._wizard_current_step == 2:
            if not d['title']:
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.title_required', default='Title is required.'))
                return False
            if d['classification'] in ('Confidential', 'Restricted') and d['access_group'] in ('', 'None'):
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.access_group_required', default='Access group is required for Confidential/Restricted.'))
                return False
        if self._wizard_current_step == 4:
            atype = d['asset_type']
            if atype == 'KA' and not d['content'].get('resolution_steps', '').strip():
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.ka_resolution', default='Knowledge Article requires Resolution content.'))
                return False
            if atype == 'ADR' and (not d['content'].get('decision', '').strip() or not d['content'].get('rationale', '').strip()):
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.adr_decision_rationale', default='Decision Record requires Decision and Rationale.'))
                return False
            if atype == 'SOP' and not d['content'].get('procedure_steps', '').strip():
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.sop_procedure', default='Standard Procedure requires Procedure steps.'))
                return False
            if atype == 'FAQ' and (not d['content'].get('question', '').strip() or not d['content'].get('answer', '').strip()):
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.faq_question_answer', default='FAQ requires Question and Answer.'))
                return False
            if atype == 'CHECKLIST' and not d['content'].get('checklist_items', '').strip():
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.checklist_items', default='CHECKLIST requires Checklist items.'))
                return False
            if atype == 'AAR' and (not d['content'].get('what_happened', '').strip() or not d['content'].get('lessons_learned', '').strip()):
                self.wizard_error_var.set(self.tr('model.capture_wizard.error.aar_content', default='Lessons Learned requires What happened and Lessons learned.'))
                return False
        return True

    def _wizard_next(self):
        if not self._wizard_validate_current_step():
            return
        self._wizard_current_step = min(6, self._wizard_current_step + 1)
        self._refresh_capture_wizard_ui()

    def _wizard_back(self):
        self._wizard_sync_current_step_data()
        self._wizard_current_step = max(1, self._wizard_current_step - 1)
        self._refresh_capture_wizard_ui()

    def _wizard_cancel(self):
        self.wizard_draft = self._wizard_blank_draft()
        self._wizard_current_step = 1
        self._wizard_dirty = False
        self.wizard_error_var.set(self.tr('model.capture_wizard.canceled', default='Wizard canceled. No data saved.'))
        self._refresh_capture_wizard_ui()

    def _wizard_calc_next_review(self):
        if not hasattr(self, 'wz_next'):
            return
        try:
            freq = int((self.wz_freq.get() or '').strip()) if (self.wz_freq.get() or '').strip().isdigit() else None
            nxt = compute_next_review_date((self.wz_eff.get() or '').strip() or None, freq)
            if nxt and not self.wz_next.get().strip():
                self.wz_next.set(nxt)
        except Exception:
            return

    def _wizard_suggest_tags(self):
        self._wizard_sync_current_step_data()
        d = self.wizard_draft
        text = ' '.join([
            d.get('title', ''),
            d['content'].get('resolution_steps', ''),
            d['content'].get('decision', ''),
            d['content'].get('rationale', ''),
            d['content'].get('procedure_steps', ''),
            d['content'].get('question', ''),
            d['content'].get('answer', ''),
            d['content'].get('lessons_learned', ''),
            d['content'].get('recommendations', ''),
        ]).lower()
        words = []
        for w in text.replace(',', ' ').replace('.', ' ').split():
            if len(w) > 3 and w.isalpha() and w not in words:
                words.append(w)
            if len(words) >= 8:
                break
        if hasattr(self, 'wz_tags'):
            self.wz_tags.set(', '.join(words))

    def _wizard_autonumber_resolution(self):
        if not hasattr(self, 'wizard_content_widgets'):
            return
        txt = self.wizard_content_widgets.get('resolution_steps') or self.wizard_content_widgets.get('procedure_steps')
        if not txt:
            return
        lines = [ln.strip(' -') for ln in txt.get('1.0', 'end').splitlines() if ln.strip()]
        out = '\n'.join(f"{i+1}. {ln}" for i, ln in enumerate(lines))
        txt.delete('1.0', 'end')
        txt.insert('1.0', out)

    def _wizard_can_submit(self):
        d = getattr(self, 'wizard_draft', self._wizard_blank_draft())
        role = self._current_user_role()
        probe = {'status': 'Draft', 'classification': d.get('classification') or 'Internal', 'access_group_id': None}
        ok, reason = can_submit_asset_for_review(probe, self.current_user_actor_id, role)
        return ok, reason

    def _wizard_save_draft(self, submit=False):
        if self._current_user_role() == ROLES['VIEWER']:
            self.wizard_error_var.set(self.tr('model.capture_wizard.error.view_only', default='View-only. Ask Admin for edit.'))
            return
        if not self._wizard_validate_current_step():
            return
        self._wizard_sync_current_step_data()
        d = self.wizard_draft
        if not d.get('title'):
            self.wizard_error_var.set(self.tr('model.capture_wizard.error.title_required', default='Title is required.'))
            return
        process_id = int(d['process'].split(':', 1)[0]) if d.get('process') else None
        owner_actor_id = int(d['owner'].split(':', 1)[0]) if d.get('owner') else None
        validator_actor_id = int(d['validator'].split(':', 1)[0]) if d.get('validator') else None
        group_id_by_name = {name: gid for gid, name in get_access_groups()}
        access_group_id = group_id_by_name.get(d.get('access_group')) if d.get('access_group') not in ('', 'None') else None
        freq = d.get('review_frequency_months', '')
        review_freq = int(freq) if str(freq).isdigit() else None
        aid = insert_knowledge_asset(
            d['title'], actor_id=self.current_user_actor_id, context='Capture Wizard', initialize_content=False,
            asset_type=d.get('asset_type') or 'KA', process_id=process_id, owner_actor_id=owner_actor_id, validator_actor_id=validator_actor_id,
            effective_date=d.get('effective_date') or None, review_frequency_months=review_freq, next_review_date=d.get('next_review_date') or None,
            classification=d.get('classification') or 'Internal', access_group_id=access_group_id, tags=d.get('tags') or None,
            synonyms=d.get('synonyms') or None, acronyms=d.get('acronyms') or None,
        )
        _wtype = (d.get('asset_type') or 'KA').upper()
        if _wtype == 'KA':
            payload = {k: d['content'].get(k, '') for k in ('problem','symptoms','environment','root_cause','resolution_steps','workarounds','verification','references')}
            update_ka_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        elif _wtype == 'SOP':
            payload = {k: d['content'].get(k, '') for k in ('purpose','scope','responsibilities','procedure_steps','references')}
            update_sop_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        elif _wtype == 'FAQ':
            payload = {k: d['content'].get(k, '') for k in ('question','answer','category','related_assets')}
            update_faq_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        elif _wtype == 'CHECKLIST':
            payload = {k: d['content'].get(k, '') for k in ('checklist_title','checklist_items','checklist_context','references')}
            update_checklist_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        elif _wtype == 'AAR':
            payload = {k: d['content'].get(k, '') for k in ('event_description','what_was_planned','what_happened','lessons_learned','recommendations','references')}
            update_aar_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        else:
            payload = {k: d['content'].get(k, '') for k in ('context','decision','rationale','options_considered','consequences','references')}
            update_adr_content(aid, payload, actor_id=self.current_user_actor_id, context='Capture Wizard')
        if submit:
            allowed, reason = can_submit_asset_for_review(get_knowledge_asset(aid), self.current_user_actor_id, self._current_user_role())
            if allowed:
                update_knowledge_asset_status(aid, 'Under Review', actor_id=self.current_user_actor_id, context='Capture Wizard')
                log_audit(self.current_user_actor_id, 'STATUS_CHANGE', 'knowledge_asset', aid, None, {'status': 'Under Review'}, context='Capture Wizard', notes='SUBMIT_REVIEW')
            else:
                self.wizard_error_var.set(reason)
        self.wizard_draft = self._wizard_blank_draft()
        self._wizard_current_step = 1
        self._wizard_dirty = False
        self.show_model('Knowledge Assets')
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(aid)


    # ── PROCESS WIZARD TAB ───────────────────────────────────────────────────
