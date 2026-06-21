import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

from database import (
    ROLES,
    list_deployment_checklist,
    update_deployment_check,
    insert_maturity_assessment,
    list_maturity_assessments,
    get_maturity_assessment,
    update_maturity_assessment,
    delete_maturity_assessment,
    normalize_role,
)
from governance import get_current_user
from ui_components.design_system import (
    create_empty_state,
    create_help_button,
    create_page_header,
    get_muted_foreground,
)

PADX, PADY = 12, 8

# Colors used for the dirty-state indicator and placeholder text. These are
# fixed hex codes (rather than theme tokens) because the labels carry a
# semantic meaning — green for saved, amber for unsaved — that should not
# blend into the surrounding chrome.
_SAVED_COLOR = '#2e7d32'      # green
_UNSAVED_COLOR = '#b26a00'    # amber/orange

# DB-stored phase strings remain unchanged for backwards compatibility with
# existing rows. The display label is sourced from the v2 phase translation
# keys ("Phase 3 - Optimization" replaces the older "Institutionalization"
# wording in the UI).
_PHASES = [
    'Phase 0 - Preparation',
    'Phase 1 - Pilot',
    'Phase 2 - Expansion',
    'Phase 3 - Institutionalization',
]

_PHASE_TR_KEY_BY_DB = {
    'Phase 0 - Preparation': 'deployment.v2.phase.0',
    'Phase 1 - Pilot': 'deployment.v2.phase.1',
    'Phase 2 - Expansion': 'deployment.v2.phase.2',
    'Phase 3 - Institutionalization': 'deployment.v2.phase.3',
}

# Annex G maturity scale, CMM-aligned (0-4). Each tuple is
# (level_number, db_label, translation_key).
_LEVELS = [
    (0, 'Level 0 - Initial (Ad hoc)', 'deployment.v2.maturity.level0'),
    (1, 'Level 1 - Repeatable (Controlled basics)', 'deployment.v2.maturity.level1'),
    (2, 'Level 2 - Defined (Operational)', 'deployment.v2.maturity.level2'),
    (3, 'Level 3 - Managed (Managed and improving)', 'deployment.v2.maturity.level3'),
    (4, 'Level 4 - Optimizing', 'deployment.v2.maturity.level4'),
]

# Map DB-stored level labels (both new and legacy variants) to translation
# keys so historical rows display correctly after the relabel.
_LEVEL_TR_KEY_BY_DB = {
    # New CMM-aligned labels
    'Level 0 - Initial (Ad hoc)': 'deployment.v2.maturity.level0',
    'Level 1 - Repeatable (Controlled basics)': 'deployment.v2.maturity.level1',
    'Level 2 - Defined (Operational)': 'deployment.v2.maturity.level2',
    'Level 3 - Managed (Managed and improving)': 'deployment.v2.maturity.level3',
    'Level 4 - Optimizing': 'deployment.v2.maturity.level4',
    # Legacy labels — kept so previously seeded/recorded assessments still
    # render correctly without retroactively rewriting the DB.
    'Level 0 - Ad hoc': 'deployment.maturity.level.0',
    'Level 1 - Controlled basics': 'deployment.maturity.level.1',
    'Level 2 - Operational': 'deployment.maturity.level.2',
    'Level 3 - Managed and improving': 'deployment.maturity.level.3',
}

_LEVEL_PREFIX_RE = re.compile(r'^\s*Level\s+\d+\s*[-–—]\s*', re.IGNORECASE)
_LEVEL_PREFIX_RE_FR = re.compile(r'^\s*Niveau\s+\d+\s*[-–—]\s*', re.IGNORECASE)

_CHECK_ITEM_TR_KEY_BY_DB = {
    'Sponsor and KM Lead formally nominated': 'deployment.checklist.item.sponsor_km_lead_nominated',
    'Governance committee established': 'deployment.checklist.item.governance_committee',
    'Pilot scope defined': 'deployment.checklist.item.pilot_scope_defined',
    'Templates approved': 'deployment.checklist.item.templates_approved',
    'Metadata dictionary and naming rules approved': 'deployment.checklist.item.metadata_dictionary',
    'Classification scheme and access model approved': 'deployment.checklist.item.classification_access',
    'Repository configured': 'deployment.checklist.item.repository_configured',
    'Baseline measurement method agreed': 'deployment.checklist.item.baseline_measurement',
    'Knowledge audit completed for pilot scope': 'deployment.checklist.item.knowledge_audit_pilot',
    'Prioritized backlog created and owners assigned': 'deployment.checklist.item.prioritized_backlog',
    'First wave of assets captured validated and published': 'deployment.checklist.item.first_wave_assets',
    'Training and onboarding delivered for pilot users': 'deployment.checklist.item.training_pilot_users',
    'Feedback loop active': 'deployment.checklist.item.feedback_loop_active',
    'Monthly KPI dashboard produced and reviewed': 'deployment.checklist.item.monthly_kpi_dashboard',
    'Adjustments applied to templates taxonomy access model': 'deployment.checklist.item.adjustments_applied',
    'Scope expanded to new domains based on KPI evidence': 'deployment.checklist.item.scope_expanded',
    'Communities of practice launched': 'deployment.checklist.item.communities_practice',
    'Standard review cadence enforced for critical assets': 'deployment.checklist.item.standard_review_cadence',
    'Search and findability enhancements implemented': 'deployment.checklist.item.search_findability',
    'Quality and security sampling reviews executed quarterly': 'deployment.checklist.item.quality_security_sampling',
    'Institution-wide reporting initiated': 'deployment.checklist.item.institution_reporting',
    'KM integrated into routine management reviews': 'deployment.checklist.item.km_integrated_reviews',
    'Ownership succession plan defined for critical domains': 'deployment.checklist.item.ownership_succession',
    'Continuous improvement backlog managed systematically': 'deployment.checklist.item.continuous_improvement',
    'Audit evidence pack maintained continuously': 'deployment.checklist.item.audit_evidence_pack',
    'Maturity assessments performed and roadmap updated': 'deployment.checklist.item.maturity_assessments_done',
    'Scaling and tool integration decisions validated through governance': 'deployment.checklist.item.scaling_tool_decisions',
}


class DeploymentPageMixin:
    # ------------------------------------------------------------------
    # Display helpers for DB-stored English values
    # ------------------------------------------------------------------
    def _tr_deployment_phase(self, phase):
        key = _PHASE_TR_KEY_BY_DB.get(phase)
        return self.tr(key, default=phase) if key else phase

    def _tr_deployment_level(self, label):
        """Return a clean, localized maturity-level label.

        Strips a redundant "Level N - " (or "Niveau N - ") prefix when the
        translated label already contains one, so the caller can prefix the
        level number itself without ending up with "Level 2 — Level 2 - …".
        """
        if not label:
            return ''
        key = _LEVEL_TR_KEY_BY_DB.get(label)
        translated = self.tr(key, default=label) if key else label
        return translated

    def _format_current_level(self, level_number, label):
        """Render the current Maturity Level banner without doubling up.

        If the localized label already starts with "Level N - " (any
        language variant), display it as-is. Otherwise prefix with the level
        number so callers always get a non-empty, readable string.
        """
        translated = self._tr_deployment_level(label or '')
        if translated and (
            _LEVEL_PREFIX_RE.match(translated) or _LEVEL_PREFIX_RE_FR.match(translated)
        ):
            return translated
        return self.tr(
            'deployment.maturity.current_fmt',
            default='Level {level} — {label}',
            level=level_number,
            label=translated,
        )

    def _tr_deployment_check_item(self, check_item):
        key = _CHECK_ITEM_TR_KEY_BY_DB.get(check_item)
        return self.tr(key, default=check_item) if key else check_item

    # ------------------------------------------------------------------
    # Phase context (PART 5 + 6)
    # ------------------------------------------------------------------
    def _compute_current_phase(self, all_rows):
        """Return the DB phase string the organization is currently in.

        Defined as the lowest phase that is not 100% complete. If all phases
        are complete, return the last phase. Empty data returns the first.
        """
        if not all_rows:
            return _PHASES[0]
        for phase in _PHASES:
            items = [r for r in all_rows if r.get('phase') == phase]
            if not items:
                # No items for this phase: skip to the next.
                continue
            if not all(r.get('is_completed') for r in items):
                return phase
        return _PHASES[-1]

    # ------------------------------------------------------------------
    # Help popups (PART 1, PART 2)
    # ------------------------------------------------------------------
    def _show_deployment_page_help(self):
        title = self.tr('deployment.v2.help.page.title', default='About Deployment')
        body = self.tr('deployment.v2.help.page.body', default='')
        self._show_deployment_help_popup(title, body)

    def _show_deployment_checklist_help(self):
        title = self.tr(
            'deployment.v2.help.checklist.title',
            default='About the Deployment Checklist',
        )
        body = self.tr('deployment.v2.help.checklist.body', default='')
        self._show_deployment_help_popup(title, body)

    def _show_deployment_maturity_help(self):
        title = self.tr(
            'deployment.v2.help.maturity.title',
            default='About the Maturity Assessment',
        )
        body = self.tr('deployment.v2.help.maturity.body', default='')
        self._show_deployment_help_popup(title, body)

    def _show_deployment_help_popup(self, title, body):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        try:
            popup = tk.Toplevel(parent)
        except Exception:
            return
        popup.title(title or '')
        try:
            popup.transient(parent)
        except tk.TclError:
            pass
        popup.resizable(False, False)

        outer = ttk.Frame(popup, padding=(16, 14))
        outer.pack(fill='both', expand=True)

        ttk.Label(outer, text=title, font=('Segoe UI', 13, 'bold')).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        try:
            bg_color = ttk.Style(popup).lookup('TFrame', 'background') or ''
        except tk.TclError:
            bg_color = ''
        if not bg_color:
            try:
                bg_color = popup.cget('background')
            except tk.TclError:
                bg_color = '#ffffff'

        text = tk.Text(
            outer,
            wrap='word',
            height=26,
            width=80,
            relief='flat',
            borderwidth=0,
            font=('Segoe UI', 10),
            background=bg_color,
        )
        text.insert('1.0', body or '')
        text.configure(state='disabled')
        text.pack(fill='both', expand=True)

        ttk.Button(
            outer,
            text=self.tr('deployment.v2.help.close', default='Close'),
            command=popup.destroy,
        ).pack(anchor='e', pady=(10, 0))

        popup.update_idletasks()
        try:
            x = parent.winfo_rootx() + 80
            y = parent.winfo_rooty() + 60
            popup.geometry(f'+{x}+{y}')
        except Exception:
            pass
        try:
            popup.deiconify()
            popup.lift()
            popup.focus_force()
        except tk.TclError:
            pass
        try:
            popup.grab_set()
        except tk.TclError:
            pass
        popup.bind('<Escape>', lambda _e: popup.destroy())

    # ------------------------------------------------------------------
    # Page entry point
    # ------------------------------------------------------------------
    def _build_deployment_page(self, frm):
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        # Header row hosts the page header and the page-level "?" help button.
        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        header = create_page_header(
            header_row,
            'deployment.page.title',
            'deployment.page.subtitle',
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_deployment_page_help,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)

        nb = ttk.Notebook(frm)
        nb.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=PADY)
        self._deployment_notebook = nb

        checklist_frame = ttk.Frame(nb)
        checklist_frame.grid_rowconfigure(0, weight=1)
        checklist_frame.grid_columnconfigure(0, weight=1)
        nb.add(checklist_frame, text=self.tr('deployment.tab.checklist', default='Deployment Checklist'))

        maturity_frame = ttk.Frame(nb)
        maturity_frame.grid_rowconfigure(0, weight=1)
        maturity_frame.grid_columnconfigure(0, weight=1)
        nb.add(maturity_frame, text=self.tr('deployment.tab.maturity', default='Maturity Assessment'))

        self._build_checklist_tab(checklist_frame)
        self._build_maturity_tab(maturity_frame)

        nb.bind('<<NotebookTabChanged>>', self._on_deployment_tab_changed)

    def _on_deployment_tab_changed(self, _event=None):
        if getattr(self, '_ui_rebuilding', False):
            return
        try:
            idx = self._deployment_notebook.index('current')
        except Exception:
            return
        if idx == 0:
            self._refresh_checklist_tab()
        else:
            self._refresh_maturity_tab()

    # ------------------------------------------------------------------
    # Deployment Checklist tab
    # ------------------------------------------------------------------
    def _build_checklist_tab(self, frm):
        # Layout rows:
        #   0 — tab heading + "?" help button
        #   1 — heading subtext
        #   2 — phase context banner (current phase + done/total)
        #   3 — filter row
        #   4 — overall progress bar
        #   5 — scrollable phase sections (expands) / empty state
        #   6 — save button row + dirty-state indicator
        #   7 — framework alignment footer
        # Reset the parent's row 0 weight (the page builder marks it as
        # expandable for the legacy single-section layout); only row 5
        # should grow with the window.
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(5, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        # ---- tab heading + tab-level "?" help button ----
        title_row = ttk.Frame(frm)
        title_row.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 2))
        title_row.grid_columnconfigure(2, weight=1)
        ttk.Label(
            title_row,
            text=self.tr(
                'deployment.v2.checklist.heading',
                default='Phased Deployment Checklist',
            ),
            font=('Segoe UI', 13, 'bold'),
        ).grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=self._show_deployment_checklist_help,
        ).grid(row=0, column=1, sticky='w')

        # ---- heading subtext ----
        ttk.Label(
            frm,
            text=self.tr(
                'deployment.v2.checklist.subtext',
                default=(
                    'Track operational rollout phase by phase. Each item carries '
                    'Evidence and Notes for audit traceability.'
                ),
            ),
            foreground=get_muted_foreground(),
            wraplength=900,
            justify='left',
        ).grid(row=1, column=0, sticky='w', padx=PADX, pady=(0, 6))

        # ---- phase context banner (PART 5) ----
        self._depl_phase_banner_lbl = ttk.Label(frm, text='', font=('Segoe UI', 9))
        self._depl_phase_banner_lbl.grid(row=2, column=0, sticky='w', padx=PADX, pady=(0, 4))

        # ---- header / filter row ----
        header = ttk.Frame(frm)
        header.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(2, 2))
        header.grid_columnconfigure(2, weight=1)

        ttk.Label(header, text=self.tr('deployment.checklist.filter.phase', default='Filter by phase:')).grid(row=0, column=0, sticky='w')
        all_phases_label = self.tr('deployment.v2.phase.all', default='All phases')
        self._depl_phase_all_label = all_phases_label
        self._depl_phase_display_to_key = {all_phases_label: None}
        phase_values = [all_phases_label]
        for phase in _PHASES:
            display = self._tr_deployment_phase(phase)
            self._depl_phase_display_to_key[display] = phase
            phase_values.append(display)
        self._depl_phase_var = tk.StringVar(value=all_phases_label)
        phase_cb = ttk.Combobox(
            header,
            textvariable=self._depl_phase_var,
            state='readonly',
            values=phase_values,
            width=36,
        )
        phase_cb.grid(row=0, column=1, sticky='w', padx=(6, 0))
        phase_cb.bind('<<ComboboxSelected>>', lambda _e: self._refresh_checklist_tab())

        # ---- overall progress bar ----
        prog_frame = ttk.Frame(frm)
        prog_frame.grid(row=4, column=0, sticky='ew', padx=PADX, pady=(2, 2))
        prog_frame.grid_columnconfigure(1, weight=1)
        ttk.Label(prog_frame, text=self.tr('deployment.checklist.overall', default='Overall:')).grid(row=0, column=0, sticky='w')
        self._depl_overall_bar = ttk.Progressbar(prog_frame, maximum=100, length=300)
        self._depl_overall_bar.grid(row=0, column=1, sticky='ew', padx=(6, 6))
        self._depl_overall_lbl = ttk.Label(prog_frame, text='0 / 0')
        self._depl_overall_lbl.grid(row=0, column=2, sticky='w')

        # ---- scrollable content area ----
        self._depl_scroll_wrap = ttk.Frame(frm)
        self._depl_scroll_wrap.grid(row=5, column=0, columnspan=2, sticky='nsew', padx=PADX)
        self._depl_scroll_wrap.grid_rowconfigure(0, weight=1)
        self._depl_scroll_wrap.grid_columnconfigure(0, weight=1)

        canvas = tk.Canvas(self._depl_scroll_wrap, highlightthickness=0)
        canvas.grid(row=0, column=0, sticky='nsew')
        vsb = ttk.Scrollbar(self._depl_scroll_wrap, orient='vertical', command=canvas.yview)
        vsb.grid(row=0, column=1, sticky='ns')
        canvas.configure(yscrollcommand=vsb.set)

        self._depl_scroll_canvas = canvas
        self._depl_inner = ttk.Frame(canvas)
        self._depl_inner_id = canvas.create_window((0, 0), window=self._depl_inner, anchor='nw')
        self._depl_inner.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all')),
        )
        canvas.bind('<Configure>', self._on_depl_canvas_resize)

        # ---- empty state (shown when seed data is wiped) ----
        self._depl_empty_state = create_empty_state(
            frm,
            icon='📋',
            title_key='deployment.v2.empty.checklist.title',
            body_key='deployment.v2.empty.checklist.body',
            tr_func=self.tr,
        )

        # ---- save button + dirty-state indicator ----
        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=6, column=0, sticky='ew', padx=PADX, pady=PADY)
        self._depl_save_btn = ttk.Button(
            btn_frame, text=self.tr('deployment.checklist.btn.save', default='Save Changes'), command=self._save_checklist
        )
        self._depl_save_btn.grid(row=0, column=0, sticky='w')
        self._depl_dirty_lbl = ttk.Label(btn_frame, text='', font=('Segoe UI', 9))
        self._depl_dirty_lbl.grid(row=0, column=1, sticky='w', padx=(10, 0))
        self._depl_saved_at_lbl = ttk.Label(btn_frame, text='', font=('Segoe UI', 9))
        self._depl_saved_at_lbl.grid(row=0, column=2, sticky='w', padx=(10, 0))
        self._depl_role_can_edit = role in (ROLES['REVIEWER'], ROLES['ADMIN'])
        if not self._depl_role_can_edit:
            self._depl_save_btn.config(state='disabled')

        # ---- framework alignment footer ----
        ttk.Label(
            frm,
            text=self.tr(
                'deployment.v2.framework_note.checklist',
                default=(
                    'Framework alignment: Annex G §2 (Phased Deployment); ISO 30401 §10 '
                    '(Improvement) — phased rollout with documented evidence is required '
                    'for ISO conformance audits.'
                ),
            ),
            font=('Segoe UI', 9),
            foreground=get_muted_foreground(),
            wraplength=900,
            justify='left',
        ).grid(row=7, column=0, sticky='w', padx=PADX, pady=(0, PADY))

        # runtime state
        # check_id -> {
        #   'var': BooleanVar, 'ev_text': tk.Text, 'nv_text': tk.Text
        # } (for the multi-line layout)
        # OR {'var': BooleanVar, 'ev': StringVar, 'nv': StringVar} for the
        # fallback single-line layout (Approach B). The save path inspects
        # which keys are present to read the values.
        self._depl_check_widgets = {}
        self._depl_rows_cache = []
        # Per-phase open/closed state (DB phase -> bool). Set lazily on first
        # render; once the user toggles a phase, that choice persists across
        # subsequent refreshes.
        self._depl_phase_open = {}
        # Dirty-state tracking (PART 2)
        self._depl_dirty = False
        self._depl_saved_at_after_id = None
        self._refresh_checklist_tab()
        self._update_dirty_indicator()

    def _on_depl_canvas_resize(self, event):
        self._depl_scroll_canvas.itemconfig(self._depl_inner_id, width=event.width)

    def _refresh_checklist_tab(self):
        phase_sel = self._depl_phase_var.get()
        phase_filter = self._depl_phase_display_to_key.get(phase_sel)
        rows = list_deployment_checklist(phase_filter=phase_filter)
        # Preserve any pending in-memory edits (e.g. toggled checkboxes that
        # haven't been Saved yet) when this refresh is triggered by a
        # collapsible-section toggle rather than a fresh load.
        pending_by_id = {}
        for prev in self._depl_rows_cache:
            cid = prev.get('id')
            w = self._depl_check_widgets.get(cid)
            if w is not None:
                pending_by_id[cid] = (
                    1 if w['var'].get() else 0,
                    self._read_widget_evidence(w),
                    self._read_widget_notes(w),
                )
        for r in rows:
            cid = r.get('id')
            if cid in pending_by_id:
                done, ev, nv = pending_by_id[cid]
                r['is_completed'] = done
                r['evidence_reference'] = ev
                r['notes'] = nv
        self._depl_rows_cache = rows

        # The phase context banner reflects the entire dataset, not the
        # currently filtered view, so we always need a full snapshot.
        all_rows = list_deployment_checklist()
        all_done_total = sum(1 for r in all_rows if r.get('is_completed'))
        all_total = len(all_rows)
        current_phase = self._compute_current_phase(all_rows)
        banner_text = self.tr(
            'deployment.v2.phase_banner.format',
            default='Currently in: {phase} \u2022 {done} of {total} items completed across all phases',
            phase=self._tr_deployment_phase(current_phase),
            done=all_done_total,
            total=all_total,
        )
        if hasattr(self, '_depl_phase_banner_lbl'):
            self._depl_phase_banner_lbl.config(text=banner_text)

        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        editable = role in (ROLES['REVIEWER'], ROLES['ADMIN'])

        # clear old widgets
        for w in self._depl_inner.winfo_children():
            w.destroy()
        self._depl_check_widgets.clear()

        # ---- empty state (PART 5) ----
        # Empty state only renders when ALL phases have zero items (seed
        # wiped). When the dataset has items but the current filter excludes
        # them, we let the normal "no items in this phase" message show.
        if hasattr(self, '_depl_empty_state') and hasattr(self, '_depl_scroll_wrap'):
            if not all_rows:
                self._depl_scroll_wrap.grid_remove()
                self._depl_empty_state.grid(row=5, column=0, columnspan=2, sticky='nsew', padx=PADX, pady=PADY)
                self._depl_overall_bar['value'] = 0
                self._depl_overall_lbl.config(text='0 / 0')
                if hasattr(self, '_depl_save_btn'):
                    try:
                        self._depl_save_btn.config(state='disabled')
                    except tk.TclError:
                        pass
                return
            else:
                self._depl_empty_state.grid_remove()
                self._depl_scroll_wrap.grid()

        # group filtered rows by phase
        by_phase = {}
        for r in rows:
            by_phase.setdefault(r['phase'], []).append(r)

        # Overall progress reflects the *filtered* view (matching the prior
        # behavior when a single phase is selected).
        filt_done = sum(1 for r in rows if r.get('is_completed'))
        filt_total = len(rows)
        self._depl_overall_bar['value'] = int(filt_done / filt_total * 100) if filt_total else 0
        self._depl_overall_lbl.config(text=f'{filt_done} / {filt_total}')

        # Initialize per-phase open/closed state on first render: the
        # current phase is expanded, all others collapsed.
        if not self._depl_phase_open:
            for phase in _PHASES:
                self._depl_phase_open[phase] = (phase == current_phase)

        row_idx = 0
        for phase in _PHASES:
            # When a specific phase filter is active, only render that phase.
            if phase_filter and phase != phase_filter:
                continue
            items = by_phase.get(phase, [])
            if not items and phase_filter:
                continue

            # When a single phase is selected we always show its body.
            if phase_filter:
                is_open = True
            else:
                is_open = bool(self._depl_phase_open.get(phase, False))

            self._render_phase_section(
                parent=self._depl_inner,
                row=row_idx,
                phase=phase,
                items=items,
                editable=editable,
                is_open=is_open,
                allow_toggle=phase_filter is None,
            )
            row_idx += 1
        self._update_dirty_indicator()

    def _render_phase_section(self, parent, row, phase, items, editable, is_open, allow_toggle):
        """Render a single collapsible Phase section."""
        ph_done = sum(1 for r in items if r.get('is_completed'))
        ph_total = len(items)
        ph_pct = int(ph_done / ph_total * 100) if ph_total else 0

        ph_frame = ttk.Frame(parent, padding=(0, 0))
        ph_frame.grid(row=row, column=0, sticky='ew', padx=4, pady=(6, 2))
        ph_frame.grid_columnconfigure(0, weight=1)

        # Heading row: caret + phase title + progress bar + count.
        head = ttk.Frame(ph_frame)
        head.grid(row=0, column=0, sticky='ew')
        head.grid_columnconfigure(2, weight=1)

        caret = '\u25bc' if is_open else '\u25b6'
        head_lbl_text = f"{caret}  {self._tr_deployment_phase(phase)}"
        if allow_toggle:
            head_btn = ttk.Button(
                head,
                text=head_lbl_text,
                style='Toolbutton',
                command=lambda p=phase: self._toggle_phase_section(p),
            )
            head_btn.grid(row=0, column=0, sticky='w', padx=(0, 6))
        else:
            ttk.Label(head, text=head_lbl_text, font=('Segoe UI', 10, 'bold')).grid(
                row=0, column=0, sticky='w', padx=(0, 6),
            )
        bar = ttk.Progressbar(head, maximum=100, value=ph_pct, length=160)
        bar.grid(row=0, column=1, sticky='w', padx=(6, 6))
        ttk.Label(head, text=f'{ph_done} / {ph_total}').grid(row=0, column=2, sticky='w')

        if not is_open:
            return

        body = ttk.Frame(ph_frame, padding=(16, 4, 4, 4))
        body.grid(row=1, column=0, sticky='ew')
        body.grid_columnconfigure(0, weight=1)

        if not items:
            ttk.Label(
                body,
                text=self.tr('deployment.v2.phase.empty', default='No items in this phase yet.'),
                foreground='gray',
            ).grid(row=0, column=0, sticky='w', padx=2, pady=4)
            return

        for item_row, item in enumerate(items):
            cid = item['id']
            var = tk.BooleanVar(value=bool(item['is_completed']))
            ev_value = item.get('evidence_reference') or ''
            nv_value = item.get('notes') or ''

            # Per-item frame layout:
            #   row 0 \u2014 checkbox + item name (spans full width)
            #   row 1 \u2014 Evidence label + Text widget | Notes label + Text widget
            #   row 2 \u2014 completed-by stamp (when applicable)
            item_frame = ttk.Frame(body)
            item_frame.grid(row=item_row, column=0, sticky='ew', pady=4)
            item_frame.grid_columnconfigure(1, weight=1, minsize=280)
            item_frame.grid_columnconfigure(3, weight=2, minsize=320)

            cb = ttk.Checkbutton(
                item_frame,
                variable=var,
                text=self._tr_deployment_check_item(item['check_item']),
                command=self._mark_dirty,
            )
            cb.grid(row=0, column=0, columnspan=4, sticky='w', padx=(0, 12), pady=(0, 2))
            if not editable:
                cb.config(state='disabled')

            ttk.Label(
                item_frame,
                text=self.tr('deployment.checklist.item.evidence', default='Evidence:'),
            ).grid(row=1, column=0, sticky='nw', padx=(24, 4), pady=(2, 0))
            ev_text = tk.Text(
                item_frame,
                width=32,
                height=2,
                wrap='word',
                font=('Segoe UI', 9),
                undo=True,
            )
            ev_text.insert('1.0', ev_value)
            try:
                ev_text.edit_modified(False)
            except tk.TclError:
                pass
            ev_text.grid(row=1, column=1, sticky='ew', padx=(0, 8), pady=(2, 0))
            try:
                ev_text.configure(highlightthickness=1, relief='solid', borderwidth=1)
            except tk.TclError:
                pass
            if editable:
                ev_text.bind('<<Modified>>', self._on_text_modified, add='+')
                ev_text.bind('<KeyRelease>', lambda _e: self._mark_dirty(), add='+')
            else:
                ev_text.configure(state='disabled')

            ttk.Label(
                item_frame,
                text=self.tr('deployment.checklist.item.notes', default='Notes:'),
            ).grid(row=1, column=2, sticky='nw', padx=(8, 4), pady=(2, 0))
            notes_text = tk.Text(
                item_frame,
                width=40,
                height=2,
                wrap='word',
                font=('Segoe UI', 9),
                undo=True,
            )
            notes_text.insert('1.0', nv_value)
            try:
                notes_text.edit_modified(False)
            except tk.TclError:
                pass
            notes_text.grid(row=1, column=3, sticky='ew', pady=(2, 0))
            try:
                notes_text.configure(highlightthickness=1, relief='solid', borderwidth=1)
            except tk.TclError:
                pass
            if editable:
                notes_text.bind('<<Modified>>', self._on_text_modified, add='+')
                notes_text.bind('<KeyRelease>', lambda _e: self._mark_dirty(), add='+')
            else:
                notes_text.configure(state='disabled')

            self._depl_check_widgets[cid] = {
                'var': var,
                'ev_text': ev_text,
                'nv_text': notes_text,
            }

            if item.get('completed_by_name') and item['is_completed']:
                info = f"  \u2713 {item['completed_by_name']} @ {(item.get('completed_at') or '')[:10]}"
                ttk.Label(item_frame, text=info, foreground=get_muted_foreground()).grid(
                    row=2, column=0, columnspan=4, sticky='w', padx=(24, 0), pady=(2, 0)
                )

    # ------------------------------------------------------------------
    # Helpers \u2014 reading values from the per-item widgets and dirty tracking
    # ------------------------------------------------------------------
    def _read_widget_evidence(self, w):
        if 'ev_text' in w and hasattr(w['ev_text'], 'get'):
            try:
                return w['ev_text'].get('1.0', 'end-1c')
            except tk.TclError:
                return ''
        if 'ev' in w and hasattr(w['ev'], 'get'):
            return w['ev'].get()
        return ''

    def _read_widget_notes(self, w):
        if 'nv_text' in w and hasattr(w['nv_text'], 'get'):
            try:
                return w['nv_text'].get('1.0', 'end-1c')
            except tk.TclError:
                return ''
        if 'nv' in w and hasattr(w['nv'], 'get'):
            return w['nv'].get()
        return ''

    def _on_text_modified(self, event):
        # tk.Text fires <<Modified>> until the modified flag is reset; reset
        # it so subsequent edits keep firing.
        try:
            event.widget.edit_modified(False)
        except tk.TclError:
            pass
        self._mark_dirty()

    def _mark_dirty(self):
        if not getattr(self, '_depl_role_can_edit', False):
            return
        if not self._depl_dirty:
            self._depl_dirty = True
            self._update_dirty_indicator()

    def _update_dirty_indicator(self):
        if not hasattr(self, '_depl_dirty_lbl') or not hasattr(self, '_depl_save_btn'):
            return
        if not getattr(self, '_depl_role_can_edit', False):
            try:
                self._depl_save_btn.config(state='disabled')
            except tk.TclError:
                pass
            try:
                self._depl_dirty_lbl.config(text='', foreground=get_muted_foreground())
            except tk.TclError:
                pass
            return
        if self._depl_dirty:
            try:
                self._depl_save_btn.config(state='normal')
            except tk.TclError:
                pass
            try:
                self._depl_dirty_lbl.config(
                    text=self.tr(
                        'deployment.v2.checklist.unsaved_changes',
                        default='Unsaved changes',
                    ),
                    foreground=_UNSAVED_COLOR,
                )
            except tk.TclError:
                pass
        else:
            try:
                self._depl_save_btn.config(state='disabled')
            except tk.TclError:
                pass
            try:
                self._depl_dirty_lbl.config(
                    text=self.tr(
                        'deployment.v2.checklist.all_saved',
                        default='All changes saved',
                    ),
                    foreground=_SAVED_COLOR,
                )
            except tk.TclError:
                pass

    def _toggle_phase_section(self, phase):
        # Persist any in-flight edits so toggling never silently drops them.
        self._collect_checklist_edits_into_cache()
        self._depl_phase_open[phase] = not self._depl_phase_open.get(phase, False)
        self._refresh_checklist_tab()

    def _collect_checklist_edits_into_cache(self):
        """Copy any pending checkbox/Evidence/Notes edits back into the cached
        rows so they survive a re-render triggered by toggling a section.
        """
        for row in self._depl_rows_cache:
            cid = row.get('id')
            w = self._depl_check_widgets.get(cid)
            if not w:
                continue
            row['is_completed'] = 1 if w['var'].get() else 0
            row['evidence_reference'] = self._read_widget_evidence(w)
            row['notes'] = self._read_widget_notes(w)

    def _save_checklist(self):
        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        if role not in (ROLES['REVIEWER'], ROLES['ADMIN']):
            messagebox.showwarning(
                self.tr('deployment.checklist.dialog.access_denied_title', default='Access Denied'),
                self.tr('deployment.checklist.dialog.access_denied_msg', default='Only Reviewers and Admins can save checklist changes.'))
            return
        # Capture the latest in-memory edits from the visible widgets first
        # (some rows may live in collapsed sections and have no widget yet).
        self._collect_checklist_edits_into_cache()
        for row in self._depl_rows_cache:
            cid = row['id']
            update_deployment_check(
                check_id=cid,
                is_completed=bool(row.get('is_completed')),
                actor_id=actor_id,
                evidence_reference=row.get('evidence_reference') or '',
                notes=row.get('notes') or '',
            )
        # Reset dirty state and surface the transient "Saved at HH:MM" toast.
        self._depl_dirty = False
        self._show_saved_at_toast()
        self._refresh_checklist_tab()

    def _show_saved_at_toast(self):
        """Flash a "Saved at HH:MM" label for 2 seconds next to the indicator."""
        if not hasattr(self, '_depl_saved_at_lbl'):
            return
        now_str = datetime.now().strftime('%H:%M')
        text = self.tr(
            'deployment.v2.checklist.saved_at',
            default='Saved at {time}',
            time=now_str,
        )
        try:
            self._depl_saved_at_lbl.config(text=text, foreground=_SAVED_COLOR)
        except tk.TclError:
            return
        # Cancel any pending fade-out from a prior save.
        prev = getattr(self, '_depl_saved_at_after_id', None)
        if prev is not None:
            try:
                self.after_cancel(prev)
            except (tk.TclError, ValueError):
                pass
        try:
            self._depl_saved_at_after_id = self.after(2000, self._clear_saved_at_toast)
        except tk.TclError:
            self._depl_saved_at_after_id = None

    def _clear_saved_at_toast(self):
        self._depl_saved_at_after_id = None
        if hasattr(self, '_depl_saved_at_lbl'):
            try:
                self._depl_saved_at_lbl.config(text='')
            except tk.TclError:
                pass

    # ------------------------------------------------------------------
    # Maturity Assessment tab
    # ------------------------------------------------------------------
    def _build_maturity_tab(self, frm):
        # Layout rows:
        #   0 — tab heading + "?" help button
        #   1 — heading subtext
        #   2 — current level banner
        #   3 — New Assessment button
        #   4 — assessment history treeview (expands) / empty state
        #   5 — action bar (Open / Edit / Delete + hint)
        #   6 — framework alignment footer
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(4, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        # ---- tab heading + tab-level "?" help button ----
        title_row = ttk.Frame(frm)
        title_row.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 2))
        title_row.grid_columnconfigure(2, weight=1)
        ttk.Label(
            title_row,
            text=self.tr(
                'deployment.v2.maturity.heading',
                default='KM Maturity Assessment',
            ),
            font=('Segoe UI', 13, 'bold'),
        ).grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=self._show_deployment_maturity_help,
        ).grid(row=0, column=1, sticky='w')

        # ---- heading subtext ----
        ttk.Label(
            frm,
            text=self.tr(
                'deployment.v2.maturity.subtext',
                default=(
                    'Periodic snapshots of organizational maturity per Annex G. '
                    'Quarterly or annual cadence recommended.'
                ),
            ),
            foreground=get_muted_foreground(),
            wraplength=900,
            justify='left',
        ).grid(row=1, column=0, sticky='w', padx=PADX, pady=(0, 6))

        # ---- current level banner ----
        banner = ttk.Frame(frm)
        banner.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(2, 4))
        banner.grid_columnconfigure(1, weight=1)
        ttk.Label(banner, text=self.tr('deployment.maturity.current_level', default='Current Maturity Level:')).grid(row=0, column=0, sticky='w')
        self._mat_current_lbl = ttk.Label(banner, text='—', font=('', 12, 'bold'))
        self._mat_current_lbl.grid(row=0, column=1, sticky='w', padx=(8, 0))

        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        self._mat_role_is_admin = role == ROLES['ADMIN']
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(0, 4))
        new_btn = ttk.Button(btn_frame, text=self.tr('deployment.maturity.btn.new', default='New Assessment'), command=self._open_new_assessment_dialog)
        new_btn.grid(row=0, column=0, sticky='w')
        if role != ROLES['ADMIN']:
            new_btn.config(state='disabled')
        self._mat_new_btn = new_btn

        # ---- treeview wrapper (so we can swap with the empty state) ----
        self._mat_tv_wrap = ttk.Frame(frm)
        self._mat_tv_wrap.grid(row=4, column=0, columnspan=2, sticky='nsew', padx=PADX, pady=(0, PADY))
        self._mat_tv_wrap.grid_rowconfigure(0, weight=1)
        self._mat_tv_wrap.grid_columnconfigure(0, weight=1)

        cols = ('date', 'level', 'label', 'assessed_by')
        tv = ttk.Treeview(self._mat_tv_wrap, columns=cols, show='headings', height=14, selectmode='browse')
        for col, txt, w in (
            ('date', self.tr('deployment.maturity.col.date', default='Date'), 110),
            ('level', self.tr('deployment.maturity.col.level', default='Level'), 60),
            ('label', self.tr('deployment.maturity.col.label', default='Label'), 320),
            ('assessed_by', self.tr('deployment.maturity.col.assessed_by', default='Assessed By'), 180),
        ):
            tv.heading(col, text=txt)
            tv.column(col, width=w, anchor='w')
        tv.grid(row=0, column=0, sticky='nsew')

        vsb = ttk.Scrollbar(self._mat_tv_wrap, orient='vertical', command=tv.yview)
        vsb.grid(row=0, column=1, sticky='ns')
        tv.configure(yscrollcommand=vsb.set)

        self._mat_tv = tv
        # iid -> assessment id (so the treeview's row identity maps back to DB)
        self._mat_id_by_iid = {}
        tv.bind('<<TreeviewSelect>>', lambda _e: self._mat_update_action_state(), add='+')
        tv.bind('<Double-1>', lambda _e: self._mat_open_selected(), add='+')

        # ---- empty state ----
        self._mat_empty_state = create_empty_state(
            frm,
            icon='📈',
            title_key='deployment.v2.empty.maturity.title',
            body_key='deployment.v2.empty.maturity.body',
            tr_func=self.tr,
        )

        # ---- action bar (Open / Edit / Delete + hint) ----
        action_bar = ttk.Frame(frm)
        action_bar.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(0, 4))
        self._mat_open_btn = ttk.Button(
            action_bar,
            text=self.tr('deployment.v2.maturity.btn.open', default='Open Assessment'),
            command=self._mat_open_selected,
            state='disabled',
        )
        self._mat_open_btn.grid(row=0, column=0, padx=(0, 6))
        self._mat_edit_btn = ttk.Button(
            action_bar,
            text=self.tr('deployment.v2.maturity.btn.edit', default='Edit Assessment'),
            command=self._mat_edit_selected,
            state='disabled',
        )
        self._mat_edit_btn.grid(row=0, column=1, padx=(0, 6))
        self._mat_delete_btn = ttk.Button(
            action_bar,
            text=self.tr('deployment.v2.maturity.btn.delete', default='Delete Assessment'),
            command=self._mat_delete_selected,
            state='disabled',
        )
        self._mat_delete_btn.grid(row=0, column=2, padx=(0, 6))
        self._mat_hint_lbl = ttk.Label(
            action_bar,
            text=self.tr('deployment.v2.maturity.hint.select', default='Select an assessment to act.'),
            foreground=get_muted_foreground(),
        )
        self._mat_hint_lbl.grid(row=0, column=3, sticky='w', padx=(8, 0))
        action_bar.grid_columnconfigure(3, weight=1)

        # ---- framework alignment footer ----
        ttk.Label(
            frm,
            text=self.tr(
                'deployment.v2.framework_note.maturity',
                default=(
                    'Framework alignment: Annex G §3 (Maturity Assessment); CMM-aligned '
                    '5-level scale (0-4). Latest assessment feeds the Reports & Evidence '
                    'pack and informs the next Strategy revision.'
                ),
            ),
            font=('Segoe UI', 9),
            foreground=get_muted_foreground(),
            wraplength=900,
            justify='left',
        ).grid(row=6, column=0, sticky='w', padx=PADX, pady=(0, PADY))

        self._refresh_maturity_tab()

    def _refresh_maturity_tab(self):
        if not hasattr(self, '_mat_tv'):
            return
        rows = list_maturity_assessments(limit=20)
        self._mat_tv.delete(*self._mat_tv.get_children())
        self._mat_id_by_iid = {}
        for r in rows:
            iid = self._mat_tv.insert('', 'end', values=(
                r.get('assessment_date') or '',
                r.get('current_level', ''),
                self._tr_deployment_level(r.get('level_label') or ''),
                r.get('assessed_by_name') or '',
            ))
            try:
                self._mat_id_by_iid[iid] = int(r.get('id'))
            except (TypeError, ValueError):
                pass
        if rows:
            latest = rows[0]
            self._mat_current_lbl.config(
                text=self._format_current_level(
                    latest.get('current_level'),
                    latest.get('level_label') or '',
                )
            )
        else:
            self._mat_current_lbl.config(text=self.tr('deployment.maturity.no_assessments', default='No assessments yet'))

        # Empty state toggle (PART 5).
        if hasattr(self, '_mat_empty_state') and hasattr(self, '_mat_tv_wrap'):
            if rows:
                self._mat_empty_state.grid_remove()
                self._mat_tv_wrap.grid()
            else:
                self._mat_tv_wrap.grid_remove()
                self._mat_empty_state.grid(row=4, column=0, columnspan=2, sticky='nsew', padx=PADX, pady=(0, PADY))

        self._mat_update_action_state()

    # ------------------------------------------------------------------
    # Maturity action bar — selection / Open / Edit / Delete (PART 3)
    # ------------------------------------------------------------------
    def _mat_selected_id(self):
        tv = getattr(self, '_mat_tv', None)
        if tv is None or not hasattr(tv, 'selection'):
            return None
        sel = tv.selection()
        if not sel:
            return None
        return self._mat_id_by_iid.get(sel[0])

    def _mat_update_action_state(self):
        has_selection = self._mat_selected_id() is not None
        is_admin = bool(getattr(self, '_mat_role_is_admin', False))
        for attr, requires_admin in (
            ('_mat_open_btn', False),
            ('_mat_edit_btn', True),
            ('_mat_delete_btn', True),
        ):
            btn = getattr(self, attr, None)
            if btn is None:
                continue
            try:
                if has_selection and (not requires_admin or is_admin):
                    btn.configure(state='normal')
                else:
                    btn.configure(state='disabled')
            except tk.TclError:
                pass

    def _mat_open_selected(self):
        aid = self._mat_selected_id()
        if aid is None:
            return
        record = get_maturity_assessment(aid)
        if record is None:
            return
        self._mat_show_detail_dialog(record)

    def _mat_show_detail_dialog(self, record):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr(
            'deployment.v2.maturity.dialog.open_title',
            default='Assessment Details',
        ))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, False)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr(
                'deployment.v2.maturity.dialog.open_title',
                default='Assessment Details',
            ),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        body.grid_columnconfigure(1, weight=1)

        scalar_rows = [
            (
                self.tr('deployment.maturity.col.date', default='Date'),
                record.get('assessment_date') or '—',
            ),
            (
                self.tr('deployment.maturity.col.level', default='Level'),
                str(record.get('current_level', '')),
            ),
            (
                self.tr('deployment.maturity.col.label', default='Label'),
                self._tr_deployment_level(record.get('level_label') or '') or '—',
            ),
            (
                self.tr('deployment.maturity.col.assessed_by', default='Assessed By'),
                record.get('assessed_by_name') or '—',
            ),
        ]
        for r, (label, value) in enumerate(scalar_rows):
            ttk.Label(body, text=label + ':', font=('Segoe UI', 10, 'bold')).grid(
                row=r, column=0, sticky='nw', padx=(0, 10), pady=2,
            )
            ttk.Label(body, text=str(value), wraplength=420, justify='left').grid(
                row=r, column=1, sticky='w', pady=2,
            )

        text_rows = [
            (
                self.tr('deployment.maturity.field.evidence_summary', default='Evidence Summary'),
                record.get('evidence_summary') or '—',
            ),
            (
                self.tr('deployment.maturity.field.risks_identified', default='Risks Identified'),
                record.get('risks_identified') or '—',
            ),
            (
                self.tr('deployment.maturity.field.next_focus', default='Next Focus'),
                record.get('next_focus') or '—',
            ),
        ]
        next_row = len(scalar_rows)
        for offset, (label, value) in enumerate(text_rows):
            ttk.Label(body, text=label + ':', font=('Segoe UI', 10, 'bold')).grid(
                row=next_row + offset, column=0, sticky='nw', padx=(0, 10), pady=(8, 2),
            )
            ttk.Label(
                body,
                text=str(value),
                wraplength=420,
                justify='left',
            ).grid(row=next_row + offset, column=1, sticky='w', pady=(8, 2))

        ttk.Button(
            outer,
            text=self.tr('deployment.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass
        dlg.bind('<Escape>', lambda _e: dlg.destroy())

    def _mat_edit_selected(self):
        if not getattr(self, '_mat_role_is_admin', False):
            return
        aid = self._mat_selected_id()
        if aid is None:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr(
                'deployment.v2.maturity.confirm.edit',
                default='Editing a past assessment changes the maturity history record. Continue?',
            ),
        ):
            return
        record = get_maturity_assessment(aid)
        if record is None:
            return
        self._open_new_assessment_dialog(record=record)

    def _mat_delete_selected(self):
        if not getattr(self, '_mat_role_is_admin', False):
            return
        aid = self._mat_selected_id()
        if aid is None:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr(
                'deployment.v2.maturity.confirm.delete',
                default='Delete this assessment record? This cannot be undone.',
            ),
        ):
            return
        actor_id, _role = get_current_user(self)
        try:
            delete_maturity_assessment(aid, actor_id=actor_id)
        except Exception as exc:
            messagebox.showerror(
                self.tr('common.dialog.error_title', default='Error'),
                str(exc),
            )
            return
        self._refresh_maturity_tab()

    # ------------------------------------------------------------------
    # New / Edit Maturity Assessment dialog (PART 3 + PART 4)
    # ------------------------------------------------------------------
    def _open_new_assessment_dialog(self, record=None):
        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        if role != ROLES['ADMIN']:
            messagebox.showwarning(
                self.tr('deployment.maturity.dialog.access_denied_title', default='Access Denied'),
                self.tr('deployment.maturity.dialog.access_denied_msg', default='Only Admins can record maturity assessments.'))
            return

        is_edit = record is not None

        dlg = tk.Toplevel(self)
        if is_edit:
            dlg.title(self.tr(
                'deployment.v2.maturity.dialog.edit_title',
                default='Edit Maturity Assessment',
            ))
        else:
            dlg.title(self.tr('deployment.maturity.dialog.title', default='New Maturity Assessment'))
        dlg.resizable(False, False)
        dlg.grab_set()

        body = ttk.Frame(dlg, padding=(PADX, PADY, PADX, PADY))
        body.grid(row=0, column=0, sticky='nsew')
        body.grid_columnconfigure(1, weight=1)

        # date
        ttk.Label(body, text=self.tr('deployment.maturity.field.assessment_date', default='Assessment Date:')).grid(row=0, column=0, sticky='w', pady=4)
        date_var = tk.StringVar(
            value=(record.get('assessment_date') if is_edit and record.get('assessment_date')
                   else date.today().isoformat()),
        )
        ttk.Entry(body, textvariable=date_var, width=14).grid(row=0, column=1, sticky='w', padx=(8, 0))

        # level radio buttons (CMM-aligned 0-4 scale, dual labels)
        ttk.Label(body, text=self.tr('deployment.maturity.field.level', default='Maturity Level:')).grid(row=1, column=0, sticky='nw', pady=(8, 0))
        initial_level = 0
        if is_edit:
            try:
                initial_level = int(record.get('current_level') or 0)
            except (TypeError, ValueError):
                initial_level = 0
        level_var = tk.IntVar(value=initial_level)
        lvl_frame = ttk.Frame(body)
        lvl_frame.grid(row=1, column=1, sticky='w', padx=(8, 0), pady=(8, 0))
        for val, lbl, tr_key in _LEVELS:
            ttk.Radiobutton(
                lvl_frame,
                text=self.tr(tr_key, default=lbl),
                variable=level_var,
                value=val,
            ).pack(anchor='w')

        # evidence summary
        ttk.Label(body, text=self.tr('deployment.maturity.field.evidence_summary', default='Evidence Summary:')).grid(row=2, column=0, sticky='nw', pady=(8, 0))
        ev_text = tk.Text(body, width=48, height=4, wrap='word')
        ev_text.grid(row=2, column=1, sticky='ew', padx=(8, 0), pady=(8, 0))
        self._attach_placeholder(
            ev_text,
            self.tr(
                'deployment.v2.dialog.placeholder.evidence',
                default=(
                    'What evidence supports this maturity level? E.g., audit results, '
                    'KPI trends, completed milestones...'
                ),
            ),
            initial_value=(record.get('evidence_summary') if is_edit else ''),
        )

        # risks
        ttk.Label(body, text=self.tr('deployment.maturity.field.risks_identified', default='Risks Identified:')).grid(row=3, column=0, sticky='nw', pady=(8, 0))
        risk_text = tk.Text(body, width=48, height=3, wrap='word')
        risk_text.grid(row=3, column=1, sticky='ew', padx=(8, 0), pady=(8, 0))
        self._attach_placeholder(
            risk_text,
            self.tr(
                'deployment.v2.dialog.placeholder.risks',
                default=(
                    'What risks could regress maturity? E.g., key person dependencies, '
                    'governance gaps, low engagement...'
                ),
            ),
            initial_value=(record.get('risks_identified') if is_edit else ''),
        )

        # next focus
        ttk.Label(body, text=self.tr('deployment.maturity.field.next_focus', default='Next Focus:')).grid(row=4, column=0, sticky='nw', pady=(8, 0))
        next_text = tk.Text(body, width=48, height=3, wrap='word')
        next_text.grid(row=4, column=1, sticky='ew', padx=(8, 0), pady=(8, 0))
        self._attach_placeholder(
            next_text,
            self.tr(
                'deployment.v2.dialog.placeholder.next_focus',
                default=(
                    'What is the next focus to advance maturity? E.g., expand to all '
                    'departments, formalize KPIs, build community of practice...'
                ),
            ),
            initial_value=(record.get('next_focus') if is_edit else ''),
        )

        # buttons
        btn_row = ttk.Frame(body)
        btn_row.grid(row=5, column=0, columnspan=2, sticky='e', pady=(12, 0))

        def _save():
            lv = level_var.get()
            lbl_by_value = {val: text for val, text, _key in _LEVELS}
            lbl = lbl_by_value.get(lv, '')
            payload = {
                'assessment_date': date_var.get().strip() or date.today().isoformat(),
                'current_level': lv,
                'level_label': lbl,
                'evidence_summary': self._read_placeholder_text(ev_text).strip(),
                'risks_identified': self._read_placeholder_text(risk_text).strip(),
                'next_focus': self._read_placeholder_text(next_text).strip(),
            }
            if is_edit:
                update_maturity_assessment(record.get('id'), payload, actor_id=actor_id)
            else:
                payload['assessed_by_actor_id'] = actor_id
                insert_maturity_assessment(payload)
            dlg.destroy()
            self._refresh_maturity_tab()

        ttk.Button(btn_row, text=self.tr('deployment.maturity.btn.save', default='Save'), command=_save).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(btn_row, text=self.tr('deployment.maturity.btn.cancel', default='Cancel'), command=dlg.destroy).grid(row=0, column=1)

    # ------------------------------------------------------------------
    # Placeholder text for tk.Text widgets (PART 4)
    # ------------------------------------------------------------------
    def _attach_placeholder(self, text_widget, placeholder, initial_value=''):
        """Show ``placeholder`` in ``text_widget`` until the user types.

        ``tk.Text`` has no native placeholder. We insert the placeholder in a
        muted color, swap to the normal foreground on FocusIn, and re-insert
        the placeholder on FocusOut if the user left the widget empty.
        """
        if not hasattr(text_widget, 'insert'):
            return
        try:
            normal_fg = text_widget.cget('foreground') or ''
        except tk.TclError:
            normal_fg = ''
        muted_fg = get_muted_foreground()
        # Prefer a dim italic look for the placeholder to match common UI
        # conventions; the underlying tag carries the muted color too.
        try:
            text_widget.tag_configure('_placeholder', foreground=muted_fg)
        except tk.TclError:
            pass
        # Stash the placeholder text on the widget so the FocusIn/FocusOut
        # handlers (and the read helper) can recover it without closure
        # references.
        text_widget._dep_placeholder = placeholder
        text_widget._dep_placeholder_normal_fg = normal_fg

        if initial_value:
            text_widget.delete('1.0', 'end')
            text_widget.insert('1.0', initial_value)
            text_widget._dep_placeholder_active = False
            try:
                if normal_fg:
                    text_widget.configure(foreground=normal_fg)
            except tk.TclError:
                pass
        else:
            text_widget.delete('1.0', 'end')
            text_widget.insert('1.0', placeholder)
            text_widget.tag_add('_placeholder', '1.0', 'end')
            try:
                text_widget.configure(foreground=muted_fg)
            except tk.TclError:
                pass
            text_widget._dep_placeholder_active = True

        text_widget.bind('<FocusIn>', self._on_placeholder_focus_in, add='+')
        text_widget.bind('<FocusOut>', self._on_placeholder_focus_out, add='+')

    def _on_placeholder_focus_in(self, event):
        widget = event.widget
        if not getattr(widget, '_dep_placeholder_active', False):
            return
        try:
            widget.delete('1.0', 'end')
            normal_fg = getattr(widget, '_dep_placeholder_normal_fg', '') or ''
            if normal_fg:
                widget.configure(foreground=normal_fg)
            else:
                widget.configure(foreground='')
        except tk.TclError:
            pass
        widget._dep_placeholder_active = False

    def _on_placeholder_focus_out(self, event):
        widget = event.widget
        try:
            current = widget.get('1.0', 'end-1c')
        except tk.TclError:
            return
        if current.strip():
            return
        placeholder = getattr(widget, '_dep_placeholder', '')
        if not placeholder:
            return
        try:
            widget.delete('1.0', 'end')
            widget.insert('1.0', placeholder)
            widget.tag_add('_placeholder', '1.0', 'end')
            widget.configure(foreground=get_muted_foreground())
        except tk.TclError:
            pass
        widget._dep_placeholder_active = True

    def _read_placeholder_text(self, text_widget):
        """Return the user's input from a ``tk.Text``, ignoring the placeholder."""
        try:
            value = text_widget.get('1.0', 'end-1c')
        except tk.TclError:
            return ''
        if getattr(text_widget, '_dep_placeholder_active', False):
            return ''
        return value
