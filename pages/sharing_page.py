from data.clock import utc_now
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

from governance import get_current_user
from policy.sharing_policy import (
    can_manage_improvement_action,
    can_issue_recognition,
    can_manage_communities,
    can_manage_onboarding,
    can_propose_feedback_promotion,
    can_manage_routines,
    can_review_feedback_promotion,
    can_resolve_feedback,
)
from services.sharing_service import (
    add_community_highlight,
    add_community_member,
    add_routine_participant,
    create_community_group,
    create_contribution_routine,
    create_feedback_entry,
    create_feedback_item,
    create_feedback_promotion,
    create_onboarding_item,
    create_recognition_entry,
    delete_contribution_routine,
    delete_onboarding_item,
    delete_recognition_entry,
    get_community_group,
    get_contribution_routine,
    get_feedback_item,
    get_onboarding_item,
    get_recognition_entry,
    get_sharing_metrics_snapshot,
    list_feedback_promotions,
    list_audit_inputs,
    list_improvement_actions,
    list_active_routines_for_actor,
    list_communities,
    list_community_highlights,
    list_community_members,
    list_feedback_entries,
    list_feedback_items,
    list_onboarding_items_for_actor,
    list_recognition_entries,
    list_routine_participants,
    mark_onboarding_complete,
    remove_community_member,
    review_feedback_promotion,
    set_audit_input_disposition,
    set_contribution_routine_status,
    set_improvement_action_status,
    set_feedback_item_status,
    set_feedback_status,
    update_community_group,
    update_contribution_routine,
    update_feedback_item,
    update_onboarding_item,
    update_recognition_entry,
)
from services.evidence_service import export_feedback_promotion_dossier_file
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import (
    BUTTON_PAD_X,
    CARD_PAD,
    PAGE_PAD_X,
    PAGE_PAD_Y,
    SECTION_GAP,
    create_action_bar,
    create_empty_state,
    create_help_button,
    create_metric_card,
    create_page_header,
)


class SharingPageMixin:
    def _shr(self, key, default=None, **kwargs):
        return self.tr(f'sharing.{key}', default=default, **kwargs)

    def _build_sharing_page(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            'sharing.intro.title',
            'sharing.intro.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_sharing_help_popup,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)

        self.sharing_notebook = ttk.Notebook(frm)
        self.sharing_notebook.grid(row=1, column=0, sticky='nsew', padx=PAGE_PAD_X, pady=(0, PAGE_PAD_Y))

        tabs = [
            ('Onboarding', self._shr('tab.onboarding', default='Onboarding')),
            ('Contribution Routines', self._shr('tab.routines', default='Contribution Routines')),
            ('Communities', self._shr('tab.communities', default='Communities')),
            ('Feedback / Improvement', self._shr('tab.feedback', default='Feedback / Improvement')),
            ('Recognition', self._shr('tab.recognition', default='Recognition')),
        ]
        self.sharing_tabs = {}
        for tab_key, tab_label in tabs:
            scroll = ScrollableFrame(self.sharing_notebook)
            self.sharing_notebook.add(scroll, text=tab_label)
            self.sharing_tabs[tab_key] = scroll

        self._build_onboarding_tab(self.sharing_tabs['Onboarding'].content)
        self._build_routines_tab(self.sharing_tabs['Contribution Routines'].content)
        self._build_communities_tab(self.sharing_tabs['Communities'].content)
        self._build_sharing_feedback_tab(self.sharing_tabs['Feedback / Improvement'].content)
        self._build_recognition_tab(self.sharing_tabs['Recognition'].content)
        self.refresh_sharing_page()

    def _current_user(self):
        return get_current_user(self)

    def refresh_sharing_page(self):
        actor_id, role = self._current_user()
        metrics = get_sharing_metrics_snapshot(actor_id=actor_id)
        self._render_sharing_metric_cards(metrics)

        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')

        if hasattr(self, 'onboarding_tree'):
            self.onboarding_tree.delete(*self.onboarding_tree.get_children())
            for row in list_onboarding_items_for_actor(actor_id=actor_id, role=role):
                if row.get('is_completed'):
                    done = self.tr('sharing_culture.v2.completed.yes', default='Yes')
                else:
                    done = self.tr('sharing_culture.v2.completed.no', default='No')
                role_keys = self._parse_target_roles(row.get('target_roles'))
                roles_value = self._format_target_roles_text(role_keys)
                row_tag = self._dominant_role_tag(role_keys)
                self.onboarding_tree.insert(
                    '',
                    'end',
                    iid=str(row['id']),
                    values=(
                        row.get('title'),
                        row.get('linked_target') or empty_value,
                        roles_value,
                        done,
                    ),
                    tags=(row_tag,),
                )
            self._toggle_empty_state(self.onboarding_tree, getattr(self, 'onboarding_empty_state', None))
            self._update_onboarding_action_states()

        if hasattr(self, 'routine_tree'):
            self.routine_tree.delete(*self.routine_tree.get_children())
            self._routine_rows = list_active_routines_for_actor(actor_id=actor_id, role=role)
            for row in self._routine_rows:
                self.routine_tree.insert(
                    '',
                    'end',
                    iid=str(row['id']),
                    values=(
                        row.get('title'),
                        self._tr_scope(row.get('scope_type')),
                        row.get('start_date') or empty_value,
                        row.get('due_date') or empty_value,
                        self._tr_status(row.get('status')),
                        row.get('participants_count', 0),
                    ),
                )
            self._toggle_empty_state(self.routine_tree, getattr(self, 'routine_empty_state', None))
            self._update_routine_action_states()

        if hasattr(self, 'community_tree'):
            self.community_tree.delete(*self.community_tree.get_children())
            self._community_rows = list_communities(active_only=False)
            for row in self._community_rows:
                if row.get('is_active'):
                    status_text = self.tr('sharing_culture.v2.status.active', default='Active')
                else:
                    status_text = self.tr('sharing_culture.v2.status.inactive', default='Inactive')
                self.community_tree.insert(
                    '',
                    'end',
                    iid=str(row['id']),
                    values=(
                        row.get('title'),
                        row.get('domain_theme') or empty_value,
                        row.get('facilitator_name') or self._shr('community.unassigned', default='Unassigned'),
                        status_text,
                        row.get('member_count', 0),
                    ),
                )
            self._refresh_community_highlights()
            self._toggle_empty_state(self.community_tree, getattr(self, 'community_empty_state', None))
            self._update_community_action_states()

        if hasattr(self, 'feedback_tree'):
            self.feedback_tree.delete(*self.feedback_tree.get_children())
            status_filter = getattr(self, 'feedback_status_var', None)
            type_filter = getattr(self, 'feedback_type_var', None)
            status_value = status_filter.get() if status_filter is not None else 'All'
            type_value = type_filter.get() if type_filter is not None else 'All'
            self._feedback_item_rows = list_feedback_items(status=status_value, type_filter=type_value)
            for row in self._feedback_item_rows:
                created_iso = row.get('created_at') or ''
                date_value = (created_iso or '')[:10] if created_iso else empty_value
                age_days = self._compute_feedback_age_days(created_iso)
                age_value = str(age_days) if age_days is not None else empty_value
                type_label = self.tr(
                    f"sharing_culture.v2.feedback.type.{(row.get('type') or '').lower()}",
                    default=row.get('type') or empty_value,
                )
                status_token = (row.get('status') or '').lower().replace(' ', '_')
                status_label = self.tr(
                    f"sharing_culture.v2.feedback.status.{status_token}",
                    default=row.get('status') or empty_value,
                )
                self.feedback_tree.insert(
                    '',
                    'end',
                    iid=str(row['id']),
                    values=(
                        row.get('id'),
                        date_value,
                        row.get('submitter_name') or row.get('submitter_actor_id') or empty_value,
                        row.get('subject') or empty_value,
                        type_label,
                        status_label,
                        row.get('owner_name') or empty_value,
                        age_value,
                    ),
                )
            self._toggle_empty_state(self.feedback_tree, getattr(self, 'feedback_empty_state', None))
            self._update_feedback_action_states()

        if hasattr(self, 'recognition_tree'):
            self.recognition_tree.delete(*self.recognition_tree.get_children())
            for row in list_recognition_entries(limit=100):
                self.recognition_tree.insert('', 'end', iid=str(row['id']), values=(row.get('award_date'), row.get('actor_name') or row.get('actor_id'), row.get('title'), row.get('reason')))
            self._toggle_empty_state(self.recognition_tree, getattr(self, 'recognition_empty_state', None))
            self._update_recognition_action_states()

    # Each role is rendered as a localized label prefixed with a colored Unicode
    # square emoji that survives any theme. ttk.Treeview cells cannot embed
    # widgets, so this is the Approach B fallback documented in CHUNK 3 — the
    # whole row also receives a tag (see ``_dominant_role_tag``) so the cell's
    # foreground reflects the highest-priority role.
    _ROLE_BADGE_PREFIX = {
        'admin': '\U0001F7E5',      # red square
        'reviewer': '\U0001F7E7',   # orange square
        'editor': '\U0001F7E6',     # blue square
        'all': '⬜',            # white square (gray-ish)
    }

    _ROLE_BADGE_PRIORITY = ('admin', 'reviewer', 'editor', 'all')

    _ROLE_TAG_FOREGROUND = {
        'role-admin': '#c0392b',     # red
        'role-reviewer': '#d68910',  # amber/orange
        'role-editor': '#1f6feb',    # blue
        'role-all': '#6c757d',       # neutral gray
    }

    @staticmethod
    def _normalize_role_token(raw):
        token = (raw or '').strip().lower()
        if not token:
            return 'all'
        if token in ('admin', 'administrator', 'administrateur'):
            return 'admin'
        if token in ('reviewer', 'réviseur', 'reviseur', 'validateur'):
            return 'reviewer'
        if token in ('editor', 'éditeur', 'editeur'):
            return 'editor'
        if token in ('all', 'tous', 'tout', '*'):
            return 'all'
        return 'all'

    def _parse_target_roles(self, raw):
        """Parse a comma-separated raw role string into a normalized key list."""
        if not raw:
            return ['all']
        parts = [piece.strip() for piece in str(raw).split(',') if piece.strip()]
        if not parts:
            return ['all']
        # De-duplicate while preserving order (cap at 4 — matches the CHUNK 3
        # contract that no row will display more than 4 roles).
        seen = []
        for part in parts:
            key = self._normalize_role_token(part)
            if key not in seen:
                seen.append(key)
            if len(seen) >= 4:
                break
        return seen or ['all']

    def _format_target_roles_text(self, role_keys):
        """Render the role list as a colored-emoji-prefixed string for the cell."""
        chunks = []
        for key in role_keys:
            label = self.tr(f'sharing_culture.v2.role.{key}', default=key.title())
            prefix = self._ROLE_BADGE_PREFIX.get(key, '⬜')
            chunks.append(f"{prefix} {label}")
        return '  '.join(chunks)

    def _dominant_role_tag(self, role_keys):
        """Pick the highest-priority role tag so the row gets its color."""
        for key in self._ROLE_BADGE_PRIORITY:
            if key in role_keys:
                return f'role-{key}'
        return 'role-all'

    # Backwards-compatible alias for any caller still using the old name.
    def _format_target_roles(self, raw):
        return self._format_target_roles_text(self._parse_target_roles(raw))

    def _tr_status(self, raw):
        """Translate a routine/community status string through tr()."""
        token = (raw or '').strip().lower()
        # Normalize a few synonyms the data layer occasionally emits.
        if token in ('planned',):
            token = 'active'
        if token in ('active', 'paused', 'completed', 'dormant', 'closed', 'inactive'):
            return self.tr(f'sharing_culture.v2.status.{token}', default=raw or '')
        return raw or ''

    def _tr_scope(self, raw):
        """Translate a routine scope string through tr()."""
        token = (raw or '').strip().lower()
        if token in ('all', 'tous', '*', ''):
            return self.tr('sharing_culture.v2.scope.all', default='All')
        if token in ('department', 'département', 'departement'):
            return self.tr('sharing_culture.v2.scope.department', default='Department')
        if token in ('team', 'équipe', 'equipe'):
            return self.tr('sharing_culture.v2.scope.team', default='Team')
        return raw or ''

    def _render_sharing_metric_cards(self, metrics):
        cards_row = getattr(self, 'sharing_metrics_cards_row', None)
        if cards_row is None:
            return
        for widget in getattr(self, 'sharing_metric_card_widgets', []) or []:
            try:
                widget.destroy()
            except tk.TclError:
                pass
        self.sharing_metric_card_widgets = []
        m = dict(metrics or {})
        # Card descriptors: (label_key, label_default, value_str, secondary_key, secondary_default, color, icon)
        descriptors = [
            (
                'sharing_culture.v2.metric.onboarding.title', 'Onboarding',
                f"{m.get('onboarding_completed', 0)} / {m.get('onboarding_total', 0)}",
                'sharing_culture.v2.metric.onboarding.secondary', 'completed',
                'info', '📋',
            ),
            (
                'sharing_culture.v2.metric.routines.title', 'Routines',
                f"{m.get('active_routines', 0)}",
                'sharing_culture.v2.metric.routines.secondary', 'active',
                'success', '🔁',
            ),
            (
                'sharing_culture.v2.metric.communities.title', 'Communities',
                f"{m.get('active_communities', 0)}",
                'sharing_culture.v2.metric.communities.secondary', 'active',
                'success', '👥',
            ),
            (
                'sharing_culture.v2.metric.feedback.title', 'Feedback',
                f"{m.get('feedback_open', 0)} / {m.get('feedback_resolved', 0)}",
                'sharing_culture.v2.metric.feedback.secondary', 'open / resolved',
                'warning', '💬',
            ),
            (
                'sharing_culture.v2.metric.improvement.title', 'Improvement',
                f"{m.get('improvement_actions_open', 0)} / {m.get('improvement_actions_overdue', 0)}",
                'sharing_culture.v2.metric.improvement.secondary', 'open / overdue',
                'danger', '🛠️',
            ),
            (
                'sharing_culture.v2.metric.recognition.title', 'Recognition',
                f"{m.get('recognition_entries', 0)}",
                'sharing_culture.v2.metric.recognition.secondary', 'entries',
                'info', '🏅',
            ),
        ]
        last_idx = len(descriptors) - 1
        for idx, (label_key, label_default, value, sec_key, sec_default, color, icon) in enumerate(descriptors):
            card = create_metric_card(
                cards_row,
                label=self.tr(label_key, default=label_default),
                value=value,
                subtitle=self.tr(sec_key, default=sec_default),
                color=color,
                icon=icon,
            )
            # Override the fixed dimensions baked into create_metric_card so the
            # six cards share the row evenly without clipping their values.
            card.configure(width=140, height=140)
            pad_right = (0, 8) if idx < last_idx else (0, 0)
            card.grid(row=0, column=idx, sticky='nsew', padx=pad_right)
            self.sharing_metric_card_widgets.append(card)

    def _update_onboarding_action_states(self):
        sel = self.onboarding_tree.selection() if hasattr(self, 'onboarding_tree') else ()
        state = 'normal' if sel else 'disabled'
        for attr in ('onboarding_edit_btn', 'onboarding_delete_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state=state)
                except tk.TclError:
                    pass

    def _update_routine_action_states(self):
        sel = self.routine_tree.selection() if hasattr(self, 'routine_tree') else ()
        state = 'normal' if sel else 'disabled'
        for attr in (
            'routine_open_btn',
            'routine_edit_btn',
            'routine_delete_btn',
            'routine_add_participant_btn',
            'routine_mark_status_btn',
        ):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state=state)
                except tk.TclError:
                    pass
        combo = getattr(self, 'routine_status_combo', None)
        if combo is not None:
            try:
                combo.configure(state='readonly' if sel else 'disabled')
            except tk.TclError:
                pass
        # When a row is selected, prime the status dropdown from the row.
        if sel and hasattr(self, 'routine_status_var'):
            row = self._selected_routine_row()
            if row and row.get('status'):
                normalized = row.get('status')
                if normalized == 'Planned':
                    normalized = 'Active'
                if normalized in ('Active', 'Paused', 'Completed'):
                    self.routine_status_var.set(normalized)

    def _update_community_action_states(self):
        sel = self.community_tree.selection() if hasattr(self, 'community_tree') else ()
        state = 'normal' if sel else 'disabled'
        for attr in ('community_open_btn', 'community_edit_btn', 'community_highlight_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state=state)
                except tk.TclError:
                    pass
        # Leave is only enabled when a row is selected AND the current actor is a member.
        leave_btn = getattr(self, 'community_leave_btn', None)
        if leave_btn is None:
            return
        if not sel:
            try:
                leave_btn.configure(state='disabled')
            except tk.TclError:
                pass
            return
        actor_id, _role = self._current_user()
        try:
            community_id = int(sel[0])
        except (TypeError, ValueError):
            community_id = None
        is_member = False
        if community_id is not None and actor_id is not None:
            try:
                members = list_community_members(community_id)
                is_member = any(int(m.get('actor_id') or 0) == int(actor_id) for m in members)
            except Exception:
                is_member = False
        try:
            leave_btn.configure(state='normal' if is_member else 'disabled')
        except tk.TclError:
            pass

    def _update_recognition_action_states(self):
        sel = self.recognition_tree.selection() if hasattr(self, 'recognition_tree') else ()
        state = 'normal' if sel else 'disabled'
        for attr in ('recognition_open_btn', 'recognition_edit_btn', 'recognition_delete_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state=state)
                except tk.TclError:
                    pass

    def _compute_feedback_age_days(self, created_iso):
        if not created_iso:
            return None
        try:
            created = datetime.fromisoformat(created_iso)
        except ValueError:
            try:
                created = datetime.strptime(created_iso[:10], '%Y-%m-%d')
            except ValueError:
                return None
        delta = utc_now() - created
        return max(delta.days, 0)

    def _selected_feedback_item_row(self):
        if not hasattr(self, 'feedback_tree'):
            return None
        sel = self.feedback_tree.selection()
        if not sel:
            return None
        try:
            target_id = int(sel[0])
        except (TypeError, ValueError):
            return None
        for row in getattr(self, '_feedback_item_rows', []) or []:
            if int(row.get('id') or -1) == target_id:
                return row
        return None

    def _update_feedback_action_states(self):
        row = self._selected_feedback_item_row()
        has_selection = row is not None
        is_admin = False
        try:
            _actor_id, role = self._current_user()
            is_admin = (role or '').strip().lower() in ('admin', 'administrator', 'administrateur')
        except Exception:
            is_admin = False

        for attr in ('feedback_open_btn',):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state='normal' if has_selection else 'disabled')
                except tk.TclError:
                    pass

        edit_btn = getattr(self, 'feedback_edit_btn', None)
        if edit_btn is not None:
            try:
                edit_btn.configure(state='normal' if (has_selection and is_admin) else 'disabled')
            except tk.TclError:
                pass

        actionable = bool(has_selection and (row.get('status') in ('Open', 'In Progress')))
        for attr in ('feedback_mark_resolved_btn', 'feedback_reject_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state='normal' if actionable else 'disabled')
                except tk.TclError:
                    pass

    def _toggle_empty_state(self, tree, empty_state):
        if empty_state is None:
            return
        if tree.get_children():
            empty_state.grid_remove()
            tree.grid()
        else:
            tree.grid_remove()
            empty_state.grid()

    def _add_framework_note(self, parent, slug, default_text, row):
        """Place a small dim-text framework alignment note at the bottom of a tab.

        Wrapped in tr() with key ``sharing_culture.v2.framework_note.<slug>``.
        """
        note = ttk.Label(
            parent,
            text=self.tr(f'sharing_culture.v2.framework_note.{slug}', default=default_text),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        )
        note.grid(row=row, column=0, sticky='ew', pady=(SECTION_GAP, 4))
        return note

    def _attach_due_cell_tooltip(self, tree, due_column):
        """Show a tooltip when hovering the empty-value placeholder in the Due cell.

        ``due_column`` is the Treeview column identifier (e.g. ``'#4'``).
        Only shows the tooltip when the cell text equals the localized empty
        placeholder ('—'), so users learn that no due date has been set.
        """
        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
        state = {'tip': None, 'row': None, 'col': None}

        def _hide(_event=None):
            tip = state.get('tip')
            if tip is not None:
                try:
                    tip.destroy()
                except tk.TclError:
                    pass
            state['tip'] = None
            state['row'] = None
            state['col'] = None

        def _on_motion(event):
            try:
                row_id = tree.identify_row(event.y)
                col_id = tree.identify_column(event.x)
            except tk.TclError:
                _hide()
                return
            if not row_id or col_id != due_column:
                _hide()
                return
            if state['row'] == row_id and state['col'] == col_id:
                return
            try:
                values = tree.item(row_id, 'values') or ()
            except tk.TclError:
                _hide()
                return
            # Column '#1' = first user column, so '#4' index is 3 (0-based).
            try:
                idx = int(col_id.lstrip('#')) - 1
            except ValueError:
                _hide()
                return
            if idx < 0 or idx >= len(values):
                _hide()
                return
            cell_text = str(values[idx])
            if cell_text != empty_value:
                _hide()
                return
            _hide()
            try:
                x = tree.winfo_rootx() + event.x + 12
                y = tree.winfo_rooty() + event.y + 16
            except tk.TclError:
                return
            tip = tk.Toplevel(tree)
            tip.wm_overrideredirect(True)
            tip.wm_geometry(f'+{x}+{y}')
            try:
                tip.attributes('-topmost', True)
            except tk.TclError:
                pass
            ttk.Label(
                tip,
                text=self.tr('sharing_culture.v2.tooltip.no_due_date', default='No due date set.'),
                background='#222',
                foreground='white',
                padding=(6, 3),
                font=('Segoe UI', 9),
            ).pack()
            state['tip'] = tip
            state['row'] = row_id
            state['col'] = col_id

        tree.bind('<Motion>', _on_motion, add='+')
        tree.bind('<Leave>', _hide, add='+')
        tree.bind('<ButtonPress>', _hide, add='+')

    # ------------------------------------------------------------------
    # Help popups (page-level + per-tab)
    # ------------------------------------------------------------------

    _SHARING_PAGE_HELP_DEFAULT_TITLE = 'About Sharing & Culture'
    _SHARING_PAGE_HELP_DEFAULT_BODY = (
        'This page is where you build and sustain the knowledge-sharing culture that brings the KM framework to life. '
        'Without a culture of sharing, contribution, and continuous improvement, even the best repository stays unused.\n\n'
        'Five tabs work together:\n\n'
        '- Onboarding — Role-aware onboarding checklists for new staff. Track who has completed which orientation steps so newcomers get up to speed quickly.\n\n'
        '- Contribution Routines — Recurring rhythms that institutionalize sharing: weekly team Q&A, monthly capture sessions, quarterly After-Action Reviews. '
        "Routines turn 'sharing' from an aspiration into an operational habit.\n\n"
        '- Communities — Communities of Practice (CoPs) where peers learn from each other across organizational boundaries. '
        'Each community has a domain focus, a facilitator, members, and shared highlights.\n\n'
        '- Feedback / Improvement — The continuous improvement loop. Capture user feedback, track open vs. resolved items, '
        'and disposition improvement candidates (Open / In Progress / Resolved / Rejected).\n\n'
        '- Recognition — Acknowledge contributors. Recognition entries record who is being recognized, when, for what, and why. '
        'This is the visible reward layer that motivates continued contribution.\n\n'
        'Together these five tabs implement the people and culture dimensions of the KM framework, '
        "aligned with ISO 30401 culture clauses, EFQM People criterion, and SECI's socialization quadrant."
    )

    _SHARING_TAB_HELP_DEFAULTS = {
        'onboarding': (
            'About Onboarding',
            (
                'The Onboarding tab tracks the orientation checklist for everyone joining the organization or taking on a new KM role.\n\n'
                'Each item has:\n'
                "- Title — The orientation step (e.g., 'Read the User Guide', 'Complete the framework introduction')\n"
                "- Target — Where to go to complete the step (e.g., 'User Guide', 'Framework Intro', 'My Bookmarks')\n"
                '- Roles — Which roles this item applies to (Editor, Reviewer, Admin, or All)\n'
                '- Completed — Whether the current user has completed this item (Yes / No)\n\n'
                'How it works:\n'
                "The checklist is role-aware. When a user is acting as a specific role, only items targeted at that role (or 'All') "
                "appear as required for them. Use 'Mark selected completed' to log progress, and 'Add onboarding item' to extend the checklist for new programs.\n\n"
                'Why it matters:\n'
                'Onboarding is the moment new staff form their first impression of the KM system. '
                'A well-designed checklist accelerates productivity and signals that knowledge management is taken seriously.'
            ),
        ),
        'routines': (
            'About Contribution Routines',
            (
                'Contribution Routines are the recurring rhythms that turn knowledge sharing from an aspiration into an operational habit.\n\n'
                'Each routine has:\n'
                "- Title — The routine name (e.g., 'Quarterly After-Action Review', 'Weekly team Q&A', 'Monthly knowledge capture session')\n"
                '- Scope — Who participates (All, Department, specific Team)\n'
                '- Start / Due — When it began and when it is due to repeat or end\n'
                '- Status — Active / Paused / Completed\n'
                '- Participants — Number of people currently engaged\n\n'
                'Why this matters:\n'
                'Research on knowledge management consistently shows that routines beat one-off events. '
                "A scheduled weekly Q&A produces more shared knowledge than three ad-hoc workshops. "
                "Routines also create the SECI cycle's socialization moments where tacit knowledge becomes explicit.\n\n"
                'Tip: Start small with one or two routines, measure participation, then scale up.'
            ),
        ),
        'communities': (
            'About Communities',
            (
                'Communities of Practice (CoPs) are voluntary groups of peers who share a domain interest and learn from each other across organizational boundaries.\n\n'
                'Each community has:\n'
                "- Title — The community name (e.g., 'IT Knowledge Network', 'Process Excellence Community')\n"
                "- Domain — The shared focus area (e.g., 'IT operations', 'Process improvement')\n"
                '- Facilitator — The member responsible for keeping the community active\n'
                '- Status — Active / Dormant / Closed\n'
                '- Members — Current member count\n\n'
                'Community Highlights:\n'
                'Below the community list is a Highlights section where members can post key achievements, lessons learned, or major contributions. '
                'This builds visible value over time.\n\n'
                'Why this matters:\n'
                'CoPs are the most powerful informal knowledge transfer mechanism. '
                'They cut across silos, retain tacit expertise, and build the cultural fabric of a learning organization. '
                'ISO 30401 explicitly references communities as a recommended KM mechanism.'
            ),
        ),
        'feedback': (
            'About Feedback / Improvement',
            (
                'This tab is the continuous improvement loop for the KM system itself. '
                'Anyone can submit feedback or improvement suggestions, and governance teams disposition each one.\n\n'
                'Each entry has:\n'
                '- Submitter — Who raised the feedback\n'
                '- Subject — Short title of the feedback\n'
                '- Description — Detailed explanation\n'
                '- Type — Bug / Suggestion / Question / Compliment\n'
                '- Status — Open / In Progress / Resolved / Rejected\n'
                '- Owner — The person or team handling it\n'
                '- Resolution — How it was addressed (when status is Resolved)\n\n'
                'Disposition workflow:\n'
                'Open → In Progress → Resolved (or Rejected with rationale).\n\n'
                'Why this matters:\n'
                'ISO 30401 and ISO 9001 both require a continuous improvement loop with documented disposition. '
                'This tab is the operational record of how the KM system itself learns and adapts. '
                "The metrics here ('Feedback open/resolved' and 'Improvement open/overdue') roll up to the Onboarding summary and the evidence pack."
            ),
        ),
        'recognition': (
            'About Recognition',
            (
                'Recognition entries record contributions worth acknowledging publicly — top contributors, knowledge sharing champions, '
                'outstanding documentation work, exemplary incident response, etc.\n\n'
                'Each entry has:\n'
                '- Date — When the recognition was issued\n'
                '- Actor — Who is being recognized\n'
                "- Title — Short citation (e.g., 'Knowledge sharing champion Q1 2026')\n"
                '- Reason — The specific contribution being recognized\n\n'
                'Why this matters:\n'
                'Recognition is the visible reward layer that converts intrinsic motivation into sustained contribution. '
                'People share knowledge more readily when they see others being recognized for doing so. '
                "Without recognition, contribution becomes invisible work that no one feels motivated to do.\n\n"
                "Tip: Issue recognition consistently — quarterly at minimum. A recognition log that is stale signals that contribution doesn't matter."
            ),
        ),
    }

    def _show_sharing_help_popup(self):
        title = self.tr(
            'sharing_culture.v2.help.page.title',
            default=self._SHARING_PAGE_HELP_DEFAULT_TITLE,
        )
        body = self.tr(
            'sharing_culture.v2.help.page.body',
            default=self._SHARING_PAGE_HELP_DEFAULT_BODY,
        )
        self._show_sharing_popup(title, body)

    def _show_sharing_tab_help_popup(self, slug):
        descriptor = self._SHARING_TAB_HELP_DEFAULTS.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(f'sharing_culture.v2.help.{slug}.title', default=default_title)
        body = self.tr(f'sharing_culture.v2.help.{slug}.body', default=default_body)
        self._show_sharing_popup(title, body)

    def _show_sharing_popup(self, title, body):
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
            height=22,
            width=72,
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
            text=self.tr('sharing_culture.v2.help.close', default='Close'),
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

    def _build_onboarding_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)

        # Row 0: metric cards row (replaces the old pipe-delimited summary line)
        cards_row = ttk.Frame(parent)
        cards_row.grid(row=0, column=0, sticky='ew', pady=(0, SECTION_GAP))
        for col in range(6):
            cards_row.grid_columnconfigure(col, weight=1, minsize=140)
        cards_row.grid_rowconfigure(0, minsize=110)
        self.sharing_metrics_cards_row = cards_row
        self.sharing_metric_card_widgets = []

        # Row 1: heading + per-tab help popup
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=1, column=0, sticky='ew')
        ttk.Label(heading_row, text=self._shr('onboarding.title', default='Role-aware onboarding checklist')).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_sharing_tab_help_popup('onboarding'),
        ).pack(side='left')

        self.onboarding_tree = ttk.Treeview(parent, columns=('title', 'target', 'roles', 'completed'), show='headings', height=10)
        # Slightly wider Roles column to accommodate the colored badge prefixes
        # (Approach B from CHUNK 3 — Treeview cannot embed widgets, so the
        # badges are rendered as Unicode squares plus the localized role label).
        for c, w in (('title', 280), ('target', 180), ('roles', 220), ('completed', 90)):
            self.onboarding_tree.heading(c, text=self.tr(f'sharing.col.{c}', default=c.title()))
            self.onboarding_tree.column(c, width=w)
        # Per-role row foregrounds (single color per row — see CHUNK 3 fallback note).
        for tag, color in self._ROLE_TAG_FOREGROUND.items():
            self.onboarding_tree.tag_configure(tag, foreground=color)
        self.onboarding_tree.grid(row=2, column=0, sticky='nsew')
        self.onboarding_tree.bind('<<TreeviewSelect>>', lambda _e: self._update_onboarding_action_states(), add='+')
        self.onboarding_empty_state = create_empty_state(
            parent,
            icon='📋',
            title_key='sharing_culture.v2.empty.onboarding.title',
            body_key='sharing_culture.v2.empty.onboarding.body',
            tr_func=self.tr,
        )
        self.onboarding_empty_state.grid(row=2, column=0, sticky='nsew')
        self.onboarding_empty_state.grid_remove()

        actions = ttk.Frame(parent)
        actions.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(actions, text=self._shr('onboarding.action.mark_completed', default='Mark selected completed'), command=self._onboarding_mark_completed).pack(side='left', padx=4)
        ttk.Button(actions, text=self._shr('onboarding.action.add_item', default='Add onboarding item'), command=self._onboarding_add).pack(side='left', padx=4)
        self.onboarding_edit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.edit_selected', default='Edit Selected'),
            command=self._onboarding_edit,
            state='disabled',
        )
        self.onboarding_edit_btn.pack(side='left', padx=4)
        self.onboarding_delete_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.delete_selected', default='Delete Selected'),
            command=self._onboarding_delete,
            state='disabled',
        )
        self.onboarding_delete_btn.pack(side='left', padx=4)
        ttk.Label(
            actions,
            text=self.tr('sharing_culture.v2.hint.select_row', default='Select a row to act.'),
            style='Muted.TLabel',
        ).pack(side='left', padx=(12, 0))

        self._add_framework_note(
            parent,
            'onboarding',
            'Framework alignment: ISO 30401 §7.2 (Competence) — onboarding ensures awareness and competence development for KM roles.',
            row=4,
        )

    def _build_routines_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        ttk.Label(heading_row, text=self._shr('routines.heading', default='Contribution routines')).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_sharing_tab_help_popup('routines'),
        ).pack(side='left')
        self.routine_tree = ttk.Treeview(parent, columns=('title', 'scope', 'start', 'due', 'status', 'participants'), show='headings', height=12)
        for c, w in (('title', 250), ('scope', 120), ('start', 100), ('due', 100), ('status', 120), ('participants', 90)):
            self.routine_tree.heading(c, text=self.tr(f'sharing.col.{c}', default=c.title()))
            self.routine_tree.column(c, width=w)
        self.routine_tree.grid(row=1, column=0, sticky='nsew')
        self.routine_tree.bind('<<TreeviewSelect>>', lambda _e: self._update_routine_action_states(), add='+')
        self._attach_due_cell_tooltip(self.routine_tree, due_column='#4')
        self.routine_empty_state = create_empty_state(
            parent,
            icon='🔁',
            title_key='sharing_culture.v2.empty.routines.title',
            body_key='sharing_culture.v2.empty.routines.body',
            tr_func=self.tr,
        )
        self.routine_empty_state.grid(row=1, column=0, sticky='nsew')
        self.routine_empty_state.grid_remove()

        actions = ttk.Frame(parent)
        actions.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(actions, text=self._shr('routine.action.create', default='Create routine'), command=self._routine_add).pack(side='left', padx=4)
        self.routine_open_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.open_routine', default='Open Routine'),
            command=self._routine_open,
            state='disabled',
        )
        self.routine_open_btn.pack(side='left', padx=4)
        self.routine_edit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.edit_routine', default='Edit Routine'),
            command=self._routine_edit,
            state='disabled',
        )
        self.routine_edit_btn.pack(side='left', padx=4)
        self.routine_delete_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.delete_routine', default='Delete Routine'),
            command=self._routine_delete,
            state='disabled',
        )
        self.routine_delete_btn.pack(side='left', padx=4)
        self.routine_add_participant_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.add_participant', default='Add Participant'),
            command=self._routine_add_participant,
            state='disabled',
        )
        self.routine_add_participant_btn.pack(side='left', padx=4)

        self.routine_status_var = tk.StringVar(value='Active')
        self.routine_status_combo = ttk.Combobox(
            actions,
            textvariable=self.routine_status_var,
            values=('Active', 'Paused', 'Completed'),
            state='disabled',
            width=12,
        )
        self.routine_status_combo.pack(side='left', padx=(12, 4))
        self.routine_mark_status_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.mark_status', default='Mark Status'),
            command=self._routine_mark_status,
            state='disabled',
        )
        self.routine_mark_status_btn.pack(side='left', padx=4)
        ttk.Label(
            actions,
            text=self.tr('sharing_culture.v2.hint.select_routine', default='Select a routine to act.'),
            style='Muted.TLabel',
        ).pack(side='left', padx=(12, 0))

        self._add_framework_note(
            parent,
            'routines',
            'Framework alignment: SECI socialization quadrant — routines institutionalize tacit-to-tacit knowledge sharing.',
            row=3,
        )

    def _build_communities_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        ttk.Label(heading_row, text=self._shr('communities.heading', default='Communities of practice')).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_sharing_tab_help_popup('communities'),
        ).pack(side='left')
        self.community_tree = ttk.Treeview(parent, columns=('title', 'domain', 'facilitator', 'status', 'members'), show='headings', height=10)
        for c, w in (('title', 220), ('domain', 180), ('facilitator', 150), ('status', 90), ('members', 90)):
            self.community_tree.heading(c, text=self.tr(f'sharing.col.{c}', default=c.title()))
            self.community_tree.column(c, width=w)
        self.community_tree.grid(row=1, column=0, sticky='nsew')
        self.community_tree.bind('<<TreeviewSelect>>', lambda _e: self._refresh_community_highlights(), add='+')
        self.community_tree.bind('<<TreeviewSelect>>', lambda _e: self._update_community_action_states(), add='+')
        self.community_empty_state = create_empty_state(
            parent,
            icon='👥',
            title_key='sharing_culture.v2.empty.communities.title',
            body_key='sharing_culture.v2.empty.communities.body',
            tr_func=self.tr,
        )
        self.community_empty_state.grid(row=1, column=0, sticky='nsew')
        self.community_empty_state.grid_remove()

        actions = ttk.Frame(parent)
        actions.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(actions, text=self._shr('community.action.create', default='Create community'), command=self._community_add).pack(side='left', padx=4)
        ttk.Button(actions, text=self._shr('community.action.join_selected', default='Join selected'), command=self._community_join).pack(side='left', padx=4)
        self.community_open_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.open_community', default='Open Community'),
            command=self._community_open,
            state='disabled',
        )
        self.community_open_btn.pack(side='left', padx=4)
        self.community_edit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.edit_community', default='Edit Community'),
            command=self._community_edit,
            state='disabled',
        )
        self.community_edit_btn.pack(side='left', padx=4)
        self.community_leave_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.leave_selected', default='Leave Selected'),
            command=self._community_leave,
            state='disabled',
        )
        self.community_leave_btn.pack(side='left', padx=4)
        self.community_highlight_btn = ttk.Button(
            actions,
            text=self._shr('community.action.add_highlight', default='Add highlight'),
            command=self._community_highlight_add,
            state='disabled',
        )
        self.community_highlight_btn.pack(side='left', padx=4)
        ttk.Label(
            actions,
            text=self.tr('sharing_culture.v2.hint.select_community', default='Select a community to act.'),
            style='Muted.TLabel',
        ).pack(side='left', padx=(12, 0))

        ttk.Label(parent, text=self._shr('community.highlights', default='Community highlights')).grid(row=3, column=0, sticky='w', pady=(10, 4))
        self.community_highlights = tk.Text(parent, height=8, wrap='word')
        self.community_highlights.grid(row=4, column=0, sticky='nsew')
        self.community_highlights.configure(state='disabled')

        self._add_framework_note(
            parent,
            'communities',
            'Framework alignment: ISO 30401 §6.1 (Communities of Practice) — recommended KM mechanism for cross-boundary learning.',
            row=5,
        )

    _FEEDBACK_TYPE_VALUES = ('Bug', 'Suggestion', 'Question', 'Compliment')
    _FEEDBACK_STATUS_VALUES = ('Open', 'In Progress', 'Resolved', 'Rejected')

    def _build_sharing_feedback_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        # Row 0: Heading + help button
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        ttk.Label(
            heading_row,
            text=self._shr('feedback.heading', default='Feedback / Improvement'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_sharing_tab_help_popup('feedback'),
        ).pack(side='left')

        # Row 1: Filter bar
        filters = ttk.Frame(parent)
        filters.grid(row=1, column=0, sticky='ew', pady=(0, 8))
        ttk.Label(
            filters,
            text=self.tr('sharing_culture.v2.feedback.col_status', default='Status'),
        ).pack(side='left')
        self.feedback_status_var = tk.StringVar(value='All')
        status_values = ['All'] + list(self._FEEDBACK_STATUS_VALUES)
        ttk.Combobox(
            filters,
            textvariable=self.feedback_status_var,
            values=status_values,
            width=14,
            state='readonly',
        ).pack(side='left', padx=(6, 12))
        ttk.Label(
            filters,
            text=self.tr('sharing_culture.v2.feedback.col_type', default='Type'),
        ).pack(side='left')
        self.feedback_type_var = tk.StringVar(value='All')
        type_values = ['All'] + list(self._FEEDBACK_TYPE_VALUES)
        ttk.Combobox(
            filters,
            textvariable=self.feedback_type_var,
            values=type_values,
            width=14,
            state='readonly',
        ).pack(side='left', padx=(6, 12))
        ttk.Button(
            filters,
            text=self.tr('common.action.refresh', default='Refresh'),
            command=self.refresh_sharing_page,
        ).pack(side='right')

        # Row 2: Treeview with horizontal scroll
        tree_container = ttk.Frame(parent)
        tree_container.grid(row=2, column=0, sticky='nsew')
        tree_container.grid_columnconfigure(0, weight=1)
        tree_container.grid_rowconfigure(0, weight=1)
        feedback_columns = ('id', 'date', 'submitter', 'subject', 'type', 'status', 'owner', 'age')
        self.feedback_tree = ttk.Treeview(
            tree_container,
            columns=feedback_columns,
            show='headings',
            height=12,
        )
        column_specs = (
            ('id', 'col_id', 60),
            ('date', 'col_date', 110),
            ('submitter', 'col_submitter', 160),
            ('subject', 'col_subject', 280),
            ('type', 'col_type', 120),
            ('status', 'col_status', 120),
            ('owner', 'col_owner', 160),
            ('age', 'col_age', 100),
        )
        for col_key, key_suffix, min_width in column_specs:
            self.feedback_tree.heading(
                col_key,
                text=self.tr(f'sharing_culture.v2.feedback.{key_suffix}', default=col_key.title()),
            )
            self.feedback_tree.column(col_key, width=min_width, minwidth=min_width, stretch=False)
        feedback_xscroll = ttk.Scrollbar(tree_container, orient='horizontal', command=self.feedback_tree.xview)
        feedback_yscroll = ttk.Scrollbar(tree_container, orient='vertical', command=self.feedback_tree.yview)
        self.feedback_tree.configure(xscrollcommand=feedback_xscroll.set, yscrollcommand=feedback_yscroll.set)
        self.feedback_tree.grid(row=0, column=0, sticky='nsew')
        feedback_yscroll.grid(row=0, column=1, sticky='ns')
        feedback_xscroll.grid(row=1, column=0, sticky='ew')
        self.feedback_tree.bind('<<TreeviewSelect>>', lambda _e: self._update_feedback_action_states(), add='+')

        # Row 3: Empty state (overlays the tree container when no data)
        self.feedback_empty_state = create_empty_state(
            parent,
            icon='💡',
            title_key='sharing_culture.v2.feedback.empty.title',
            body_key='sharing_culture.v2.feedback.empty.body',
            tr_func=self.tr,
        )
        self.feedback_empty_state.grid(row=2, column=0, sticky='nsew')
        self.feedback_empty_state.grid_remove()

        # Row 4: Action bar
        actions = ttk.Frame(parent)
        actions.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        self.feedback_open_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.feedback.btn.open', default='Open Feedback'),
            command=self._feedback_item_open,
            state='disabled',
        )
        self.feedback_open_btn.pack(side='left', padx=4)
        self.feedback_edit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.feedback.btn.edit', default='Edit Feedback'),
            command=self._feedback_item_edit,
            state='disabled',
        )
        self.feedback_edit_btn.pack(side='left', padx=4)
        self.feedback_mark_resolved_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.feedback.btn.mark_resolved', default='Mark Resolved'),
            command=self._feedback_item_mark_resolved,
            state='disabled',
        )
        self.feedback_mark_resolved_btn.pack(side='left', padx=4)
        self.feedback_reject_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.feedback.btn.reject', default='Reject'),
            command=self._feedback_item_reject,
            state='disabled',
        )
        self.feedback_reject_btn.pack(side='left', padx=4)
        self.feedback_submit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.feedback.btn.submit_new', default='Submit New Feedback'),
            command=self._feedback_item_submit_new,
        )
        self.feedback_submit_btn.pack(side='left', padx=4)
        ttk.Label(
            actions,
            text=self.tr('sharing_culture.v2.feedback.hint.select', default='Select a row to act.'),
            style='Muted.TLabel',
        ).pack(side='left', padx=(12, 0))

        self._add_framework_note(
            parent,
            'feedback',
            'Framework alignment: ISO 30401 §10 (Improvement) and ISO 9001 §10.3 — continuous improvement loop for the KM system itself.',
            row=4,
        )

    def _build_recognition_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        ttk.Label(heading_row, text=self._shr('recognition.heading', default='Recognition log')).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_sharing_tab_help_popup('recognition'),
        ).pack(side='left')
        self.recognition_tree = ttk.Treeview(parent, columns=('date', 'actor', 'title', 'reason'), show='headings', height=12)
        for c, w in (('date', 110), ('actor', 150), ('title', 180), ('reason', 380)):
            self.recognition_tree.heading(c, text=self.tr(f'sharing.col.{c}', default=c.title()))
            self.recognition_tree.column(c, width=w)
        self.recognition_tree.grid(row=1, column=0, sticky='nsew')
        self.recognition_tree.bind('<<TreeviewSelect>>', lambda _e: self._update_recognition_action_states(), add='+')
        self.recognition_empty_state = create_empty_state(
            parent,
            icon='🏅',
            title_key='sharing_culture.v2.empty.recognition.title',
            body_key='sharing_culture.v2.empty.recognition.body',
            tr_func=self.tr,
        )
        self.recognition_empty_state.grid(row=1, column=0, sticky='nsew')
        self.recognition_empty_state.grid_remove()

        actions = ttk.Frame(parent)
        actions.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(actions, text=self._shr('recognition.action.issue', default='Issue recognition'), command=self._recognition_add).pack(side='left', padx=4)
        self.recognition_open_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.open_entry', default='Open Entry'),
            command=self._recognition_open,
            state='disabled',
        )
        self.recognition_open_btn.pack(side='left', padx=4)
        self.recognition_edit_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.edit_entry', default='Edit Entry'),
            command=self._recognition_edit,
            state='disabled',
        )
        self.recognition_edit_btn.pack(side='left', padx=4)
        self.recognition_delete_btn = ttk.Button(
            actions,
            text=self.tr('sharing_culture.v2.btn.delete_entry', default='Delete Entry'),
            command=self._recognition_delete,
            state='disabled',
        )
        self.recognition_delete_btn.pack(side='left', padx=4)
        ttk.Label(
            actions,
            text=self.tr('sharing_culture.v2.hint.select_entry', default='Select a recognition entry to act.'),
            style='Muted.TLabel',
        ).pack(side='left', padx=(12, 0))

        self._add_framework_note(
            parent,
            'recognition',
            'Framework alignment: EFQM People criterion — recognition reinforces engagement and sustains contribution.',
            row=3,
        )

    # ------------------------------------------------------------------
    # Form dialog helpers
    # ------------------------------------------------------------------

    _CATEGORY_CHOICES = ('findability', 'content quality', 'workflow', 'training', 'other')
    _SCOPE_CHOICES = ('All', 'Role', 'Domain')
    _DECISION_CHOICES = ('approve', 'reject')
    _DISPOSITION_CHOICES = (
        'Pending Review',
        'Accepted into Audit Backlog',
        'Merged with Existing Issue',
        'Rejected / Not Applicable',
        'Closed',
    )
    _CLOSURE_CATEGORY_CHOICES = ('resolved', 'merged', 'cancelled', 'deferred')

    def _build_sharing_form_dialog(self, title_key, title_default):
        dlg = tk.Toplevel(self)
        dlg.title(self._shr(title_key, default=title_default))
        dlg.transient(self)
        dlg.resizable(False, False)
        dlg.grab_set()

        body = ttk.Frame(dlg, padding=(CARD_PAD, CARD_PAD))
        body.pack(fill='both', expand=True)
        body.columnconfigure(1, weight=1)
        return dlg, body

    def _add_sharing_form_buttons(self, dlg, on_save):
        bar = ttk.Frame(dlg, padding=(CARD_PAD, 0, CARD_PAD, CARD_PAD))
        bar.pack(fill='x')
        ttk.Button(
            bar,
            text=self.tr('common.action.cancel', default='Cancel'),
            command=dlg.destroy,
        ).pack(side='right', padx=BUTTON_PAD_X)
        ttk.Button(
            bar,
            text=self.tr('common.action.save', default='Save'),
            command=on_save,
        ).pack(side='right', padx=BUTTON_PAD_X)

    def _show_sharing_validation(self, message_key, message_default):
        messagebox.showwarning(
            self.tr('common.dialog.validation_title', default='Validation'),
            self._shr(message_key, default=message_default),
            parent=self,
        )

    def _parse_optional_int(self, raw):
        text = (raw or '').strip()
        if not text:
            return None, True
        try:
            return int(text), True
        except ValueError:
            return None, False

    def _add_form_row(self, body, row_idx, label_key, label_default, widget):
        ttk.Label(
            body,
            text=self._shr(label_key, default=label_default),
            anchor='w',
        ).grid(row=row_idx, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        widget.grid(row=row_idx, column=1, sticky='ew', pady=4)
        return widget

    def _onboarding_add(self):
        self._onboarding_open_form(existing=None)

    def _onboarding_edit(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_onboarding(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.onboarding_tree.selection() if hasattr(self, 'onboarding_tree') else ()
        if not pick:
            return
        try:
            item_id = int(pick[0])
        except (TypeError, ValueError):
            return
        existing = get_onboarding_item(item_id)
        if not existing:
            return
        self._onboarding_open_form(existing=existing)

    def _onboarding_delete(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_onboarding(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.onboarding_tree.selection() if hasattr(self, 'onboarding_tree') else ()
        if not pick:
            return
        try:
            item_id = int(pick[0])
        except (TypeError, ValueError):
            return
        confirm = messagebox.askyesno(
            self.tr('sharing_culture.v2.btn.delete_selected', default='Delete Selected'),
            self.tr('sharing_culture.v2.confirm.delete_onboarding', default='Delete this onboarding item?'),
            parent=self,
        )
        if not confirm:
            return
        delete_onboarding_item(item_id, actor_id=actor_id)
        self.refresh_sharing_page()

    def _onboarding_open_form(self, existing=None):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_onboarding(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)

        is_edit = existing is not None
        dlg, body = self._build_sharing_form_dialog('dialog.onboarding.title', 'Edit Onboarding Item' if is_edit else 'Add Onboarding Item')

        title_var = tk.StringVar(value=(existing or {}).get('title') or '')
        description_var = tk.StringVar(value=(existing or {}).get('description') or '')
        linked_var = tk.StringVar(value=(existing or {}).get('linked_target') or '')
        roles_var = tk.StringVar(value=(existing or {}).get('target_roles') or '')
        order_var = tk.StringVar(value=str((existing or {}).get('display_order') or 100))

        self._add_form_row(body, 0, 'dialog.onboarding.field.title', 'Title *', ttk.Entry(body, textvariable=title_var))
        self._add_form_row(body, 1, 'dialog.onboarding.field.description', 'Description', ttk.Entry(body, textvariable=description_var))
        self._add_form_row(body, 2, 'dialog.onboarding.field.linked_target', 'Linked page/feature (e.g., Strategy, Search)', ttk.Entry(body, textvariable=linked_var))
        self._add_form_row(body, 3, 'dialog.onboarding.field.target_roles', 'Target role(s), comma-separated (blank = all)', ttk.Entry(body, textvariable=roles_var))
        self._add_form_row(body, 4, 'dialog.onboarding.field.display_order', 'Display order', ttk.Entry(body, textvariable=order_var))

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.onboarding.error.title_required', 'Title is required.')
            order_value, ok = self._parse_optional_int(order_var.get())
            if not ok:
                return self._show_sharing_validation('dialog.onboarding.error.order_numeric', 'Display order must be a number.')
            payload = {
                'title': title_value,
                'description': description_var.get().strip(),
                'linked_target': linked_var.get().strip(),
                'target_roles': roles_var.get().strip(),
                'display_order': order_value if order_value is not None else 100,
                'is_active': 1,
            }
            if is_edit:
                update_onboarding_item(int(existing['id']), payload, actor_id=actor_id)
            else:
                create_onboarding_item(payload, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _onboarding_mark_completed(self):
        actor_id, _role = self._current_user()
        pick = self.onboarding_tree.selection()
        if not pick:
            return
        mark_onboarding_complete(actor_id, int(pick[0]))
        self.refresh_sharing_page()

    def _routine_add(self):
        self._routine_open_form(existing=None)

    def _routine_edit(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_routines(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        existing = self._selected_routine_row()
        if not existing:
            return
        full = get_contribution_routine(int(existing['id']))
        if full:
            existing = full
        self._routine_open_form(existing=existing)

    def _routine_open_form(self, existing=None):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_routines(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)

        is_edit = existing is not None
        dlg, body = self._build_sharing_form_dialog('dialog.routine.title', 'Edit Contribution Routine' if is_edit else 'Create Contribution Routine')

        title_var = tk.StringVar(value=(existing or {}).get('title') or '')
        description_var = tk.StringVar(value=(existing or {}).get('description') or '')
        scope_type_var = tk.StringVar(value=(existing or {}).get('scope_type') or 'All')
        scope_value_var = tk.StringVar(value=(existing or {}).get('scope_value') or '')
        start_var = tk.StringVar(value=(existing or {}).get('start_date') or '')
        due_var = tk.StringVar(value=(existing or {}).get('due_date') or '')

        self._add_form_row(body, 0, 'dialog.routine.field.title', 'Title *', ttk.Entry(body, textvariable=title_var))
        self._add_form_row(body, 1, 'dialog.routine.field.description', 'Description', ttk.Entry(body, textvariable=description_var))
        self._add_form_row(body, 2, 'dialog.routine.field.scope_type', 'Scope type', ttk.Combobox(body, textvariable=scope_type_var, values=self._SCOPE_CHOICES, state='readonly'))
        self._add_form_row(body, 3, 'dialog.routine.field.scope_value', 'Scope value (role / domain, optional)', ttk.Entry(body, textvariable=scope_value_var))
        self._add_form_row(body, 4, 'dialog.routine.field.start_date', 'Start date (YYYY-MM-DD)', ttk.Entry(body, textvariable=start_var))
        self._add_form_row(body, 5, 'dialog.routine.field.due_date', 'Due date (YYYY-MM-DD)', ttk.Entry(body, textvariable=due_var))

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.routine.error.title_required', 'Title is required.')
            payload = {
                'title': title_value,
                'description': description_var.get().strip(),
                'scope_type': scope_type_var.get().strip() or 'All',
                'scope_value': scope_value_var.get().strip(),
                'start_date': start_var.get().strip(),
                'due_date': due_var.get().strip(),
            }
            if is_edit:
                update_contribution_routine(int(existing['id']), payload, actor_id=actor_id)
            else:
                payload.update({'status': 'Active', 'owner_actor_id': actor_id})
                create_contribution_routine(payload, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _selected_routine_row(self):
        if not hasattr(self, 'routine_tree'):
            return None
        sel = self.routine_tree.selection()
        if not sel:
            return None
        try:
            rid = int(sel[0])
        except (TypeError, ValueError):
            return None
        for row in getattr(self, '_routine_rows', []) or []:
            if int(row.get('id') or -1) == rid:
                return row
        return None

    def _routine_open(self):
        row = self._selected_routine_row()
        if not row:
            return
        full = get_contribution_routine(int(row['id'])) or row
        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
        participants = list_routine_participants(int(row['id']))
        if participants:
            participant_lines = '\n'.join(
                f"  - {p.get('actor_name') or self._shr('community.unassigned', default='Unassigned')}"
                for p in participants
            )
        else:
            participant_lines = '  ' + empty_value
        body_lines = [
            f"{self._shr('dialog.routine.field.title', default='Title')}: {full.get('title') or ''}",
            f"{self._shr('dialog.routine.field.scope_type', default='Scope type')}: {self._tr_scope(full.get('scope_type'))}",
            f"{self._shr('dialog.routine.field.start_date', default='Start')}: {full.get('start_date') or empty_value}",
            f"{self._shr('dialog.routine.field.due_date', default='Due')}: {full.get('due_date') or empty_value}",
            f"{self.tr('sharing.col.status', default='Status')}: {self._tr_status(full.get('status')) or empty_value}",
            f"{self.tr('sharing.col.participants', default='Participants')} ({len(participants)}):",
            participant_lines,
        ]
        self._show_sharing_popup(
            self.tr('sharing_culture.v2.btn.open_routine', default='Open Routine'),
            '\n'.join(body_lines),
        )

    def _routine_delete(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_routines(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        row = self._selected_routine_row()
        if not row:
            return
        confirm = messagebox.askyesno(
            self.tr('sharing_culture.v2.btn.delete_routine', default='Delete Routine'),
            self.tr('sharing_culture.v2.confirm.delete_routine', default='Delete this routine?'),
            parent=self,
        )
        if not confirm:
            return
        delete_contribution_routine(int(row['id']), actor_id=actor_id)
        self.refresh_sharing_page()

    def _routine_add_participant(self):
        actor_id, _role = self._current_user()
        row = self._selected_routine_row()
        if not row:
            return
        routine_id = int(row['id'])

        from database import get_actors_for_filter
        try:
            actor_rows = list(get_actors_for_filter() or [])
        except Exception:
            actor_rows = []
        if not actor_rows:
            return messagebox.showinfo(
                self.tr('sharing_culture.v2.btn.add_participant', default='Add Participant'),
                self._shr('community.unassigned', default='No actors available.'),
            )

        dlg, body = self._build_sharing_form_dialog('dialog.routine.add_participant_title', 'Add Participant')
        actor_choices = [f"{int(r[0])} — {r[1]}" for r in actor_rows]
        actor_var = tk.StringVar(value=actor_choices[0] if actor_choices else '')
        self._add_form_row(
            body, 0, 'dialog.routine.field.participant', 'Participant',
            ttk.Combobox(body, textvariable=actor_var, values=actor_choices, state='readonly'),
        )

        def _save():
            choice = actor_var.get().strip()
            if not choice:
                return self._show_sharing_validation('dialog.routine.error.participant_required', 'Select a participant.')
            try:
                participant_actor_id = int(choice.split(' — ', 1)[0])
            except (ValueError, IndexError):
                return self._show_sharing_validation('dialog.routine.error.participant_required', 'Select a participant.')
            add_routine_participant(routine_id, participant_actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _routine_mark_status(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_routines(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        row = self._selected_routine_row()
        if not row:
            return
        new_status = (self.routine_status_var.get() or 'Active').strip()
        if new_status not in ('Active', 'Paused', 'Completed'):
            return
        set_contribution_routine_status(int(row['id']), new_status, actor_id=actor_id)
        self.refresh_sharing_page()

    def _community_add(self):
        self._community_open_form(existing=None)

    def _community_edit(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_communities(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.community_tree.selection() if hasattr(self, 'community_tree') else ()
        if not pick:
            return
        try:
            community_id = int(pick[0])
        except (TypeError, ValueError):
            return
        existing = get_community_group(community_id)
        if not existing:
            return
        self._community_open_form(existing=existing)

    def _community_open_form(self, existing=None):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_communities(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)

        is_edit = existing is not None
        dlg, body = self._build_sharing_form_dialog('dialog.community.title', 'Edit Community' if is_edit else 'Create Community')

        title_var = tk.StringVar(value=(existing or {}).get('title') or '')
        domain_var = tk.StringVar(value=(existing or {}).get('domain_theme') or '')

        self._add_form_row(body, 0, 'dialog.community.field.title', 'Community title *', ttk.Entry(body, textvariable=title_var))
        self._add_form_row(body, 1, 'dialog.community.field.domain_theme', 'Domain / theme', ttk.Entry(body, textvariable=domain_var))

        ttk.Label(body, text=self._shr('dialog.community.field.purpose', default='Purpose'), anchor='nw').grid(row=2, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        purpose_text = tk.Text(body, height=3, wrap='word')
        purpose_text.grid(row=2, column=1, sticky='ew', pady=4)
        if existing and existing.get('purpose'):
            purpose_text.insert('1.0', existing['purpose'])

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.community.error.title_required', 'Community title is required.')
            payload = {
                'title': title_value,
                'domain_theme': domain_var.get().strip(),
                'purpose': purpose_text.get('1.0', 'end').strip(),
            }
            if is_edit:
                update_community_group(int(existing['id']), payload, actor_id=actor_id)
            else:
                payload.update({'facilitator_actor_id': actor_id, 'is_active': 1})
                create_community_group(payload, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _community_join(self):
        actor_id, _role = self._current_user()
        pick = self.community_tree.selection()
        if not pick:
            return
        add_community_member(int(pick[0]), actor_id, actor_id=actor_id)
        self.refresh_sharing_page()

    def _community_open(self):
        pick = self.community_tree.selection() if hasattr(self, 'community_tree') else ()
        if not pick:
            return
        try:
            community_id = int(pick[0])
        except (TypeError, ValueError):
            return
        info = get_community_group(community_id)
        if not info:
            return
        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
        members = list_community_members(community_id)
        if members:
            member_lines = '\n'.join(
                f"  - {m.get('actor_name') or self._shr('community.unassigned', default='Unassigned')}"
                for m in members
            )
        else:
            member_lines = '  ' + empty_value
        highlights = list_community_highlights(community_id, limit=20)
        if highlights:
            highlight_lines = '\n'.join(
                f"  [{h.get('highlight_date') or empty_value}] {h.get('title') or ''} — {h.get('summary') or ''}"
                for h in highlights
            )
        else:
            highlight_lines = '  ' + self.tr('sharing.highlights.empty', default='No highlights yet.')
        if info.get('is_active'):
            status_text = self.tr('sharing_culture.v2.status.active', default='Active')
        else:
            status_text = self.tr('sharing_culture.v2.status.inactive', default='Inactive')
        body_lines = [
            f"{self._shr('dialog.community.field.title', default='Title')}: {info.get('title') or ''}",
            f"{self._shr('dialog.community.field.domain_theme', default='Domain')}: {info.get('domain_theme') or empty_value}",
            f"{self.tr('sharing.col.facilitator', default='Facilitator')}: {info.get('facilitator_name') or self._shr('community.unassigned', default='Unassigned')}",
            f"{self.tr('sharing.col.status', default='Status')}: {status_text}",
            f"{self.tr('sharing.col.members', default='Members')} ({len(members)}):",
            member_lines,
            '',
            f"{self._shr('community.highlights', default='Community highlights')}:",
            highlight_lines,
        ]
        self._show_sharing_popup(
            self.tr('sharing_culture.v2.btn.open_community', default='Open Community'),
            '\n'.join(body_lines),
        )

    def _community_leave(self):
        actor_id, _role = self._current_user()
        pick = self.community_tree.selection() if hasattr(self, 'community_tree') else ()
        if not pick:
            return
        try:
            community_id = int(pick[0])
        except (TypeError, ValueError):
            return
        if not actor_id:
            return
        remove_community_member(community_id, actor_id)
        self.refresh_sharing_page()

    def _refresh_community_highlights(self):
        if not hasattr(self, 'community_highlights'):
            return
        pick = self.community_tree.selection() if hasattr(self, 'community_tree') else ()
        text_lines = []
        if pick:
            for row in list_community_highlights(int(pick[0]), limit=8):
                text_lines.append(f"[{row.get('highlight_date')}] {row.get('title')} — {row.get('summary')}")
        body = '\n'.join(text_lines) if text_lines else self.tr('sharing.highlights.empty', default='No highlights yet.')
        self.community_highlights.configure(state='normal')
        self.community_highlights.delete('1.0', 'end')
        self.community_highlights.insert('1.0', body)
        self.community_highlights.configure(state='disabled')

    def _community_highlight_add(self):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_communities(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.community_tree.selection()
        if not pick:
            return
        community_id = int(pick[0])

        dlg, body = self._build_sharing_form_dialog('dialog.highlight.title', 'Add Community Highlight')

        title_var = tk.StringVar()
        date_var = tk.StringVar()

        self._add_form_row(body, 0, 'dialog.highlight.field.title', 'Highlight title *', ttk.Entry(body, textvariable=title_var))
        ttk.Label(body, text=self._shr('dialog.highlight.field.summary', default='Summary'), anchor='nw').grid(row=1, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        summary_text = tk.Text(body, height=3, wrap='word')
        summary_text.grid(row=1, column=1, sticky='ew', pady=4)
        self._add_form_row(body, 2, 'dialog.highlight.field.date', 'Date (YYYY-MM-DD)', ttk.Entry(body, textvariable=date_var))

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.highlight.error.title_required', 'Highlight title is required.')
            add_community_highlight(community_id, {
                'title': title_value,
                'summary': summary_text.get('1.0', 'end').strip(),
                'highlight_date': date_var.get().strip(),
                'created_by_actor_id': actor_id,
            }, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _feedback_add(self):
        actor_id, _role = self._current_user()

        dlg, body = self._build_sharing_form_dialog('dialog.feedback.title', 'Submit Feedback')

        title_var = tk.StringVar()
        category_var = tk.StringVar(value='other')
        linked_type_var = tk.StringVar()
        linked_id_var = tk.StringVar()

        self._add_form_row(body, 0, 'dialog.feedback.field.title', 'Feedback title *', ttk.Entry(body, textvariable=title_var))
        ttk.Label(body, text=self._shr('dialog.feedback.field.description', default='Description'), anchor='nw').grid(row=1, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        description_text = tk.Text(body, height=3, wrap='word')
        description_text.grid(row=1, column=1, sticky='ew', pady=4)
        self._add_form_row(body, 2, 'dialog.feedback.field.category', 'Category', ttk.Combobox(body, textvariable=category_var, values=self._CATEGORY_CHOICES, state='readonly'))
        self._add_form_row(body, 3, 'dialog.feedback.field.linked_item_type', 'Linked item type (optional)', ttk.Entry(body, textvariable=linked_type_var))
        self._add_form_row(body, 4, 'dialog.feedback.field.linked_item_id', 'Linked item ID (optional)', ttk.Entry(body, textvariable=linked_id_var))

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.feedback.error.title_required', 'Feedback title is required.')
            linked_id_value, ok = self._parse_optional_int(linked_id_var.get())
            if not ok:
                return self._show_sharing_validation('dialog.feedback.error.linked_id_numeric', 'Linked item ID must be a number.')
            create_feedback_entry({
                'title': title_value,
                'description': description_text.get('1.0', 'end').strip(),
                'category': category_var.get().strip() or 'other',
                'linked_item_type': linked_type_var.get().strip(),
                'linked_item_id': linked_id_value,
                'submitted_by_actor_id': actor_id,
                'status': 'Open',
            }, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _feedback_resolve(self):
        actor_id, role = self._current_user()
        allowed, reason = can_resolve_feedback(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.feedback_tree.selection()
        if not pick:
            return
        feedback_id = int(pick[0])

        dlg, body = self._build_sharing_form_dialog('dialog.feedback.resolution_title', 'Resolve Feedback')
        ttk.Label(body, text=self._shr('dialog.feedback.field.resolution_notes', default='Resolution notes'), anchor='nw').grid(row=0, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        notes_text = tk.Text(body, height=4, width=48, wrap='word')
        notes_text.grid(row=0, column=1, sticky='ew', pady=4)

        def _save():
            set_feedback_status(
                feedback_id,
                status='Resolved',
                assigned_to_actor_id=actor_id,
                resolution_notes=notes_text.get('1.0', 'end').strip(),
                actor_id=actor_id,
            )
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _selected_feedback_id(self):
        if not hasattr(self, 'feedback_tree'):
            return None
        selected = self.feedback_tree.selection()
        if not selected:
            return None
        try:
            return int(selected[0])
        except (TypeError, ValueError):
            return None

    def _refresh_feedback_linked_views(self):
        if hasattr(self, 'feedback_promotion_tree'):
            empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
            self.feedback_promotion_tree.delete(*self.feedback_promotion_tree.get_children())
            for row in list_feedback_promotions(feedback_entry_id=self._selected_feedback_id(), limit=200):
                self.feedback_promotion_tree.insert('', 'end', iid=str(row['id']), values=(row.get('promotion_type'), row.get('status'), row.get('assigned_to_actor_id') or empty_value, row.get('linked_entity_type') or empty_value, row.get('linked_entity_id') or empty_value, row.get('updated_at')))

    def _feedback_promote(self, promotion_type):
        actor_id, role = self._current_user()
        allowed, reason = can_propose_feedback_promotion(role, promotion_type)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        feedback_id = self._selected_feedback_id()
        if not feedback_id:
            return messagebox.showinfo(
                self._shr('dialog.feedback_title', default='Feedback'),
                self._shr('dialog.select_feedback_first', default='Select a feedback row first.'),
            )

        dlg, body = self._build_sharing_form_dialog('dialog.feedback.promote_title', 'Propose Promotion')

        ttk.Label(
            body,
            text=self._shr('dialog.feedback.promote_target', default='Promotion type: {promotion_type}', promotion_type=promotion_type),
            anchor='w',
        ).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 8))

        reviewer_var = tk.StringVar()

        ttk.Label(body, text=self._shr('dialog.feedback.field.rationale', default='Rationale *'), anchor='nw').grid(row=1, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        rationale_text = tk.Text(body, height=4, width=48, wrap='word')
        rationale_text.grid(row=1, column=1, sticky='ew', pady=4)
        self._add_form_row(body, 2, 'dialog.feedback.field.reviewer_actor_id', 'Reviewer actor ID (optional)', ttk.Entry(body, textvariable=reviewer_var))

        def _save():
            rationale = rationale_text.get('1.0', 'end').strip()
            if not rationale:
                return self._show_sharing_validation('dialog.rationale_required', 'Rationale is required for promotion.')
            reviewer_id, ok = self._parse_optional_int(reviewer_var.get())
            if not ok:
                return self._show_sharing_validation('dialog.feedback.error.reviewer_numeric', 'Reviewer actor ID must be a number.')
            create_feedback_promotion(
                {
                    'feedback_entry_id': feedback_id,
                    'promotion_type': promotion_type,
                    'status': 'Proposed',
                    'assigned_to_actor_id': reviewer_id,
                    'rationale': rationale,
                },
                actor_id=actor_id,
            )
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _feedback_review_promotion(self):
        actor_id, role = self._current_user()
        allowed, reason = can_review_feedback_promotion(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.feedback_promotion_tree.selection() if hasattr(self, 'feedback_promotion_tree') else ()
        if not pick:
            return messagebox.showinfo(
                self._shr('dialog.promotion_title', default='Promotion'),
                self._shr('dialog.select_promotion_first', default='Select a promotion row first.'),
            )
        promotion_id = int(pick[0])
        selected = self.feedback_promotion_tree.item(pick[0], 'values') or ()
        ptype = selected[0] if selected else ''

        dlg, body = self._build_sharing_form_dialog('dialog.feedback.review_title', 'Review Promotion')

        ttk.Label(
            body,
            text=self._shr('dialog.feedback.review_target', default='Promotion type: {promotion_type}', promotion_type=ptype or '—'),
            anchor='w',
        ).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 8))

        decision_var = tk.StringVar(value='approve')
        self._add_form_row(body, 1, 'dialog.feedback.field.decision', 'Decision', ttk.Combobox(body, textvariable=decision_var, values=self._DECISION_CHOICES, state='readonly'))

        ttk.Label(body, text=self._shr('dialog.feedback.field.review_notes', default='Decision notes'), anchor='nw').grid(row=2, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        notes_text = tk.Text(body, height=3, width=48, wrap='word')
        notes_text.grid(row=2, column=1, sticky='ew', pady=4)

        approve_frame = ttk.LabelFrame(body, text=self._shr('dialog.feedback.execution_title', default='On approve — execution payload'), padding=CARD_PAD)
        approve_frame.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(8, 0))
        approve_frame.columnconfigure(1, weight=1)

        improvement_widgets = {}
        candidate_widgets = {}
        audit_widgets = {}

        def _imp_row(idx, key, default, var):
            widget = ttk.Entry(approve_frame, textvariable=var)
            ttk.Label(approve_frame, text=self._shr(key, default=default), anchor='w').grid(row=idx, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
            widget.grid(row=idx, column=1, sticky='ew', pady=4)
            return widget

        if ptype == 'ImprovementAction':
            improvement_widgets = {
                'title': tk.StringVar(),
                'description': tk.StringVar(),
                'owner': tk.StringVar(),
                'due': tk.StringVar(),
            }
            _imp_row(0, 'dialog.improvement.field.title', 'Action title', improvement_widgets['title'])
            _imp_row(1, 'dialog.improvement.field.description', 'Action description', improvement_widgets['description'])
            _imp_row(2, 'dialog.improvement.field.owner_actor_id', 'Owner actor ID', improvement_widgets['owner'])
            _imp_row(3, 'dialog.improvement.field.due_date', 'Due date (YYYY-MM-DD, optional)', improvement_widgets['due'])
        elif ptype == 'StrategyCandidate':
            candidate_widgets = {
                'title': tk.StringVar(),
                'summary': tk.StringVar(),
                'strategy_id': tk.StringVar(),
                'domain_id': tk.StringVar(),
                'objective_id': tk.StringVar(),
                'rationale': tk.StringVar(),
            }
            _imp_row(0, 'dialog.candidate.field.title', 'Candidate title', candidate_widgets['title'])
            _imp_row(1, 'dialog.candidate.field.summary', 'Candidate summary', candidate_widgets['summary'])
            _imp_row(2, 'dialog.candidate.field.strategy_id', 'Existing strategy ID (optional)', candidate_widgets['strategy_id'])
            _imp_row(3, 'dialog.candidate.field.domain_id', 'Linked strategy domain ID (optional)', candidate_widgets['domain_id'])
            _imp_row(4, 'dialog.candidate.field.objective_id', 'Linked strategy objective ID (optional)', candidate_widgets['objective_id'])
            _imp_row(5, 'dialog.candidate.field.disposition_rationale', 'Optional initial rationale', candidate_widgets['rationale'])
        elif ptype == 'AuditInput':
            audit_widgets = {
                'title': tk.StringVar(),
                'summary': tk.StringVar(),
                'owner': tk.StringVar(),
            }
            _imp_row(0, 'dialog.audit_signal.field.title', 'Audit input signal title', audit_widgets['title'])
            _imp_row(1, 'dialog.audit_signal.field.summary', 'Signal summary', audit_widgets['summary'])
            _imp_row(2, 'dialog.audit_signal.field.owner_actor_id', 'Owner actor ID (optional)', audit_widgets['owner'])
        else:
            ttk.Label(
                approve_frame,
                text=self._shr('dialog.feedback.no_payload', default='No additional payload required for this promotion type.'),
                anchor='w',
            ).grid(row=0, column=0, sticky='w')

        def _save():
            decision = decision_var.get().strip().lower()
            if decision not in self._DECISION_CHOICES:
                return self._show_sharing_validation('dialog.decision_invalid', "Decision must be 'approve' or 'reject'.")
            notes = notes_text.get('1.0', 'end').strip()
            payload = {}
            if decision == 'approve' and ptype == 'ImprovementAction':
                owner_value, ok = self._parse_optional_int(improvement_widgets['owner'].get())
                if not ok:
                    return self._show_sharing_validation('dialog.feedback.error.owner_numeric', 'Owner actor ID must be a number.')
                payload = {
                    'title': improvement_widgets['title'].get().strip(),
                    'description': improvement_widgets['description'].get().strip(),
                    'owner_actor_id': owner_value,
                    'due_date': improvement_widgets['due'].get().strip(),
                    'status': 'Open',
                }
            elif decision == 'approve' and ptype == 'StrategyCandidate':
                strategy_value, ok1 = self._parse_optional_int(candidate_widgets['strategy_id'].get())
                domain_value, ok2 = self._parse_optional_int(candidate_widgets['domain_id'].get())
                objective_value, ok3 = self._parse_optional_int(candidate_widgets['objective_id'].get())
                if not (ok1 and ok2 and ok3):
                    return self._show_sharing_validation('dialog.feedback.error.ids_numeric', 'Strategy / domain / objective IDs must be numbers.')
                payload = {
                    'title': candidate_widgets['title'].get().strip(),
                    'summary': candidate_widgets['summary'].get().strip(),
                    'strategy_id': strategy_value,
                    'domain_id': domain_value,
                    'objective_id': objective_value,
                    'disposition_rationale': candidate_widgets['rationale'].get().strip(),
                }
            elif decision == 'approve' and ptype == 'AuditInput':
                owner_value, ok = self._parse_optional_int(audit_widgets['owner'].get())
                if not ok:
                    return self._show_sharing_validation('dialog.feedback.error.owner_numeric', 'Owner actor ID must be a number.')
                payload = {
                    'title': audit_widgets['title'].get().strip(),
                    'signal_summary': audit_widgets['summary'].get().strip(),
                    'owner_actor_id': owner_value,
                    'disposition': 'Pending Review',
                    'disposition_rationale': notes,
                }
            review_feedback_promotion(promotion_id, decision=decision, actor_id=actor_id, review_notes=notes, execution_payload=payload)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _improvement_set_status(self, status):
        actor_id, role = self._current_user()
        allowed, reason = can_manage_improvement_action(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.improvement_tree.selection() if hasattr(self, 'improvement_tree') else ()
        if not pick:
            return messagebox.showinfo(
                self._shr('dialog.improvement_title', default='Improvement'),
                self._shr('dialog.select_improvement_first', default='Select an improvement action first.'),
            )
        improvement_id = int(pick[0])

        if status not in ('Done', 'Closed'):
            set_improvement_action_status(improvement_id, status=status, actor_id=actor_id, closure_notes='', closure_category=None)
            self.refresh_sharing_page()
            return

        dlg, body = self._build_sharing_form_dialog('dialog.improvement.closure_title', 'Close Improvement Action')

        category_var = tk.StringVar()
        ttk.Label(body, text=self._shr('dialog.improvement.field.closure_notes', default='Closure notes'), anchor='nw').grid(row=0, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        notes_text = tk.Text(body, height=4, width=48, wrap='word')
        notes_text.grid(row=0, column=1, sticky='ew', pady=4)
        self._add_form_row(body, 1, 'dialog.improvement.field.closure_category', 'Closure category', ttk.Combobox(body, textvariable=category_var, values=self._CLOSURE_CATEGORY_CHOICES, state='readonly'))

        def _save():
            category = category_var.get().strip().lower() or None
            set_improvement_action_status(
                improvement_id,
                status=status,
                actor_id=actor_id,
                closure_notes=notes_text.get('1.0', 'end').strip(),
                closure_category=category,
            )
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _set_selected_audit_input_disposition(self):
        actor_id, role = self._current_user()
        allowed, reason = can_review_feedback_promotion(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.feedback_promotion_tree.selection() if hasattr(self, 'feedback_promotion_tree') else ()
        if not pick:
            return messagebox.showinfo(
                self._shr('dialog.audit_input_title', default='Audit Input'),
                self._shr('dialog.select_promotion_first', default='Select a promotion row first.'),
            )
        promotion_id = int(pick[0])
        audits = [x for x in list_audit_inputs(limit=300) if int(x.get('promotion_id')) == promotion_id]
        if not audits:
            return messagebox.showinfo(
                self._shr('dialog.audit_input_title', default='Audit Input'),
                self._shr('dialog.no_audit_input_linked', default='No executed audit input linked to selected promotion.'),
            )
        audit_id = int(audits[0]['id'])

        dlg, body = self._build_sharing_form_dialog('dialog.audit_disposition.title', 'Set Audit Input Disposition')

        disposition_var = tk.StringVar(value='Accepted into Audit Backlog')
        self._add_form_row(body, 0, 'dialog.audit_disposition.field.disposition', 'Disposition', ttk.Combobox(body, textvariable=disposition_var, values=self._DISPOSITION_CHOICES, state='readonly'))

        ttk.Label(body, text=self._shr('dialog.audit_disposition.field.rationale', default='Rationale / comments'), anchor='nw').grid(row=1, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        rationale_text = tk.Text(body, height=4, width=48, wrap='word')
        rationale_text.grid(row=1, column=1, sticky='ew', pady=4)

        def _save():
            disposition = disposition_var.get().strip()
            if not disposition:
                return self._show_sharing_validation('dialog.audit_disposition.error.required', 'Select a disposition value.')
            set_audit_input_disposition(audit_id, disposition=disposition, actor_id=actor_id, rationale=rationale_text.get('1.0', 'end').strip())
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)

    def _export_feedback_dossier(self):
        feedback_id = self._selected_feedback_id()
        promotion_id = None
        psel = self.feedback_promotion_tree.selection() if hasattr(self, 'feedback_promotion_tree') else ()
        if psel:
            promotion_id = int(psel[0])
        if not feedback_id and not promotion_id:
            return messagebox.showinfo(
                self._shr('dialog.export_title', default='Export'),
                self._shr('dialog.select_feedback_or_promotion_first', default='Select a feedback row (or linked promotion) first.'),
            )
        out = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON', '*.json')], initialfile=f"feedback_dossier_{feedback_id or promotion_id}.json")
        if not out:
            return
        path = export_feedback_promotion_dossier_file(out, feedback_entry_id=feedback_id, promotion_id=promotion_id)
        messagebox.showinfo(
            self._shr('dialog.exported_title', default='Exported'),
            self._shr('dialog.dossier_exported_to', default='Dossier exported to:\n{path}', path=path),
        )

    # ------------------------------------------------------------------
    # Feedback / Improvement tab actions (feedback_items)
    # ------------------------------------------------------------------

    def _feedback_item_open(self):
        row = self._selected_feedback_item_row()
        if not row:
            return
        full = get_feedback_item(int(row['id'])) or row
        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
        type_label = self.tr(
            f"sharing_culture.v2.feedback.type.{(full.get('type') or '').lower()}",
            default=full.get('type') or empty_value,
        )
        status_token = (full.get('status') or '').lower().replace(' ', '_')
        status_label = self.tr(
            f"sharing_culture.v2.feedback.status.{status_token}",
            default=full.get('status') or empty_value,
        )
        body_lines = [
            f"ID: {full.get('id')}",
            f"{self.tr('sharing_culture.v2.feedback.col_subject', default='Subject')}: {full.get('subject') or empty_value}",
            f"{self.tr('sharing_culture.v2.feedback.col_type', default='Type')}: {type_label}",
            f"{self.tr('sharing_culture.v2.feedback.col_status', default='Status')}: {status_label}",
            f"{self.tr('sharing_culture.v2.feedback.col_submitter', default='Submitter')}: {full.get('submitter_name') or empty_value}",
            f"{self.tr('sharing_culture.v2.feedback.col_owner', default='Owner')}: {full.get('owner_name') or empty_value}",
            f"{self.tr('sharing_culture.v2.feedback.col_date', default='Date')}: {(full.get('created_at') or '')[:19] or empty_value}",
            '',
            f"{self.tr('sharing_culture.v2.feedback.field.description', default='Description')}:",
            full.get('description') or empty_value,
        ]
        if full.get('resolution_text'):
            body_lines.extend([
                '',
                f"{self.tr('common.label.resolution', default='Resolution')}:",
                full.get('resolution_text'),
            ])
        messagebox.showinfo(
            self.tr('sharing_culture.v2.feedback.btn.open', default='Open Feedback'),
            '\n'.join(body_lines),
            parent=self,
        )

    def _feedback_item_edit(self):
        actor_id, role = self._current_user()
        if (role or '').strip().lower() not in ('admin', 'administrator', 'administrateur'):
            return messagebox.showwarning(
                self._shr('dialog.denied_title', default='Denied'),
                self.tr('common.error.admin_only', default='Only administrators can edit this entry.'),
            )
        row = self._selected_feedback_item_row()
        if not row:
            return
        full = get_feedback_item(int(row['id'])) or row
        self._feedback_item_open_form(existing=full)

    def _feedback_item_mark_resolved(self):
        actor_id, _role = self._current_user()
        row = self._selected_feedback_item_row()
        if not row or row.get('status') not in ('Open', 'In Progress'):
            return
        prompt = self.tr(
            'sharing_culture.v2.feedback.dialog.resolution_prompt',
            default='Enter resolution text:',
        )
        resolution = simpledialog.askstring(
            self.tr('sharing_culture.v2.feedback.btn.mark_resolved', default='Mark Resolved'),
            prompt,
            parent=self,
        )
        if resolution is None:
            return
        resolution = resolution.strip()
        if not resolution:
            return self._show_sharing_validation(
                'sharing_culture.v2.feedback.error.resolution_required',
                'Resolution text is required.',
            )
        set_feedback_item_status(
            int(row['id']),
            status='Resolved',
            resolution_text=resolution,
            actor_id=actor_id,
        )
        self.refresh_sharing_page()

    def _feedback_item_reject(self):
        actor_id, _role = self._current_user()
        row = self._selected_feedback_item_row()
        if not row or row.get('status') not in ('Open', 'In Progress'):
            return
        prompt = self.tr(
            'sharing_culture.v2.feedback.dialog.rejection_prompt',
            default='Enter rejection rationale:',
        )
        rationale = simpledialog.askstring(
            self.tr('sharing_culture.v2.feedback.btn.reject', default='Reject'),
            prompt,
            parent=self,
        )
        if rationale is None:
            return
        rationale = rationale.strip()
        if not rationale:
            return self._show_sharing_validation(
                'sharing_culture.v2.feedback.error.rationale_required',
                'Rejection rationale is required.',
            )
        set_feedback_item_status(
            int(row['id']),
            status='Rejected',
            resolution_text=rationale,
            actor_id=actor_id,
        )
        self.refresh_sharing_page()

    def _feedback_item_submit_new(self):
        self._feedback_item_open_form(existing=None)

    def _feedback_item_open_form(self, existing=None):
        actor_id, _role = self._current_user()
        is_edit = existing is not None
        title_default = (
            'Edit Feedback' if is_edit else 'Submit New Feedback'
        )
        title_key = (
            'sharing_culture.v2.feedback.btn.edit' if is_edit
            else 'sharing_culture.v2.feedback.dialog.submit_title'
        )
        dlg = tk.Toplevel(self)
        dlg.title(self.tr(title_key, default=title_default))
        dlg.transient(self)
        dlg.resizable(False, False)
        dlg.grab_set()

        body = ttk.Frame(dlg, padding=(CARD_PAD, CARD_PAD))
        body.pack(fill='both', expand=True)
        body.columnconfigure(1, weight=1)

        subject_var = tk.StringVar(value=(existing or {}).get('subject') or '')
        type_var = tk.StringVar(value=(existing or {}).get('type') or 'Suggestion')
        status_var = tk.StringVar(value=(existing or {}).get('status') or 'Open')

        ttk.Label(
            body,
            text=self.tr('sharing_culture.v2.feedback.field.subject', default='Subject'),
            anchor='w',
        ).grid(row=0, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=subject_var, width=60).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(
            body,
            text=self.tr('sharing_culture.v2.feedback.field.description', default='Description'),
            anchor='nw',
        ).grid(row=1, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        description_text = tk.Text(body, height=5, width=60, wrap='word')
        description_text.grid(row=1, column=1, sticky='ew', pady=4)
        if existing and existing.get('description'):
            description_text.insert('1.0', existing.get('description'))

        ttk.Label(
            body,
            text=self.tr('sharing_culture.v2.feedback.field.type', default='Type'),
            anchor='w',
        ).grid(row=2, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Combobox(
            body,
            textvariable=type_var,
            values=list(self._FEEDBACK_TYPE_VALUES),
            state='readonly',
        ).grid(row=2, column=1, sticky='ew', pady=4)

        if is_edit:
            ttk.Label(
                body,
                text=self.tr('sharing_culture.v2.feedback.col_status', default='Status'),
                anchor='w',
            ).grid(row=3, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
            ttk.Combobox(
                body,
                textvariable=status_var,
                values=list(self._FEEDBACK_STATUS_VALUES),
                state='readonly',
            ).grid(row=3, column=1, sticky='ew', pady=4)

        def _save():
            subject = subject_var.get().strip()
            if not subject:
                return self._show_sharing_validation(
                    'sharing_culture.v2.feedback.error.subject_required',
                    'Subject is required.',
                )
            description = description_text.get('1.0', 'end').strip()
            if not description:
                return self._show_sharing_validation(
                    'sharing_culture.v2.feedback.error.description_required',
                    'Description is required.',
                )
            type_value = (type_var.get() or 'Suggestion').strip()
            if type_value not in self._FEEDBACK_TYPE_VALUES:
                type_value = 'Suggestion'
            if is_edit:
                payload = {
                    'subject': subject,
                    'description': description,
                    'type': type_value,
                    'status': status_var.get().strip() or 'Open',
                }
                update_feedback_item(int(existing['id']), payload, actor_id=actor_id)
            else:
                create_feedback_item({
                    'submitter_actor_id': actor_id,
                    'subject': subject,
                    'description': description,
                    'type': type_value,
                    'status': 'Open',
                    'created_at': utc_now().isoformat(timespec='seconds'),
                }, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        bar = ttk.Frame(dlg, padding=(CARD_PAD, 0, CARD_PAD, CARD_PAD))
        bar.pack(fill='x')
        ttk.Button(
            bar,
            text=self.tr('common.action.cancel', default='Cancel'),
            command=dlg.destroy,
        ).pack(side='right', padx=BUTTON_PAD_X)
        ttk.Button(
            bar,
            text=self.tr('common.action.save', default='Save'),
            command=_save,
        ).pack(side='right', padx=BUTTON_PAD_X)

    def _recognition_add(self):
        self._recognition_open_form(existing=None)

    def _recognition_edit(self):
        actor_id, role = self._current_user()
        allowed, reason = can_issue_recognition(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.recognition_tree.selection() if hasattr(self, 'recognition_tree') else ()
        if not pick:
            return
        try:
            rec_id = int(pick[0])
        except (TypeError, ValueError):
            return
        existing = get_recognition_entry(rec_id)
        if not existing:
            return
        self._recognition_open_form(existing=existing)

    def _recognition_delete(self):
        actor_id, role = self._current_user()
        allowed, reason = can_issue_recognition(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)
        pick = self.recognition_tree.selection() if hasattr(self, 'recognition_tree') else ()
        if not pick:
            return
        try:
            rec_id = int(pick[0])
        except (TypeError, ValueError):
            return
        confirm = messagebox.askyesno(
            self.tr('sharing_culture.v2.btn.delete_entry', default='Delete Entry'),
            self.tr('sharing_culture.v2.confirm.delete_entry', default='Delete this recognition entry?'),
            parent=self,
        )
        if not confirm:
            return
        delete_recognition_entry(rec_id, actor_id=actor_id)
        self.refresh_sharing_page()

    def _recognition_open(self):
        pick = self.recognition_tree.selection() if hasattr(self, 'recognition_tree') else ()
        if not pick:
            return
        try:
            rec_id = int(pick[0])
        except (TypeError, ValueError):
            return
        info = get_recognition_entry(rec_id)
        if not info:
            return
        empty_value = self.tr('sharing_culture.v2.empty_value', default='—')
        body_lines = [
            f"{self.tr('sharing.col.date', default='Date')}: {info.get('award_date') or empty_value}",
            f"{self.tr('sharing.col.actor', default='Actor')}: {info.get('actor_name') or info.get('actor_id') or empty_value}",
            f"{self.tr('sharing.col.title', default='Title')}: {info.get('title') or ''}",
            '',
            f"{self.tr('sharing.col.reason', default='Reason')}:",
            info.get('reason') or empty_value,
        ]
        self._show_sharing_popup(
            self.tr('sharing_culture.v2.btn.open_entry', default='Open Entry'),
            '\n'.join(body_lines),
        )

    def _recognition_open_form(self, existing=None):
        actor_id, role = self._current_user()
        allowed, reason = can_issue_recognition(role)
        if not allowed:
            return messagebox.showwarning(self._shr('dialog.denied_title', default='Denied'), reason)

        is_edit = existing is not None
        dlg, body = self._build_sharing_form_dialog('dialog.recognition.title', 'Edit Recognition' if is_edit else 'Issue Recognition')

        target_var = tk.StringVar(value=str((existing or {}).get('actor_id') or ''))
        title_var = tk.StringVar(value=(existing or {}).get('title') or '')
        date_var = tk.StringVar(value=(existing or {}).get('award_date') or '')

        self._add_form_row(body, 0, 'dialog.recognition.field.actor_id', 'Actor ID to recognize *', ttk.Entry(body, textvariable=target_var))
        self._add_form_row(body, 1, 'dialog.recognition.field.title', 'Title *', ttk.Entry(body, textvariable=title_var))
        ttk.Label(body, text=self._shr('dialog.recognition.field.reason', default='Reason'), anchor='nw').grid(row=2, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        reason_text = tk.Text(body, height=3, wrap='word')
        reason_text.grid(row=2, column=1, sticky='ew', pady=4)
        if existing and existing.get('reason'):
            reason_text.insert('1.0', existing['reason'])
        self._add_form_row(body, 3, 'dialog.recognition.field.date', 'Date (YYYY-MM-DD)', ttk.Entry(body, textvariable=date_var))

        def _save():
            target_value, ok = self._parse_optional_int(target_var.get())
            if not ok or target_value is None:
                return self._show_sharing_validation('dialog.recognition.error.actor_required', 'Actor ID to recognize is required (numeric).')
            title_value = title_var.get().strip()
            if not title_value:
                return self._show_sharing_validation('dialog.recognition.error.title_required', 'Title is required.')
            payload = {
                'actor_id': target_value,
                'title': title_value,
                'reason': reason_text.get('1.0', 'end').strip(),
                'award_date': date_var.get().strip(),
            }
            if is_edit:
                update_recognition_entry(int(existing['id']), payload, actor_id=actor_id)
            else:
                payload['created_by_actor_id'] = actor_id
                create_recognition_entry(payload, actor_id=actor_id)
            dlg.destroy()
            self.refresh_sharing_page()

        self._add_sharing_form_buttons(dlg, _save)
