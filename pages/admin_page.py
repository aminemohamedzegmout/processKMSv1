from data.clock import utc_now
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox, filedialog, simpledialog, colorchooser
import csv
import json
import os
import sqlite3
import time
import calendar
import logging
import threading
import traceback
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, date, timedelta

from services.admin_service import get_actors_for_filter, load_audit_log_rows
from database import (
    get_disposal_register,
    get_disposal_record,
    insert_disposal_record,
    update_disposal_record,
    list_access_log,
    list_legal_handling_entries,
    get_legal_handling_entry,
    insert_legal_handling_entry,
    update_legal_handling_entry,
    update_legal_handling_status,
    get_knowledge_assets_catalog,
    get_access_groups,
)

import ttkbootstrap as tb

from rendering.graph import generate_graph, generate_bpmn, generate_institution_bpmn
from analytics.kpi import get_monthly_review_snapshot
from rendering.widgets import Tooltip, Image, ImageCanvasViewer, bind_mousewheel, async_render
from ui_shared.shared_ui import (
    build_action_bar as build_shared_action_bar,
    build_kms_button_styles,
    set_button_enabled as set_shared_button_enabled,
    guarded_command as shared_guarded_command,
    set_tooltip as set_shared_tooltip,
    apply_actionbar_theme as apply_shared_actionbar_theme,
    compute_missing_prereqs,
    update_badge_and_guidance,
    set_indicator as set_prereq_indicator,
    render_prereq_summary,
)
from policy.rbac import CLASSIFICATIONS
from services.workflows.process_wizard import process_wizard_quality_report, process_wizard_auto_number
from ui_shared.forms.process_fields import get_process_field_options, bind_institution_department, build_process_governance_fields
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs
from ui_components.task_editor_dialog import open_task_editor
from ui_components.design_system import CARD_PAD, create_empty_state, create_help_button, create_page_header
from ui_infra.ui_safe import safe_get_current_tab_name, widget_exists
from ui_infra.config import clamp_ui_config
from ui_components.scrollable_frame import ScrollableFrame
from ui_shared.tokens import SPACING, SECTION_GAP, CARD_GAP, MIN_WINDOW_SIZE, make_section, make_card


PADX, PADY = 12, 8


ADMIN_ENTITY_TYPE_LABEL_KEYS = {
    'knowledge_asset': 'administration.v2.entity.knowledge_asset',
    'process': 'administration.v2.entity.process',
    'km_feedback_entry': 'administration.v2.entity.km_feedback_entry',
    'km_feedback_promotion': 'administration.v2.entity.km_feedback_promotion',
    'km_improvement_action': 'administration.v2.entity.km_improvement_action',
    'km_recognition_entry': 'administration.v2.entity.km_recognition_entry',
    'audit_assessment': 'administration.v2.entity.audit_assessment',
    'risk_register': 'administration.v2.entity.risk_register',
    'knowledge_map': 'administration.v2.entity.knowledge_map',
    'strategy': 'administration.v2.entity.strategy',
    'objective': 'administration.v2.entity.objective',
    'priority_domain': 'administration.v2.entity.priority_domain',
    'roadmap_milestone': 'administration.v2.entity.roadmap_milestone',
    'kpi_target': 'administration.v2.entity.kpi_target',
    'decision': 'administration.v2.entity.decision',
    'meeting': 'administration.v2.entity.meeting',
    'onboarding_item': 'administration.v2.entity.onboarding_item',
    'contribution_routine': 'administration.v2.entity.contribution_routine',
    'community': 'administration.v2.entity.community',
    'disposal_record': 'administration.v2.entity.disposal_record',
    'access_log': 'administration.v2.entity.access_log',
    'legal_handling': 'administration.v2.entity.legal_handling',
    'actor': 'administration.v2.entity.actor',
}

ADMIN_ENTITY_TYPE_DEFAULT_LABELS = {
    'knowledge_asset': 'Knowledge Asset',
    'process': 'Process',
    'km_feedback_entry': 'Feedback Entry',
    'km_feedback_promotion': 'Feedback Promotion',
    'km_improvement_action': 'Improvement Action',
    'km_recognition_entry': 'Recognition Entry',
    'audit_assessment': 'Audit Assessment',
    'risk_register': 'Risk Register',
    'knowledge_map': 'Knowledge Map',
    'strategy': 'Strategy',
    'objective': 'Objective',
    'priority_domain': 'Priority Domain',
    'roadmap_milestone': 'Roadmap Milestone',
    'kpi_target': 'KPI Target',
    'decision': 'Decision',
    'meeting': 'Meeting',
    'onboarding_item': 'Onboarding Item',
    'contribution_routine': 'Contribution Routine',
    'community': 'Community',
    'disposal_record': 'Disposal Record',
    'access_log': 'Access Log',
    'legal_handling': 'Legal Handling Decision',
    'actor': 'Employee',
}


def _format_audit_timestamp(raw):
    """Convert ISO 'YYYY-MM-DDTHH:MM:SS[.ffffff]' to 'YYYY-MM-DD HH:MM'."""
    if not raw:
        return ''
    text = str(raw).strip()
    if not text:
        return ''
    sep_index = -1
    if 'T' in text:
        sep_index = text.index('T')
    elif ' ' in text:
        sep_index = text.index(' ')
    if sep_index == -1:
        return text
    date_part = text[:sep_index]
    time_part = text[sep_index + 1:]
    # Drop seconds/microseconds: keep only HH:MM
    time_part = time_part.split('.', 1)[0]
    bits = time_part.split(':')
    if len(bits) >= 2:
        time_part = f'{bits[0]}:{bits[1]}'
    return f'{date_part} {time_part}'.strip()


def _format_audit_notes_inline(raw):
    """Pretty-format common JSON note shapes for inline display.

    For ``{"event_type": X, "from_status": Y, "to_status": Z}`` returns
    ``"X: Y → Z"``. Other JSON values are returned as compact JSON.
    Plain text is returned unchanged.
    """
    if raw is None:
        return ''
    text = str(raw).strip()
    if not text:
        return ''
    if not (text.startswith('{') or text.startswith('[')):
        return text
    try:
        parsed = json.loads(text)
    except Exception:
        return text
    if isinstance(parsed, dict):
        event_type = parsed.get('event_type')
        from_status = parsed.get('from_status')
        to_status = parsed.get('to_status')
        if event_type and (from_status or to_status):
            return f"{event_type}: {from_status or '—'} → {to_status or '—'}"
        if event_type and len(parsed) == 1:
            return str(event_type)
        try:
            return json.dumps(parsed, ensure_ascii=False, separators=(', ', ': '))
        except Exception:
            return text
    try:
        return json.dumps(parsed, ensure_ascii=False, separators=(', ', ': '))
    except Exception:
        return text


def _truncate_for_cell(text, max_chars=160):
    if text is None:
        return ''
    s = str(text)
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 1].rstrip() + '…'


class AdminPageMixin:
    def _on_settings_language_selected(self, _event=None):
        selected = self.settings_language_var.get().strip()
        code = getattr(self, 'settings_language_code_by_label', {}).get(selected)
        if not code:
            return
        self.set_language(code)

    def _refresh_settings_language_controls(self):
        if not hasattr(self, 'settings_language_cb') or not widget_exists(self.settings_language_cb):
            return
        labels_by_code = self.language_options()
        self.settings_language_code_by_label = {label: code for code, label in labels_by_code.items()}
        values = [labels_by_code[code] for code in labels_by_code]
        self.settings_language_cb.configure(values=values)
        active_code = getattr(self.localizer, 'language', 'en')
        self.settings_language_var.set(labels_by_code.get(active_code, active_code))
        if hasattr(self, 'settings_language_section_var'):
            self.settings_language_section_var.set(self.tr('settings.advanced.language_section', default='Language'))
        if hasattr(self, 'settings_language_label_var'):
            self.settings_language_label_var.set(self.tr('settings.advanced.language_label', default='UI Language'))
        if hasattr(self, 'settings_language_help_var'):
            self.settings_language_help_var.set(self.tr('settings.advanced.language_help', default=self.tr('settings.language.help')))

    def show_admin(self, tab_name='Audit Log'):
        tab_aliases = {
            'Audit Log': 'Audit Log',
            'Settings': 'Settings',
            'Employees': 'Employees',
            'Disposal Register': 'Disposal Register',
            'Security': 'Security',
        }
        target = tab_aliases.get(tab_name, 'Audit Log')
        self.show_page('Administration')
        if not hasattr(self, 'admin_tab_ids'):
            return
        if not can_view_tab(self._current_user_role(), 'Administration', target):
            allowed_tabs = get_allowed_tabs(self._current_user_role(), 'Administration')
            target = allowed_tabs[0] if allowed_tabs else None
            if not target:
                self.show_page(self._first_allowed_page())
                return
        tab_id = self.admin_tab_ids.get(target)
        if tab_id:
            self.admin_notebook.select(tab_id)
            self._ensure_admin_tab_built(target)
            self._refresh_admin_tab(target)

    def show_govern(self, tab_name='Audit Log'):
        self.show_admin(tab_name)

    def _admin_classification_display(self, value):
        mapping = {
            'All': self.tr('admin.security.filter.all', default='All'),
            'Confidential': self.tr('admin.security.classification.confidential', default='Confidential'),
            'Restricted': self.tr('admin.security.classification.restricted', default='Restricted'),
        }
        return mapping.get(value, value)

    def _admin_classification_internal(self, display):
        reverse = {
            self.tr('admin.security.filter.all', default='All'): 'All',
            self.tr('admin.security.classification.confidential', default='Confidential'): 'Confidential',
            self.tr('admin.security.classification.restricted', default='Restricted'): 'Restricted',
        }
        return reverse.get(display, display)

    def _admin_decision_display(self, value):
        mapping = {
            'Full Disclosure': self.tr('admin.security.legal.decision.full', default='Full Disclosure'),
            'Partial Disclosure': self.tr('admin.security.legal.decision.partial', default='Partial Disclosure'),
            'Refusal': self.tr('admin.security.legal.decision.refusal', default='Refusal'),
        }
        return mapping.get(value, value)

    def _admin_decision_internal(self, display):
        reverse = {
            self.tr('admin.security.legal.decision.full', default='Full Disclosure'): 'Full Disclosure',
            self.tr('admin.security.legal.decision.partial', default='Partial Disclosure'): 'Partial Disclosure',
            self.tr('admin.security.legal.decision.refusal', default='Refusal'): 'Refusal',
        }
        return reverse.get(display, display)

    def _admin_entity_display(self, value):
        mapping = {
            'All': self.tr('admin.audit.filter.all', default='All'),
            'process': self.tr('administration.v2.entity.process', default='Process'),
            'task': self.tr('admin.audit.entity.task', default='task'),
            'actor': self.tr('admin.audit.entity.actor', default='actor'),
            'access_group': self.tr('admin.audit.entity.access_group', default='access_group'),
            'actor_access': self.tr('admin.audit.entity.actor_access', default='actor_access'),
        }
        return mapping.get(value, value)

    def _admin_entity_internal(self, display):
        reverse = {
            self.tr('admin.audit.filter.all', default='All'): 'All',
            self.tr('administration.v2.entity.process', default='Process'): 'process',
            self.tr('admin.audit.entity.task', default='task'): 'task',
            self.tr('admin.audit.entity.actor', default='actor'): 'actor',
            self.tr('admin.audit.entity.access_group', default='access_group'): 'access_group',
            self.tr('admin.audit.entity.actor_access', default='actor_access'): 'actor_access',
        }
        return reverse.get(display, display)

    def _admin_range_display(self, value):
        mapping = {
            '7': self.tr('admin.audit.range.7', default='7'),
            '30': self.tr('admin.audit.range.30', default='30'),
            'All': self.tr('admin.audit.range.all', default='All'),
        }
        return mapping.get(value, value)

    def _admin_range_internal(self, display):
        reverse = {
            self.tr('admin.audit.range.7', default='7'): '7',
            self.tr('admin.audit.range.30', default='30'): '30',
            self.tr('admin.audit.range.all', default='All'): 'All',
        }
        return reverse.get(display, display)

    def _admin_actor_all_display(self):
        return self.tr('admin.audit.filter.all', default='All')

    def _admin_entity_type_label(self, raw):
        """Translate a raw entity_type identifier to a human label."""
        if raw is None:
            return ''
        key = str(raw).strip()
        if not key:
            return ''
        loc_key = ADMIN_ENTITY_TYPE_LABEL_KEYS.get(key)
        if loc_key:
            default = ADMIN_ENTITY_TYPE_DEFAULT_LABELS.get(key, key)
            return self.tr(loc_key, default=default)
        return f'{key} (raw)'

    # ------------------------------------------------------------------
    # Help popups (page-level, tab-level, section-level)
    # ------------------------------------------------------------------

    _ADMIN_PAGE_HELP_DEFAULT_TITLE = 'About Administration'
    _ADMIN_PAGE_HELP_DEFAULT_BODY = (
        'The Administration page is the system-control hub for KM platform stewards. It is where admins:\n\n'
        '- Audit Log — Review every system event with filters by entity, actor, time range, and full-text search. '
        'The audit log is the canonical evidence trail for ISO 27001 §A.12.4 (logging and monitoring) and '
        'ISO 30401 monitoring requirements.\n\n'
        "- Settings — Configure the platform's appearance (Theme, Typography, Tables, Layout) and advanced behavior. "
        'Live Preview shows changes before they are applied.\n\n'
        '- Disposal Register — Track every formal disposal of a knowledge asset, including reason and approver, '
        'in line with Annex D retention and disposal rules.\n\n'
        '- Security — Monitor access events (who viewed what classified asset, when) and record formal legal '
        'handling decisions (full / partial / no disclosure with redaction status), supporting Annex E security '
        'and privacy controls.\n\n'
        '- Employees — Manage team members: their position, department, institution, system Role '
        '(Viewer / Editor / Reviewer / Admin), and Access Group memberships. Role and Access Group together '
        'define what each user can see and do via the RBAC policy.\n\n'
        'Framework alignment: ISO 30401 §7 (Support — resources, competence, awareness, communication, '
        'documented information); ISO 27001 §A.9 (Access control), §A.12.4 (Logging and monitoring); '
        'ISO 9001 §7.5 (documented information); Annexes D (retention/disposal) and E (security/privacy).'
    )

    _ADMIN_TAB_HELP_DEFAULTS = {
        'audit_log': (
            'About the Audit Log',
            'The Audit Log records every significant event in the system, providing the evidence trail required '
            'by ISO 27001 logging requirements and ISO 30401 monitoring requirements.\n\n'
            'Each entry has:\n'
            '- Timestamp — When the event occurred (UTC, displayed in local time)\n'
            '- Actor — Who triggered the event (resolved actor name)\n'
            '- Action — What kind of event:\n'
            '  - CREATE — A new entity was created\n'
            '  - STATUS — A status change occurred (e.g., Draft → Submitted)\n'
            '  - ITEM_EVENT — A workflow event was logged on an existing item\n'
            '  - DISPOSE — An asset was disposed (linked to Disposal Register)\n'
            '  - DELETE — An entity was permanently removed\n'
            '  - LOGIN / LOGOUT — Authentication events\n'
            '- Entity Type — The kind of object involved (Knowledge Asset, Process, Feedback, etc.)\n'
            '- Entity ID — The numeric identifier of the affected entity\n'
            '- Notes — Structured event details (often JSON-formatted for machine-readable audits)\n\n'
            'Filters:\n'
            '- Entity — Limit to one entity type\n'
            "- Actor — Limit to one user's actions\n"
            '- Range — Last 24 hours / Last 7 days / Last 30 days / Last 90 days / Custom\n'
            '- Search — Full-text search across Notes\n\n'
            "Use 'Apply' to run the filtered query and 'Load more' to paginate older results. "
            "Click 'View Details' on any row to see the full Notes payload formatted for readability.\n\n"
            'Retention:\n'
            'Audit Log entries are retained according to the policy defined in Annex E §3 — minimum 5 years for '
            'events involving Confidential or Restricted classified assets, 1 year for others. Old entries are '
            'archived rather than deleted.'
        ),
        'settings': (
            'About Settings',
            'The Settings Control Center configures how the platform looks and behaves. Five categories:\n\n'
            '- Look & Feel (technical name: Theme & Color) — Pick light or dark Background, choose a Style preset '
            "(flatly, darkly, etc.), set the Highlight color, and toggle Stronger contrast for accessibility. The "
            'Live Preview pane on the right shows changes before you Apply or Save.\n\n'
            '- Text (technical name: Typography) — Font, text size, heading size, and code & data font for the '
            'whole app.\n\n'
            '- Lists & Tables (technical name: Tables) — Row text size, column heading size, row spacing, row '
            'striping, and cell borders across all data tables.\n\n'
            '- Window & Sidebar (technical name: Layout) — Sidebar width, hide sidebar labels, reopen last page, '
            'and remember window size/position.\n\n'
            '- Language & Spacing (technical name: Advanced) — UI language, spacing density, button size, and '
            'icon size.\n\n'
            'Action buttons:\n'
            '- Apply — Apply the current settings to the running app without saving (preview behavior in real screens)\n'
            '- Save — Persist the current settings as the new default\n'
            '- Reset to defaults — Revert all categories to factory defaults (with confirmation)\n'
            '- Revert — Discard unsaved changes since the last Save\n\n'
            "The 'Saved' indicator at bottom-right confirms when changes are persisted."
        ),
        'disposal': (
            'About the Disposal Register',
            'The Disposal Register records every formal disposal of a knowledge asset, providing the audit trail '
            'required by Annex D §4 (Retention and Disposal).\n\n'
            'Each entry has:\n'
            '- ID — Unique disposal record identifier\n'
            '- Asset Title — The asset being disposed (snapshot of title at disposal time)\n'
            '- Version — Version disposed (so multiple disposed versions remain traceable)\n'
            "- Reason — Why disposed (e.g., 'Replaced by new SOP', 'Information no longer accurate', 'Process retired')\n"
            '- Date — When the disposal was approved\n'
            '- Approver — Who authorized the disposal\n'
            '- Notes — Optional context (e.g., reference to the replacing asset)\n\n'
            'Why this matters:\n'
            'Knowledge that becomes outdated, inaccurate, or replaced should be formally retired — but the historical '
            'record of what was disposed and why must persist. Auditors verify both: that obsolete content is removed '
            'AND that the removal trail is complete. Deleting without a Disposal Register entry would be a governance gap.\n\n'
            'Add new entries when:\n'
            '- Bulk retirements happen (e.g., legacy SOP migration)\n'
            '- Items are removed for compliance reasons\n'
            '- Versioned replacements supersede older versions'
        ),
        'security': (
            'About Security',
            'The Security tab surfaces two distinct security records:\n\n'
            'Access Log:\n'
            'Tracks every access event on classified assets (Confidential / Restricted). Each entry shows '
            'Timestamp, Actor, Asset Type, Asset ID, Classification, and Action (view / download / edit). '
            'Filter by Actor or Classification to investigate specific access patterns. This is required '
            'evidence for ISO 27001 §A.9 (Access control) and §A.12.4 (Logging).\n\n'
            'Legal Handling Log:\n'
            'Records formal disclosure decisions for legal or regulatory requests (Moroccan public-sector context: '
            'civil-servant FOIA-equivalent requests, judicial inquiries, compliance investigations). Each entry has:\n'
            '- Asset & Version — What was requested\n'
            '- Decision — Full Disclosure / Partial Disclosure / No Disclosure\n'
            '- Legal Basis — The legal article or regulation cited\n'
            '- Redacted — Whether redactions were applied\n'
            '- Decided By — The official who approved the decision\n'
            '- Date — When the decision was logged\n\n'
            'Why both:\n'
            "The Access Log answers 'Who saw what?' (passive). The Legal Handling Log answers 'What did we formally "
            "release in response to a legal request?' (active decision). Both feed Annex E §5 (Privacy and Legal) evidence."
        ),
        'employees': (
            'About Employees',
            'The Employees tab manages all user accounts in the system. Each employee has:\n\n'
            'Identity:\n'
            '- Name — Display name shown throughout the app\n'
            "- Position — Job title (e.g., 'Senior Analyst', 'Department Head')\n"
            '- Department — Organizational unit (HR, IT, Compliance, Quality, Operations)\n'
            '- Institution — Parent organization (Ministry of Education, Ministry of Justice, etc.)\n\n'
            'Access:\n'
            '- Role — System role determining default permissions:\n'
            '  - Viewer — Read-only access to non-classified content\n'
            '  - Editor — Can create and edit Drafts and submit for review\n'
            '  - Reviewer — Can validate items in their Validation Queue\n'
            '  - Admin — Full system access\n'
            '- Access Groups — Comma-separated list of access groups that grant additional permissions on specific '
            'classified content\n\n'
            'How RBAC works:\n'
            "A user's effective permissions = Role base permissions ∪ permissions granted by their Access Groups. "
            "So a Viewer in the 'HR Confidential' group can read HR-confidential content even though their Role alone "
            "wouldn't permit it.\n\n"
            'Operations:\n'
            '- Add — Create a new employee with the form below\n'
            "- Update — Modify the selected employee's record\n"
            '- Delete — Remove an employee (admin only; cannot delete the bootstrap admin)\n'
            '- Refresh — Reload the table\n\n'
            'Note: The Initial Admin (ID 1) is the system bootstrap account and cannot be modified or deleted. '
            'It exists only to ensure recovery access if all other admins are removed.'
        ),
        'notes_column': (
            'About the Notes Column',
            'The Notes column carries structured event details, often as JSON for machine-readable audit forensics.\n\n'
            'Common Notes patterns:\n'
            "- Disposal events: 'Disposed: <reason>' (plain text)\n"
            "- Status change events: '<from_status> → <to_status>' (plain text)\n"
            '- Item events: \'{"event_type": "<event>", "from_status": "<old>", "to_status": "<new>"}\' (JSON)\n'
            '- Promotion events: \'{"event_type": "Promotion Decision", ...}\' (JSON)\n\n'
            "Click 'View Details' on any row to see the full Notes payload formatted for readability — this is the "
            'recommended way to read complex JSON entries rather than scrolling the truncated table cell.'
        ),
    }

    def _show_admin_help_popup(self):
        title = self.tr(
            'administration.v2.help.page.title',
            default=self._ADMIN_PAGE_HELP_DEFAULT_TITLE,
        )
        body = self.tr(
            'administration.v2.help.page.body',
            default=self._ADMIN_PAGE_HELP_DEFAULT_BODY,
        )
        self._show_admin_popup(title, body)

    def _show_admin_tab_help_popup(self, slug):
        descriptor = self._ADMIN_TAB_HELP_DEFAULTS.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(f'administration.v2.help.{slug}.title', default=default_title)
        body = self.tr(f'administration.v2.help.{slug}.body', default=default_body)
        self._show_admin_popup(title, body)

    def _show_admin_popup(self, title, body):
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
            height=24,
            width=78,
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
            text=self.tr('administration.v2.help.close', default='Close'),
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

    # Settings polish — per-category help popup descriptors.
    # PART 6: bodies use friendly labels with technical names in parentheses so power
    # users searching for "Bootstrap"/"Accent"/"Density" still find relevant content.
    _SETTINGS_CATEGORY_HELP = {
        'Theme & Color': (
            'theme',
            'About Look & Feel',
            (
                "Look & Feel controls how the app looks: light or dark background, the underlying style preset, "
                "your highlight color, and accessibility-oriented stronger contrast.\n\n"
                'Background (technical name: Mode):\n'
                '- Light — White/neutral backgrounds with dark text. Best for bright environments.\n'
                '- Dark — Dark backgrounds with light text. Easier on eyes in low-light settings; reduces overall '
                'screen brightness.\n\n'
                'Style preset (technical name: Bootstrap theme):\n'
                'ProcessKMS uses ttkbootstrap, which provides several pre-built color/style themes. Each preset '
                'defines the base palette of buttons, headers, and borders. Examples:\n'
                '- flatly — Clean, modern, slightly muted (default light)\n'
                '- darkly — Modern dark variant\n'
                '- cosmo — Bright, high-contrast\n'
                '- lumen — Soft pastels\n'
                '- journal — Editorial style\n\n'
                'Pick a preset that matches your environment. The Live Preview on the right shows the chosen '
                'preset in action.\n\n'
                'Highlight color (technical name: Accent):\n'
                'The highlight color is used for primary actions (Save buttons, active tabs, status badges). Pick '
                "a color that contrasts well against the chosen background and aligns with your organization's "
                'identity. Use the preset palette or click Custom... to pick any color.\n\n'
                'Stronger contrast for accessibility (technical name: High contrast):\n'
                'A dedicated accessibility mode that boosts text contrast, thickens borders, and increases '
                'focus-ring visibility. Recommended for users with low vision or in glare-prone environments. '
                'Affects the whole app, not just this page.'
            ),
        ),
        'Typography': (
            'typography',
            'About Text',
            (
                'Text controls the fonts and sizing for the entire app.\n\n'
                'Font (technical name: Font family):\n'
                "The base font used for all text. Default 'Segoe UI' on Windows. Other common choices: Inter, "
                'Roboto, Helvetica. Stick to system fonts for fastest rendering.\n\n'
                'Text size (technical name: Base font size):\n'
                'The size used for body text and form labels. Range: 9–16 pixels. Recommended: 11–13 pixels for '
                'desktop displays. Larger sizes help readability on high-resolution screens; smaller sizes pack '
                'more information.\n\n'
                'Heading size (technical name: Heading scale):\n'
                'How much bigger headings are than regular text. Three options:\n'
                '- Subtle (1.10) — Headings only slightly bigger; flat hierarchy\n'
                '- Standard (1.15) — Balanced default\n'
                '- Bold (1.30) — Strong visual hierarchy for long documents\n\n'
                'Code & data font (technical name: Monospace font):\n'
                "Used for technical content like the Audit Log details. Default 'Consolas'. Other choices: "
                'Cascadia Code, Fira Code, Source Code Pro.'
            ),
        ),
        'Tables': (
            'tables',
            'About Lists & Tables',
            (
                'Lists & Tables control the appearance and density of all data tables across the app — '
                'Validation Queue, Knowledge Assets list, Audit Log, every tab with a table.\n\n'
                'Row text size (technical name: Table font size):\n'
                'The size of text in table rows. Range: 9–14 pixels. Smaller values let you see more rows at '
                'once; larger values are easier to read.\n\n'
                'Column heading size (technical name: Header font size):\n'
                'The size of column heading text. Usually 1–2 pixels larger than the row text for visual '
                'hierarchy.\n\n'
                'Row spacing (technical name: Row height):\n'
                'The vertical space per row. Range: 18–36 pixels. Taller rows are easier to click and read; '
                'shorter rows show more data at once.\n\n'
                'Stripe rows for easier reading (technical name: Alternate row shading):\n'
                'When enabled, every other row has a subtle background tint, making it easier to scan across '
                'wide tables. Recommended on for tables with many columns.\n\n'
                'Show cell borders (technical name: Gridlines):\n'
                'When enabled, horizontal and vertical lines separate every cell. Useful for very dense data; '
                'can feel cluttered for simpler tables. Recommended off for typical use.'
            ),
        ),
        'Layout': (
            'layout',
            'About Window & Sidebar',
            (
                "Window & Sidebar controls the page structure: sidebar width, sidebar label visibility, and "
                "session restore behavior.\n\n"
                'Sidebar width:\n'
                'The width of the left navigation sidebar in pixels. Range: 180–320 pixels. Wider sidebars '
                'show longer page names; narrower sidebars give more space to page content.\n\n'
                'Hide sidebar labels (icons only) (technical name: Compact sidebar):\n'
                'When enabled, only icons are shown in the sidebar (no text labels). Hover reveals the page '
                'name. Saves significant horizontal space on smaller screens.\n\n'
                'Reopen the last page when I start the app (technical name: Restore last page on startup):\n'
                'When enabled, the app reopens on the same page you were on when you closed it. Disable to '
                'always start on the Dashboard.\n\n'
                'Remember window size and position (technical name: Restore last window size/position):\n'
                'When enabled, the app remembers its window dimensions and screen position between sessions. '
                'Disable to use system defaults each launch.'
            ),
        ),
        'Advanced': (
            'advanced',
            'About Language & Spacing',
            (
                'Language & Spacing controls language, spacing density, button size, and icon size.\n\n'
                'Language (technical name: UI Language):\n'
                'The language used for navigation, labels, popups, and all UI text. Currently English and French '
                'are fully supported. Switching languages takes effect immediately for static text; some dynamic '
                'content may require restarting the app.\n\n'
                'Spacing (technical name: Density):\n'
                'The vertical space between elements (form fields, list items, sub-sections).\n'
                "- Tight — Tight spacing; fits more content on screen\n"
                '- Standard — Balanced (default)\n'
                '- Spacious — Generous spacing; easier on the eyes for long sessions\n\n'
                'Button size:\n'
                '- Small — Tight, secondary actions\n'
                '- Standard — Standard buttons (default)\n'
                '- Large — Prominent, primary actions\n\n'
                'Icon size (technical name: Icon scale):\n'
                'The size of icons throughout the app (sidebar, tabs, action buttons).\n'
                '- Small — Subtle, less attention-grabbing\n'
                '- Standard — Default\n'
                '- Large — More visible; easier to recognize at a glance\n\n'
                'Use Tight + Small if you have a small screen or want maximum information density. Use '
                'Spacious + Large for accessibility or presentation contexts.'
            ),
        ),
    }

    # Settings polish — palette swatches per ttkbootstrap theme.
    # Each entry is (primary, secondary, success, warning, danger).
    _SETTINGS_THEME_PALETTES = {
        'flatly': ('#2c3e50', '#95a5a6', '#18bc9c', '#f39c12', '#e74c3c'),
        'darkly': ('#375a7f', '#444444', '#00bc8c', '#f39c12', '#e74c3c'),
        'cosmo': ('#2780e3', '#373a3c', '#3fb618', '#ff7518', '#ff0039'),
        'cyborg': ('#2a9fd6', '#555555', '#77b300', '#ff8800', '#cc0000'),
        'journal': ('#eb6864', '#aaaaaa', '#22b24c', '#f5e625', '#f57a00'),
        'litera': ('#4582ec', '#adb5bd', '#02b875', '#f0ad4e', '#d9534f'),
        'lumen': ('#158cba', '#f0f0f0', '#28b62c', '#ff851b', '#ff4136'),
        'minty': ('#78c2ad', '#f3969a', '#56cc9d', '#ffce67', '#ff7851'),
        'morph': ('#378dfc', '#a3a3a3', '#3fb795', '#f9b115', '#e35d6a'),
        'pulse': ('#593196', '#a991d4', '#13b955', '#efa31a', '#fc3939'),
        'sandstone': ('#325d88', '#8e8c84', '#93c54b', '#f47c3c', '#d9534f'),
        'simplex': ('#d9230f', '#777777', '#469408', '#d9831f', '#9b479f'),
        'solar': ('#b58900', '#073642', '#2aa198', '#cb4b16', '#dc322f'),
        'superhero': ('#df691a', '#4e5d6c', '#5cb85c', '#f0ad4e', '#d9534f'),
        'united': ('#e95420', '#aea79f', '#38b44a', '#efb73e', '#df382c'),
        'vapor': ('#a020f0', '#5c2d83', '#3cf281', '#ffd000', '#ea38a5'),
        'yeti': ('#008cba', '#adb5bd', '#43ac6a', '#e99002', '#f04124'),
        'cerulean': ('#2fa4e7', '#e9ecef', '#73a839', '#dd5600', '#c71c22'),
    }

    def _show_settings_category_help(self, category):
        descriptor = self._SETTINGS_CATEGORY_HELP.get(category)
        if not descriptor:
            return
        slug, default_title, default_body = descriptor
        title = self.tr(f'administration.v2.settings.help.{slug}.title', default=default_title)
        body = self.tr(f'administration.v2.settings.help.{slug}.body', default=default_body)
        self._show_admin_popup(title, body)

    def _build_settings_tab(self, frm):
        t = self.tr
        frm.rowconfigure(0, weight=1)
        frm.columnconfigure(0, weight=1)

        shell = ttk.Frame(frm, padding=CARD_PAD)
        shell.grid(row=0, column=0, sticky='nsew')
        shell.rowconfigure(1, weight=1)
        shell.columnconfigure(0, weight=0, minsize=220)
        shell.columnconfigure(1, weight=1, minsize=320)
        shell.columnconfigure(2, weight=0, minsize=420)

        settings_title_row = ttk.Frame(shell)
        settings_title_row.grid(row=0, column=0, columnspan=3, sticky='ew', pady=(0, 10))
        settings_title_row.grid_columnconfigure(0, weight=1)
        ttk.Label(
            settings_title_row,
            text=t('admin.settings.title', default='Settings Control Center'),
            style='Title.TLabel',
        ).grid(row=0, column=0, sticky='w')
        self.settings_tab_help_btn = create_help_button(
            settings_title_row,
            on_click=lambda: self._show_admin_tab_help_popup('settings'),
        )
        self.settings_tab_help_btn.grid(row=0, column=1, sticky='e', padx=(8, 0))

        themes = list(tb.Style().theme_names())
        font_families = sorted(set(tkfont.families(self)))

        self.settings_mode_var = tk.StringVar()
        self.settings_theme_var = tk.StringVar()
        self.settings_accent_var = tk.StringVar()
        self.settings_high_contrast_var = tk.BooleanVar()
        self.settings_font_family_var = tk.StringVar()
        self.settings_base_font_size_var = tk.IntVar()
        self.settings_heading_scale_var = tk.DoubleVar()
        self.settings_mono_font_var = tk.StringVar()
        self.settings_table_font_size_var = tk.IntVar()
        self.settings_table_header_font_size_var = tk.IntVar()
        self.settings_table_row_height_var = tk.IntVar()
        self.settings_table_alt_var = tk.BooleanVar()
        self.settings_gridlines_var = tk.BooleanVar()
        self.settings_density_var = tk.StringVar()
        self.settings_button_size_var = tk.StringVar()
        self.settings_icon_scale_var = tk.StringVar()
        self.settings_sidebar_width_var = tk.IntVar()
        self.settings_compact_sidebar_var = tk.BooleanVar()
        self.restore_last_page_var = tk.BooleanVar()
        self.restore_window_var = tk.BooleanVar()
        self.settings_status_var = tk.StringVar(
            value=t('administration.v2.settings.indicator.saved', default='Saved')
        )
        self.settings_saved_ui = clamp_ui_config(dict(self.ui_config))
        self.settings_pending_ui = dict(self.settings_saved_ui)

        # Friendly-label toggle and registry. Each entry is a tuple of
        # (label_var, friendly_key, friendly_default, advanced_key, advanced_default)
        # so a single helper can recompute every label when the toggle flips.
        self.settings_show_advanced_names_var = tk.BooleanVar(value=False)
        self._settings_label_specs = []

        # ============================================================
        # Left pane: search + categories
        # ============================================================
        left = ttk.Frame(shell, style='Card.TFrame', padding=10)
        left.grid(row=1, column=0, sticky='nsw', padx=(0, 10))

        # Search box (PART 8)
        search_row = ttk.Frame(left)
        search_row.pack(fill='x', pady=(0, 6))
        search_row.columnconfigure(0, weight=1)
        self.settings_search_var = tk.StringVar()
        self.settings_search_placeholder = t(
            'administration.v2.settings.search.placeholder',
            default='Search settings...',
        )
        self.settings_search_entry = ttk.Entry(
            search_row,
            textvariable=self.settings_search_var,
            foreground='gray',
        )
        self.settings_search_entry.insert(0, self.settings_search_placeholder)
        self.settings_search_entry.grid(row=0, column=0, sticky='ew')
        self.settings_search_entry.bind('<FocusIn>', self._on_settings_search_focus_in)
        self.settings_search_entry.bind('<FocusOut>', self._on_settings_search_focus_out)
        self.settings_search_entry.bind('<KeyRelease>', self._on_settings_search_changed)
        self.settings_search_clear_btn = ttk.Button(
            search_row,
            text='✕',
            width=2,
            command=self._clear_settings_search,
        )
        self.settings_search_clear_btn.grid(row=0, column=1, sticky='e', padx=(4, 0))

        ttk.Label(left, text=t('admin.settings.categories', default='Categories')).pack(anchor='w', pady=(0, 6))

        # PART 1: "Show advanced names" toggle at top of Categories list (default OFF).
        self.settings_show_advanced_chk = ttk.Checkbutton(
            left,
            text=t('administration.v2.settings.show_advanced_names', default='Show advanced names'),
            variable=self.settings_show_advanced_names_var,
            command=self._refresh_settings_friendly_labels,
        )
        self.settings_show_advanced_chk.pack(anchor='w', fill='x', pady=(0, 6))

        self.settings_category_var = tk.StringVar(value='Theme & Color')
        # Internal slug stays the same so existing logic (search, reset, etc.) continues to work.
        # Each tuple is (internal_slug, friendly_key, friendly_default, advanced_key, advanced_default).
        category_specs = [
            ('Theme & Color',
             'administration.v2.settings.category.look_and_feel', 'Look & Feel',
             'admin.settings.category.theme_and_color', 'Theme & Color'),
            ('Typography',
             'administration.v2.settings.category.text', 'Text',
             'admin.settings.category.typography', 'Typography'),
            ('Tables',
             'administration.v2.settings.category.lists_tables', 'Lists & Tables',
             'admin.settings.category.tables', 'Tables'),
            ('Layout',
             'administration.v2.settings.category.window_sidebar', 'Window & Sidebar',
             'admin.settings.category.layout', 'Layout'),
            ('Advanced',
             'administration.v2.settings.category.language_spacing', 'Language & Spacing',
             'admin.settings.category.advanced', 'Advanced'),
        ]
        self.settings_category_radios = {}
        self._settings_category_specs = category_specs
        for slug, fk, fd, ak, ad in category_specs:
            label_var = tk.StringVar()
            self._register_friendly_label(label_var, fk, fd, ak, ad)
            radio = ttk.Radiobutton(
                left,
                textvariable=label_var,
                value=slug,
                variable=self.settings_category_var,
                command=self._show_settings_category,
            )
            radio.pack(anchor='w', fill='x', pady=2)
            self.settings_category_radios[slug] = radio

        self.settings_search_hint_var = tk.StringVar(value='')
        self.settings_search_hint_label = ttk.Label(
            left,
            textvariable=self.settings_search_hint_var,
            style='Muted.TLabel',
            wraplength=200,
            justify='left',
        )
        self.settings_search_hint_label.pack(anchor='w', fill='x', pady=(6, 0))

        # ============================================================
        # Center pane: category content
        # ============================================================
        center = ttk.Frame(shell)
        center.grid(row=1, column=1, sticky='nsew', padx=(0, 10))
        center.rowconfigure(0, weight=1)
        center.columnconfigure(0, weight=1)
        self.settings_category_wrap = ScrollableFrame(center)
        self.settings_category_wrap.grid(row=0, column=0, sticky='nsew')

        # ============================================================
        # Right pane: live preview (PART 4: 420px min, no clipping)
        # ============================================================
        preview_panel = ttk.Frame(shell, style='Card.TFrame', padding=10, width=420)
        preview_panel.grid(row=1, column=2, sticky='nsew')
        preview_panel.grid_propagate(False)
        preview_panel.columnconfigure(0, weight=1)

        # Effective inner width for wrapping (420 minus 2x10 padding minus a small margin).
        preview_wrap = 380
        self._settings_preview_inner_width = preview_wrap

        self.settings_preview_title_var = tk.StringVar(value=t('admin.settings.preview.live', default='Live Preview'))
        self.settings_preview_status_var = tk.StringVar(value=t('admin.settings.preview.live_help', default='Changes update immediately in this preview area.'))
        ttk.Label(preview_panel, textvariable=self.settings_preview_title_var).grid(row=0, column=0, sticky='w')
        ttk.Label(preview_panel, textvariable=self.settings_preview_status_var, style='Muted.TLabel', wraplength=preview_wrap, justify='left').grid(row=1, column=0, sticky='w', pady=(0, 4))

        # PART 4: Sidebar width — label ABOVE the bar (not inside), then the bar on its own row.
        self.settings_preview_sidebar_label_var = tk.StringVar(value='')
        ttk.Label(
            preview_panel,
            textvariable=self.settings_preview_sidebar_label_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).grid(row=2, column=0, sticky='w', pady=(2, 2))
        sidebar_mock_wrap = ttk.Frame(preview_panel)
        sidebar_mock_wrap.grid(row=3, column=0, sticky='w', pady=(0, 4))
        self.settings_preview_sidebar_mock = tk.Frame(
            sidebar_mock_wrap, height=10, width=240, bd=1, relief='solid',
        )
        self.settings_preview_sidebar_mock.pack(side='left')
        # Mock sidebar items inside the bar (icons or icon+label depending on Hide-sidebar-labels)
        self.settings_preview_sidebar_items_var = tk.StringVar(value='')
        self.settings_preview_sidebar_items_label = ttk.Label(
            preview_panel,
            textvariable=self.settings_preview_sidebar_items_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
            wraplength=preview_wrap,
            justify='left',
        )
        self.settings_preview_sidebar_items_label.grid(row=4, column=0, sticky='w', pady=(0, 4))

        self.settings_preview_swatch = tk.Frame(preview_panel, height=24, bd=1, relief='solid')
        self.settings_preview_swatch.grid(row=5, column=0, sticky='ew', pady=(0, 4))
        self.settings_preview_heading_var = tk.StringVar(value=t('admin.settings.preview.heading', default='Preview Heading Text'))
        self.settings_preview_body_var = tk.StringVar(value=t('admin.settings.preview.body', default='Preview body text with current typography and spacing.'))
        self.settings_preview_heading_font = tkfont.Font(self, family='Segoe UI', size=12, weight='bold')
        self.settings_preview_body_font = tkfont.Font(self, family='Segoe UI', size=10)
        self.settings_preview_mono_font = tkfont.Font(self, family='Consolas', size=10)
        self.settings_preview_table_font = tkfont.Font(self, family='Segoe UI', size=10)
        self.settings_preview_table_header_font = tkfont.Font(self, family='Segoe UI', size=10, weight='bold')

        ttk.Label(preview_panel, textvariable=self.settings_preview_heading_var, font=self.settings_preview_heading_font, wraplength=preview_wrap, justify='left').grid(row=6, column=0, sticky='w', pady=(4, 0))
        ttk.Label(preview_panel, textvariable=self.settings_preview_body_var, font=self.settings_preview_body_font, wraplength=preview_wrap, justify='left').grid(row=7, column=0, sticky='w', pady=(2, 6))
        ttk.Label(preview_panel, text=t('admin.settings.preview.code', default='Sample code: render_pipeline()'), font=self.settings_preview_mono_font, wraplength=preview_wrap, justify='left').grid(row=8, column=0, sticky='w', pady=(0, 6))

        card = ttk.Frame(preview_panel, style='Card.TFrame', padding=8)
        card.grid(row=9, column=0, sticky='ew')
        ttk.Label(card, text=t('admin.settings.preview.sample_card', default='Sample Card')).pack(anchor='w')
        ttk.Label(card, text=t('admin.settings.preview.sample_body', default='Card body preview text.'), font=self.settings_preview_body_font, wraplength=preview_wrap - 16, justify='left').pack(anchor='w')

        # PART 4: width=0 (auto-fit), wrapped in a horizontal frame with proper spacing
        # so all 4 button labels (Enabled / Primary / Danger / Disabled) render fully.
        btn_row = ttk.Frame(preview_panel)
        btn_row.grid(row=10, column=0, sticky='w', pady=(8, 4))
        ttk.Button(
            btn_row,
            text=t('admin.settings.preview.btn_enabled', default='Enabled'),
            width=0,
            style='SettingsPreview.TButton',
        ).pack(side=tk.LEFT, padx=(0, 6))
        primary = tb.Button(
            btn_row,
            text=t('admin.settings.preview.btn_primary', default='Primary'),
            bootstyle='primary',
            width=0,
        )
        primary.pack(side=tk.LEFT, padx=(0, 6))
        self.settings_preview_primary_btn = primary
        danger = tb.Button(
            btn_row,
            text=t('admin.settings.preview.btn_danger', default='Danger'),
            bootstyle='danger',
            width=0,
        )
        danger.pack(side=tk.LEFT, padx=(0, 6))
        disabled = ttk.Button(
            btn_row,
            text=t('admin.settings.preview.btn_disabled', default='Disabled'),
            width=0,
            style='SettingsPreview.TButton',
        )
        disabled.pack(side=tk.LEFT)
        disabled.state(['disabled'])

        # PART 4: 3-row legend (Spacing / Button size / Icon size) — one line per item.
        self.settings_preview_spacing_var = tk.StringVar(value='')
        self.settings_preview_button_size_var = tk.StringVar(value='')
        self.settings_preview_icon_size_var = tk.StringVar(value='')
        legend_frame = ttk.Frame(preview_panel)
        legend_frame.grid(row=11, column=0, sticky='w', pady=(2, 6))
        ttk.Label(
            legend_frame,
            textvariable=self.settings_preview_spacing_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).grid(row=0, column=0, sticky='w')
        ttk.Label(
            legend_frame,
            textvariable=self.settings_preview_button_size_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).grid(row=1, column=0, sticky='w')
        ttk.Label(
            legend_frame,
            textvariable=self.settings_preview_icon_size_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).grid(row=2, column=0, sticky='w')

        self.settings_preview_grid_var = tk.StringVar(value=t('admin.settings.preview.grid.off', default='Gridlines: Off'))
        ttk.Label(preview_panel, textvariable=self.settings_preview_grid_var).grid(row=12, column=0, sticky='w', pady=(0, 4))

        self.settings_preview_tv = ttk.Treeview(preview_panel, columns=('a', 'b', 'c'), show='headings', style='SettingsPreview.Treeview', height=3)
        self.settings_preview_tv.heading('a', text=t('common.field.name', default='Name'))
        self.settings_preview_tv.heading('b', text=t('process.field.status', default='Status:').replace(':', ''))
        self.settings_preview_tv.heading('c', text=t('process.field.owner', default='Owner:').replace(':', ''))
        self.settings_preview_tv.column('a', width=120, anchor='w')
        self.settings_preview_tv.column('b', width=130, anchor='w')
        self.settings_preview_tv.column('c', width=120, anchor='w')
        self.settings_preview_tv.grid(row=13, column=0, sticky='ew')
        for row_data in [
            (t('admin.settings.preview.row1', default='Row 1'), t('status.draft', default='Draft'), 'Alice'),
            (t('admin.settings.preview.row2', default='Row 2'), t('status.under_review', default='Under Review'), 'Bob'),
            (t('admin.settings.preview.row3', default='Row 3'), t('status.published', default='Published'), 'Cara'),
        ]:
            self.settings_preview_tv.insert('', 'end', values=row_data)

        badge_row = ttk.Frame(preview_panel)
        badge_row.grid(row=14, column=0, sticky='w', pady=(6, 0))
        ttk.Label(badge_row, text=t('status.draft', default='Draft'), style='Secondary.TLabel').pack(side=tk.LEFT, padx=(0, 6))
        ttk.Label(badge_row, text=t('status.under_review', default='Under Review'), style='Warning.TLabel').pack(side=tk.LEFT, padx=(0, 6))
        ttk.Label(badge_row, text=t('status.published', default='Published'), style='Success.TLabel').pack(side=tk.LEFT)

        # ============================================================
        # Action bar
        # ============================================================
        action_bar = ttk.Frame(shell, style='Card.TFrame', padding=(10, 8))
        action_bar.grid(row=2, column=0, columnspan=3, sticky='ew', pady=(10, 0))
        self.settings_apply_btn = tb.Button(
            action_bar,
            text=t('admin.settings.action.apply', default='Apply'),
            command=self._apply_settings_from_controls,
            bootstyle='primary',
        )
        self.settings_apply_btn.pack(side=tk.LEFT, padx=(0, 8))
        self.settings_save_btn = tb.Button(
            action_bar,
            text=t('common.action.save', default='Save'),
            command=self._save_ui_settings,
            bootstyle='success',
        )
        self.settings_save_btn.pack(side=tk.LEFT, padx=(0, 8))

        # PART 7: Reset Category + overflow menu for Reset All
        reset_btn_wrap = ttk.Frame(action_bar)
        reset_btn_wrap.pack(side=tk.LEFT, padx=(0, 8))
        self.settings_reset_category_btn = tb.Button(
            reset_btn_wrap,
            text=t('administration.v2.settings.btn.reset_category', default='Reset Category'),
            command=self._reset_settings_category_from_controls,
            bootstyle='warning-outline',
        )
        self.settings_reset_category_btn.pack(side=tk.LEFT)
        self.settings_reset_overflow_btn = ttk.Button(
            reset_btn_wrap,
            text='⋯',
            width=2,
            command=self._show_settings_reset_overflow,
        )
        self.settings_reset_overflow_btn.pack(side=tk.LEFT, padx=(2, 0))

        self.settings_revert_btn = tb.Button(
            action_bar,
            text=t('admin.settings.action.revert', default='Revert'),
            command=self._revert_ui_changes,
            bootstyle='secondary',
        )
        self.settings_revert_btn.pack(side=tk.LEFT, padx=(0, 8))
        self.settings_status_label = ttk.Label(
            action_bar,
            textvariable=self.settings_status_var,
            style='Muted.TLabel',
        )
        self.settings_status_label.pack(side=tk.RIGHT)

        # Framework alignment footer (Settings) — text comes from localization key.
        ttk.Label(
            shell,
            text=t(
                'administration.v2.framework_note.settings',
                default=(
                    'Framework alignment: ISO 27001 §A.12.4 (Event logging) '
                    '— Settings changes are recorded in the Audit Log; '
                    'ISO 9001 §7.5.3 (Control of documented information). '
                    'Use the Live Preview to verify changes before saving.'
                ),
            ),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=3, column=0, columnspan=3, sticky='ew', pady=(8, 0))

        self.settings_category_pages = {}
        # Map (category, internal field name) → human label for search hints.
        # Each label includes both the friendly name AND the technical name in parens
        # so users can search either term and the search hint stays informative.
        def _both(friendly_key, friendly_default, advanced_key, advanced_default):
            friendly = t(friendly_key, default=friendly_default)
            advanced = t(advanced_key, default=advanced_default)
            if advanced and advanced != friendly:
                return f'{friendly} ({advanced})'
            return friendly

        self.settings_field_map = {
            'Theme & Color': {
                'mode': _both('administration.v2.settings.field.background', 'Background',
                              'admin.settings.field.mode', 'Mode'),
                'bootstrap_theme': _both('administration.v2.settings.field.style_preset', 'Style preset',
                                         'admin.settings.field.bootstrap_theme', 'Bootstrap Theme'),
                'theme': _both('administration.v2.settings.field.style_preset', 'Style preset',
                               'admin.settings.field.bootstrap_theme', 'Bootstrap Theme'),
                'accent': _both('administration.v2.settings.field.highlight_color', 'Highlight color',
                                'admin.settings.field.accent', 'Accent'),
                'high_contrast': _both('administration.v2.settings.field.stronger_contrast',
                                       'Stronger contrast for accessibility',
                                       'admin.settings.field.high_contrast', 'High contrast'),
            },
            'Typography': {
                'font_family': _both('administration.v2.settings.field.font', 'Font',
                                     'admin.settings.field.font_family', 'Font family'),
                'base_font_size': _both('administration.v2.settings.field.text_size', 'Text size',
                                        'admin.settings.field.base_font_size', 'Base font size'),
                'heading_scale': _both('administration.v2.settings.field.heading_size', 'Heading size',
                                       'admin.settings.field.heading_scale', 'Heading scale'),
                'monospace_font': _both('administration.v2.settings.field.code_font', 'Code & data font',
                                        'admin.settings.field.monospace_font', 'Monospace font'),
            },
            'Tables': {
                'table_font_size': _both('administration.v2.settings.field.row_text_size', 'Row text size',
                                         'admin.settings.field.table_font_size', 'Table font size'),
                'header_font_size': _both('administration.v2.settings.field.column_heading_size',
                                          'Column heading size',
                                          'admin.settings.field.header_font_size', 'Header font size'),
                'row_height': _both('administration.v2.settings.field.row_spacing', 'Row spacing',
                                    'admin.settings.field.row_height', 'Row height'),
                'alternate_rows': _both('administration.v2.settings.field.stripe_rows',
                                        'Stripe rows for easier reading',
                                        'admin.settings.field.alternate_rows', 'Alternate row shading'),
                'gridlines': _both('administration.v2.settings.field.show_borders', 'Show cell borders',
                                   'admin.settings.field.gridlines', 'Gridlines'),
            },
            'Layout': {
                'sidebar_width': t('admin.settings.field.sidebar_width', default='Sidebar width'),
                'compact_sidebar': _both('administration.v2.settings.field.hide_sidebar_labels',
                                         'Hide sidebar labels (icons only)',
                                         'admin.settings.field.compact_sidebar', 'Compact sidebar'),
                'restore_last_page': _both('administration.v2.settings.field.reopen_last_page',
                                           'Reopen the last page when I start the app',
                                           'admin.settings.field.restore_last_page',
                                           'Restore last page on startup'),
                'restore_window': _both('administration.v2.settings.field.remember_window',
                                        'Remember window size and position',
                                        'admin.settings.field.restore_window',
                                        'Restore last window size/position'),
            },
            'Advanced': {
                'language': _both('administration.v2.settings.field.language', 'Language',
                                  'settings.advanced.language_label', 'UI Language'),
                'density': _both('administration.v2.settings.field.spacing', 'Spacing',
                                 'admin.settings.field.density', 'Density'),
                'button_size': t('administration.v2.settings.field.button_size', default='Button size'),
                'icon_scale': _both('administration.v2.settings.field.icon_size', 'Icon size',
                                    'admin.settings.field.icon_scale', 'Icon scale'),
            },
        }

        def _new_category_page(name):
            page = ttk.Frame(self.settings_category_wrap.content, padding=8)
            page.columnconfigure(1, weight=1)
            self.settings_category_pages[name] = page
            return page

        def _category_heading(parent, name, friendly_key, friendly_default, advanced_key=None, advanced_default=None):
            heading_row = ttk.Frame(parent)
            heading_row.grid(row=0, column=0, columnspan=3, sticky='ew', pady=(0, 10))
            heading_row.grid_columnconfigure(0, weight=1)
            heading_var = tk.StringVar()
            self._register_friendly_label(heading_var, friendly_key, friendly_default, advanced_key, advanced_default)
            ttk.Label(
                heading_row,
                textvariable=heading_var,
                style='Title.TLabel',
            ).grid(row=0, column=0, sticky='w')
            help_btn = create_help_button(
                heading_row,
                on_click=lambda n=name: self._show_settings_category_help(n),
            )
            help_btn.grid(row=0, column=1, sticky='e', padx=(8, 0))
            return heading_row

        def _field_label(parent, friendly_key, friendly_default, advanced_key=None, advanced_default=None):
            """Return a label widget with reactive friendly/advanced text."""
            var = tk.StringVar()
            self._register_friendly_label(var, friendly_key, friendly_default, advanced_key, advanced_default)
            return ttk.Label(parent, textvariable=var)

        def _sub_label(parent, key, default):
            """Return a small muted sub-label widget."""
            return ttk.Label(
                parent,
                text=t(key, default=default),
                style='Muted.TLabel',
                font=('Segoe UI', 8),
                wraplength=320,
                justify='left',
            )

        def _inline_help(parent, popup_slug):
            """Return a small ⓘ button that opens an inline-help popup."""
            btn = ttk.Button(
                parent,
                text='ⓘ',
                width=2,
                command=lambda s=popup_slug: self._show_settings_inline_help(s),
            )
            return btn

        # ----- Look & Feel (formerly Theme & Color) -----
        theme_page = _new_category_page('Theme & Color')
        theme_page.columnconfigure(2, weight=0)
        _category_heading(
            theme_page, 'Theme & Color',
            'administration.v2.settings.category.look_and_feel', 'Look & Feel',
            'admin.settings.category.theme_and_color', 'Theme & Color',
        )
        # Background (Light/Dark)
        _field_label(
            theme_page,
            'administration.v2.settings.field.background', 'Background',
            'admin.settings.field.mode', 'Mode',
        ).grid(row=1, column=0, sticky='w', pady=4)
        mode_row = ttk.Frame(theme_page)
        mode_row.grid(row=1, column=1, sticky='w', pady=4)
        ttk.Radiobutton(mode_row, text=t('admin.settings.mode.light', default='Light'), value='light', variable=self.settings_mode_var, command=self._on_settings_mode_changed).pack(side=tk.LEFT)
        ttk.Radiobutton(mode_row, text=t('admin.settings.mode.dark', default='Dark'), value='dark', variable=self.settings_mode_var, command=self._on_settings_mode_changed).pack(side=tk.LEFT, padx=(12, 0))

        # Style preset (formerly Bootstrap Theme) — with sub-label and inline help.
        style_label_row = ttk.Frame(theme_page)
        style_label_row.grid(row=2, column=0, sticky='w', pady=4)
        _field_label(
            style_label_row,
            'administration.v2.settings.field.style_preset', 'Style preset',
            'admin.settings.field.bootstrap_theme', 'Bootstrap Theme',
        ).pack(side=tk.LEFT)
        _inline_help(style_label_row, 'style_preset').pack(side=tk.LEFT, padx=(4, 0))
        allowed = list(themes)
        self.settings_theme_cb = ttk.Combobox(theme_page, textvariable=self.settings_theme_var, values=allowed, state='readonly', width=28)
        self.settings_theme_cb.grid(row=2, column=1, sticky='w', pady=4)
        _sub_label(
            theme_page,
            'administration.v2.settings.field.style_preset_sub',
            'Pre-designed color palettes for the whole app',
        ).grid(row=3, column=1, sticky='w', pady=(0, 2))
        # Swatch row showing selected theme's palette colors.
        self.settings_theme_swatch_frame = ttk.Frame(theme_page)
        self.settings_theme_swatch_frame.grid(row=4, column=1, sticky='w', pady=(0, 4))
        self.settings_theme_swatches = []
        for _ in range(5):
            sq = tk.Frame(self.settings_theme_swatch_frame, width=18, height=18, bd=1, relief='solid')
            sq.pack(side='left', padx=(0, 4))
            sq.pack_propagate(False)
            self.settings_theme_swatches.append(sq)
        self.settings_theme_swatch_caption_var = tk.StringVar(value='')
        ttk.Label(
            self.settings_theme_swatch_frame,
            textvariable=self.settings_theme_swatch_caption_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).pack(side='left', padx=(6, 0))

        # PART 2: Highlight color — preset palette + Custom..., NOT a hex text field.
        highlight_label_row = ttk.Frame(theme_page)
        highlight_label_row.grid(row=5, column=0, sticky='nw', pady=4)
        _field_label(
            highlight_label_row,
            'administration.v2.settings.field.highlight_color', 'Highlight color',
            'admin.settings.field.accent', 'Accent',
        ).pack(side=tk.LEFT)
        _inline_help(highlight_label_row, 'highlight_color').pack(side=tk.LEFT, padx=(4, 0))
        accent_row = ttk.Frame(theme_page)
        accent_row.grid(row=5, column=1, sticky='w', pady=4)
        # Preset color swatches
        self._settings_accent_preset_buttons = []
        preset_colors = [
            ('#0d6efd', 'blue'),
            ('#28a745', 'green'),
            ('#dc3545', 'red'),
            ('#fd7e14', 'amber'),
            ('#6f42c1', 'purple'),
            ('#20c997', 'teal'),
            ('#d63384', 'pink'),
            ('#6c757d', 'gray'),
        ]
        preset_label = ttk.Label(
            accent_row,
            text=t('administration.v2.settings.color_picker.preset_label', default='Preset colors') + ':',
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        )
        preset_label.grid(row=0, column=0, columnspan=8, sticky='w')
        for idx, (color_hex, _name) in enumerate(preset_colors):
            # Use a Frame so the swatch's bg is fully visible. The theme swatches
            # above use the same configure(bg=...) approach for reliable rendering.
            sw = tk.Frame(
                accent_row,
                width=22,
                height=22,
                bd=1,
                relief='solid',
                cursor='hand2',
            )
            sw.grid(row=1, column=idx, sticky='w', padx=(0 if idx == 0 else 3, 0), pady=(2, 2))
            sw.pack_propagate(False)
            try:
                sw.configure(bg=color_hex, highlightbackground=color_hex)
            except tk.TclError:
                pass
            sw.bind('<Button-1>', lambda _e, c=color_hex: self._apply_accent_preset(c))
            self._settings_accent_preset_buttons.append(sw)
        # Place Custom... button on its own row so it isn't clipped when the
        # center column is narrow.
        custom_btn = ttk.Button(
            accent_row,
            text=t('administration.v2.settings.color_picker.custom', default='Custom...'),
            command=self._pick_accent_color,
        )
        custom_btn.grid(row=2, column=0, columnspan=len(preset_colors), sticky='w', pady=(4, 2))
        # Current color swatch + hex
        current_row = ttk.Frame(theme_page)
        current_row.grid(row=6, column=1, sticky='w', pady=(2, 2))
        ttk.Label(
            current_row,
            text=t('administration.v2.settings.color_picker.current', default='Current:'),
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).pack(side=tk.LEFT)
        self.settings_accent_current_swatch = tk.Frame(
            current_row, width=20, height=14, bd=1, relief='solid', bg='#0d6efd',
        )
        self.settings_accent_current_swatch.pack(side=tk.LEFT, padx=(4, 4))
        self.settings_accent_current_swatch.pack_propagate(False)
        self.settings_accent_current_hex_var = tk.StringVar(value='#0d6efd')
        ttk.Label(
            current_row,
            textvariable=self.settings_accent_current_hex_var,
            style='Muted.TLabel',
            font=('Segoe UI', 8),
        ).pack(side=tk.LEFT)
        # Refresh swatch when accent var changes.
        self.settings_accent_var.trace_add('write', lambda *_a: self._refresh_settings_accent_swatch())

        # Stronger contrast for accessibility (formerly High contrast)
        contrast_row = ttk.Frame(theme_page)
        contrast_row.grid(row=7, column=0, columnspan=2, sticky='w', pady=4)
        contrast_chk_var = tk.StringVar()
        self._register_friendly_label(
            contrast_chk_var,
            'administration.v2.settings.field.stronger_contrast',
            'Stronger contrast for accessibility',
            'admin.settings.field.high_contrast', 'High contrast',
        )
        ttk.Checkbutton(
            contrast_row,
            textvariable=contrast_chk_var,
            variable=self.settings_high_contrast_var,
        ).pack(side=tk.LEFT)
        _inline_help(contrast_row, 'stronger_contrast').pack(side=tk.LEFT, padx=(4, 0))
        _sub_label(
            theme_page,
            'administration.v2.settings.field.stronger_contrast_sub',
            'Boost text and border visibility for users with low vision',
        ).grid(row=8, column=0, columnspan=2, sticky='w', pady=(0, 4))

        # ----- Text (formerly Typography) -----
        type_page = _new_category_page('Typography')
        _category_heading(
            type_page, 'Typography',
            'administration.v2.settings.category.text', 'Text',
            'admin.settings.category.typography', 'Typography',
        )
        _field_label(
            type_page,
            'administration.v2.settings.field.font', 'Font',
            'admin.settings.field.font_family', 'Font family',
        ).grid(row=1, column=0, sticky='w', pady=4)
        ttk.Combobox(type_page, textvariable=self.settings_font_family_var, values=font_families, width=28).grid(row=1, column=1, sticky='w', pady=4)
        _field_label(
            type_page,
            'administration.v2.settings.field.text_size', 'Text size',
            'admin.settings.field.base_font_size', 'Base font size',
        ).grid(row=2, column=0, sticky='w', pady=4)
        ttk.Scale(type_page, from_=9, to=18, orient='horizontal', variable=self.settings_base_font_size_var).grid(row=2, column=1, sticky='ew', pady=4)
        self.settings_base_font_value_var = tk.StringVar(value='')
        ttk.Label(type_page, textvariable=self.settings_base_font_value_var, style='Muted.TLabel', width=8, anchor='w').grid(row=2, column=2, sticky='w', padx=(8, 0), pady=4)

        # Heading size: friendly Subtle / Standard / Bold options mapped internally to 1.10/1.15/1.30.
        heading_label_row = ttk.Frame(type_page)
        heading_label_row.grid(row=3, column=0, sticky='w', pady=4)
        _field_label(
            heading_label_row,
            'administration.v2.settings.field.heading_size', 'Heading size',
            'admin.settings.field.heading_scale', 'Heading scale',
        ).pack(side=tk.LEFT)
        _inline_help(heading_label_row, 'heading_size').pack(side=tk.LEFT, padx=(4, 0))
        # Build label-to-value map. Internal storage stays a float in heading_scale_var.
        heading_specs = [
            (t('administration.v2.settings.option.subtle', default='Subtle'), 1.10),
            (t('administration.v2.settings.option.standard', default='Standard'), 1.15),
            (t('administration.v2.settings.option.bold', default='Bold'), 1.30),
        ]
        self._settings_heading_label_to_value = {label: val for label, val in heading_specs}
        self._settings_heading_value_to_label = {val: label for label, val in heading_specs}
        self.settings_heading_display_var = tk.StringVar()
        heading_cb = ttk.Combobox(
            type_page,
            textvariable=self.settings_heading_display_var,
            values=[label for label, _ in heading_specs],
            state='readonly',
            width=28,
        )
        heading_cb.grid(row=3, column=1, sticky='w', pady=4)
        heading_cb.bind('<<ComboboxSelected>>', self._on_settings_heading_size_selected)
        self.settings_heading_cb = heading_cb

        # Code & data font (formerly Monospace font) — with sub-label.
        _field_label(
            type_page,
            'administration.v2.settings.field.code_font', 'Code & data font',
            'admin.settings.field.monospace_font', 'Monospace font',
        ).grid(row=4, column=0, sticky='w', pady=4)
        ttk.Combobox(type_page, textvariable=self.settings_mono_font_var, values=font_families, width=28).grid(row=4, column=1, sticky='w', pady=4)
        _sub_label(
            type_page,
            'administration.v2.settings.field.code_font_sub',
            'Used for technical content like the Audit Log details',
        ).grid(row=5, column=1, sticky='w', pady=(0, 4))

        # ----- Lists & Tables (formerly Tables) -----
        tables_page = _new_category_page('Tables')
        _category_heading(
            tables_page, 'Tables',
            'administration.v2.settings.category.lists_tables', 'Lists & Tables',
            'admin.settings.category.tables', 'Tables',
        )
        _field_label(
            tables_page,
            'administration.v2.settings.field.row_text_size', 'Row text size',
            'admin.settings.field.table_font_size', 'Table font size',
        ).grid(row=1, column=0, sticky='w', pady=4)
        ttk.Scale(tables_page, from_=8, to=18, orient='horizontal', variable=self.settings_table_font_size_var).grid(row=1, column=1, sticky='ew', pady=4)
        self.settings_table_font_value_var = tk.StringVar(value='')
        ttk.Label(tables_page, textvariable=self.settings_table_font_value_var, style='Muted.TLabel', width=8, anchor='w').grid(row=1, column=2, sticky='w', padx=(8, 0), pady=4)

        _field_label(
            tables_page,
            'administration.v2.settings.field.column_heading_size', 'Column heading size',
            'admin.settings.field.header_font_size', 'Header font size',
        ).grid(row=2, column=0, sticky='w', pady=4)
        ttk.Scale(tables_page, from_=8, to=20, orient='horizontal', variable=self.settings_table_header_font_size_var).grid(row=2, column=1, sticky='ew', pady=4)
        self.settings_table_header_font_value_var = tk.StringVar(value='')
        ttk.Label(tables_page, textvariable=self.settings_table_header_font_value_var, style='Muted.TLabel', width=8, anchor='w').grid(row=2, column=2, sticky='w', padx=(8, 0), pady=4)

        _field_label(
            tables_page,
            'administration.v2.settings.field.row_spacing', 'Row spacing',
            'admin.settings.field.row_height', 'Row height',
        ).grid(row=3, column=0, sticky='w', pady=4)
        ttk.Scale(tables_page, from_=20, to=60, orient='horizontal', variable=self.settings_table_row_height_var).grid(row=3, column=1, sticky='ew', pady=4)
        self.settings_table_row_height_value_var = tk.StringVar(value='')
        ttk.Label(tables_page, textvariable=self.settings_table_row_height_value_var, style='Muted.TLabel', width=8, anchor='w').grid(row=3, column=2, sticky='w', padx=(8, 0), pady=4)

        stripe_var = tk.StringVar()
        self._register_friendly_label(
            stripe_var,
            'administration.v2.settings.field.stripe_rows',
            'Stripe rows for easier reading',
            'admin.settings.field.alternate_rows', 'Alternate row shading',
        )
        ttk.Checkbutton(tables_page, textvariable=stripe_var, variable=self.settings_table_alt_var).grid(row=4, column=0, columnspan=2, sticky='w', pady=4)

        borders_var = tk.StringVar()
        self._register_friendly_label(
            borders_var,
            'administration.v2.settings.field.show_borders',
            'Show cell borders',
            'admin.settings.field.gridlines', 'Gridlines',
        )
        ttk.Checkbutton(tables_page, textvariable=borders_var, variable=self.settings_gridlines_var).grid(row=5, column=0, columnspan=2, sticky='w', pady=4)

        # ----- Window & Sidebar (formerly Layout) -----
        layout_page = _new_category_page('Layout')
        _category_heading(
            layout_page, 'Layout',
            'administration.v2.settings.category.window_sidebar', 'Window & Sidebar',
            'admin.settings.category.layout', 'Layout',
        )
        ttk.Label(layout_page, text=t('admin.settings.field.sidebar_width', default='Sidebar width')).grid(row=1, column=0, sticky='w', pady=4)
        ttk.Scale(layout_page, from_=180, to=320, orient='horizontal', variable=self.settings_sidebar_width_var).grid(row=1, column=1, sticky='ew', pady=4)
        self.settings_sidebar_width_value_var = tk.StringVar(value='')
        ttk.Label(layout_page, textvariable=self.settings_sidebar_width_value_var, style='Muted.TLabel', width=8, anchor='w').grid(row=1, column=2, sticky='w', padx=(8, 0), pady=4)

        compact_var = tk.StringVar()
        self._register_friendly_label(
            compact_var,
            'administration.v2.settings.field.hide_sidebar_labels',
            'Hide sidebar labels (icons only)',
            'admin.settings.field.compact_sidebar', 'Compact sidebar',
        )
        ttk.Checkbutton(layout_page, textvariable=compact_var, variable=self.settings_compact_sidebar_var).grid(row=2, column=0, columnspan=2, sticky='w', pady=4)

        reopen_var = tk.StringVar()
        self._register_friendly_label(
            reopen_var,
            'administration.v2.settings.field.reopen_last_page',
            'Reopen the last page when I start the app',
            'admin.settings.field.restore_last_page', 'Restore last page on startup',
        )
        ttk.Checkbutton(layout_page, textvariable=reopen_var, variable=self.restore_last_page_var).grid(row=3, column=0, columnspan=2, sticky='w', pady=4)

        remember_var = tk.StringVar()
        self._register_friendly_label(
            remember_var,
            'administration.v2.settings.field.remember_window',
            'Remember window size and position',
            'admin.settings.field.restore_window', 'Restore last window size/position',
        )
        ttk.Checkbutton(layout_page, textvariable=remember_var, variable=self.restore_window_var).grid(row=4, column=0, columnspan=2, sticky='w', pady=4)

        # ----- Language & Spacing (formerly Advanced) -----
        advanced_page = _new_category_page('Advanced')
        _category_heading(
            advanced_page, 'Advanced',
            'administration.v2.settings.category.language_spacing', 'Language & Spacing',
            'admin.settings.category.advanced', 'Advanced',
        )
        self.settings_language_section_var = tk.StringVar()
        self.settings_language_label_var = tk.StringVar()
        self.settings_language_help_var = tk.StringVar()
        ttk.Label(advanced_page, textvariable=self.settings_language_section_var, style='Title.TLabel').grid(row=1, column=0, columnspan=2, sticky='w', pady=(2, 4))
        ttk.Label(advanced_page, textvariable=self.settings_language_label_var).grid(row=2, column=0, sticky='w', pady=4)
        self.settings_language_var = tk.StringVar()
        self.settings_language_cb = ttk.Combobox(advanced_page, textvariable=self.settings_language_var, state='readonly', width=28)
        self.settings_language_cb.grid(row=2, column=1, sticky='w', pady=4)
        ttk.Label(advanced_page, textvariable=self.settings_language_help_var, style='Muted.TLabel').grid(row=3, column=0, columnspan=2, sticky='w', pady=(2, 8))
        ttk.Separator(advanced_page, orient='horizontal').grid(row=4, column=0, columnspan=2, sticky='ew', pady=(0, 8))

        # PART 1: Spacing → Tight / Standard / Spacious (mapped to compact/normal/comfortable internally).
        # Button size → Small / Standard / Large. Icon size → Small / Standard / Large.
        density_label_to_code = {
            t('administration.v2.settings.option.tight', default='Tight'): 'compact',
            t('administration.v2.settings.option.standard', default='Standard'): 'normal',
            t('administration.v2.settings.option.spacious', default='Spacious'): 'comfortable',
        }
        button_label_to_code = {
            t('administration.v2.settings.option.small', default='Small'): 'small',
            t('administration.v2.settings.option.standard', default='Standard'): 'normal',
            t('administration.v2.settings.option.large', default='Large'): 'large',
        }
        icon_label_to_code = dict(button_label_to_code)
        self._settings_density_label_to_code = density_label_to_code
        self._settings_button_label_to_code = button_label_to_code
        self._settings_icon_label_to_code = icon_label_to_code

        # Spacing (formerly Density)
        spacing_label_row = ttk.Frame(advanced_page)
        spacing_label_row.grid(row=5, column=0, sticky='w', pady=4)
        _field_label(
            spacing_label_row,
            'administration.v2.settings.field.spacing', 'Spacing',
            'admin.settings.field.density', 'Density',
        ).pack(side=tk.LEFT)
        _inline_help(spacing_label_row, 'spacing').pack(side=tk.LEFT, padx=(4, 0))
        self.settings_density_display_var = tk.StringVar()
        density_cb = ttk.Combobox(
            advanced_page,
            textvariable=self.settings_density_display_var,
            values=list(density_label_to_code.keys()),
            state='readonly',
            width=28,
        )
        density_cb.grid(row=5, column=1, sticky='w', pady=4)
        density_cb.bind('<<ComboboxSelected>>', self._on_settings_density_selected)

        # Button size
        _field_label(
            advanced_page,
            'administration.v2.settings.field.button_size', 'Button size',
        ).grid(row=6, column=0, sticky='w', pady=4)
        self.settings_button_size_display_var = tk.StringVar()
        button_cb = ttk.Combobox(
            advanced_page,
            textvariable=self.settings_button_size_display_var,
            values=list(button_label_to_code.keys()),
            state='readonly',
            width=28,
        )
        button_cb.grid(row=6, column=1, sticky='w', pady=4)
        button_cb.bind('<<ComboboxSelected>>', self._on_settings_button_size_selected)

        # Icon size (formerly Icon scale)
        _field_label(
            advanced_page,
            'administration.v2.settings.field.icon_size', 'Icon size',
            'admin.settings.field.icon_scale', 'Icon scale',
        ).grid(row=7, column=0, sticky='w', pady=4)
        self.settings_icon_scale_display_var = tk.StringVar()
        icon_cb = ttk.Combobox(
            advanced_page,
            textvariable=self.settings_icon_scale_display_var,
            values=list(icon_label_to_code.keys()),
            state='readonly',
            width=28,
        )
        icon_cb.grid(row=7, column=1, sticky='w', pady=4)
        icon_cb.bind('<<ComboboxSelected>>', self._on_settings_icon_scale_selected)

        self.settings_language_cb.bind('<<ComboboxSelected>>', self._on_settings_language_selected)
        self._refresh_settings_language_controls()

        # PART 2: bind value-label updates to slider variables.
        unit_px = t('administration.v2.settings.unit.px', default='px')
        for var, target_var, formatter in (
            (self.settings_base_font_size_var, self.settings_base_font_value_var, lambda v: f'{int(round(float(v)))} {unit_px}'),
            (self.settings_table_font_size_var, self.settings_table_font_value_var, lambda v: f'{int(round(float(v)))} {unit_px}'),
            (self.settings_table_header_font_size_var, self.settings_table_header_font_value_var, lambda v: f'{int(round(float(v)))} {unit_px}'),
            (self.settings_table_row_height_var, self.settings_table_row_height_value_var, lambda v: f'{int(round(float(v)))} {unit_px}'),
            (self.settings_sidebar_width_var, self.settings_sidebar_width_value_var, lambda v: f'{int(round(float(v)))} {unit_px}'),
        ):
            def _update(*_args, _v=var, _t=target_var, _f=formatter):
                try:
                    _t.set(_f(_v.get()))
                except (tk.TclError, ValueError):
                    _t.set('')
            var.trace_add('write', _update)

        # Update theme swatches when theme changes.
        self.settings_theme_var.trace_add('write', lambda *_a: self._update_settings_theme_swatches())

        # Keep heading-size friendly display in sync with the float heading_scale_var.
        self.settings_heading_scale_var.trace_add('write', lambda *_a: self._sync_heading_size_display())

        self._suspend_settings_traces = False
        self._bind_settings_traces()
        self.ui_config = dict(self.settings_saved_ui)
        self._populate_settings_controls()
        self._show_settings_category()
        self._sync_pending_settings()
        self._update_settings_theme_swatches()
        self._refresh_settings_accent_swatch()
        self._sync_heading_size_display()
        self._refresh_settings_friendly_labels()
        self._update_settings_dirty_state()

    # ============================================================
    # Settings — search, dropdowns, swatches, reset overflow
    # ============================================================

    def _on_settings_search_focus_in(self, _event=None):
        if not hasattr(self, 'settings_search_entry'):
            return
        if self.settings_search_var.get() == self.settings_search_placeholder:
            self.settings_search_entry.delete(0, 'end')
            self.settings_search_entry.configure(foreground='')

    def _on_settings_search_focus_out(self, _event=None):
        if not hasattr(self, 'settings_search_entry'):
            return
        if not self.settings_search_var.get().strip():
            self.settings_search_entry.delete(0, 'end')
            self.settings_search_entry.insert(0, self.settings_search_placeholder)
            self.settings_search_entry.configure(foreground='gray')

    def _on_settings_search_changed(self, _event=None):
        if not hasattr(self, 'settings_search_var'):
            return
        raw = self.settings_search_var.get()
        if raw == self.settings_search_placeholder:
            return
        self._apply_settings_search(raw)

    def _clear_settings_search(self):
        if not hasattr(self, 'settings_search_entry'):
            return
        self.settings_search_entry.delete(0, 'end')
        self.settings_search_entry.insert(0, self.settings_search_placeholder)
        self.settings_search_entry.configure(foreground='gray')
        self._apply_settings_search('')

    def _apply_settings_search(self, query):
        if not hasattr(self, 'settings_category_radios'):
            return
        query = (query or '').strip().lower()
        if not query:
            for radio in self.settings_category_radios.values():
                radio.pack(anchor='w', fill='x', pady=2)
            self.settings_search_hint_var.set('')
            return
        match_categories = []
        first_match_field = None
        for category, fields in self.settings_field_map.items():
            cat_match = query in category.lower()
            field_match = None
            for _, label in fields.items():
                if query in str(label).lower():
                    field_match = label
                    break
            if cat_match or field_match:
                match_categories.append(category)
                if first_match_field is None:
                    first_match_field = (category, field_match or category)
        for cat, radio in self.settings_category_radios.items():
            if cat in match_categories:
                radio.pack(anchor='w', fill='x', pady=2)
            else:
                radio.pack_forget()
        current = self.settings_category_var.get()
        if first_match_field and current not in match_categories:
            cat, field_label = first_match_field
            hint = self.tr(
                'administration.v2.settings.search.found_in',
                default='Found in: {category} ({field})',
                category=self.tr(
                    f'admin.settings.category.{cat.lower().replace(" ", "_").replace("&", "and")}',
                    default=cat,
                ),
                field=field_label,
            )
            self.settings_search_hint_var.set(hint)
        elif first_match_field:
            cat, field_label = first_match_field
            hint = self.tr(
                'administration.v2.settings.search.found_in',
                default='Found in: {category} ({field})',
                category=self.tr(
                    f'admin.settings.category.{cat.lower().replace(" ", "_").replace("&", "and")}',
                    default=cat,
                ),
                field=field_label,
            )
            self.settings_search_hint_var.set(hint)
        else:
            self.settings_search_hint_var.set('')

    def _on_settings_density_selected(self, _event=None):
        label = self.settings_density_display_var.get()
        code = self._settings_density_label_to_code.get(label)
        if code:
            self.settings_density_var.set(code)

    def _on_settings_button_size_selected(self, _event=None):
        label = self.settings_button_size_display_var.get()
        code = self._settings_button_label_to_code.get(label)
        if code:
            self.settings_button_size_var.set(code)

    def _on_settings_icon_scale_selected(self, _event=None):
        label = self.settings_icon_scale_display_var.get()
        code = self._settings_icon_label_to_code.get(label)
        if code:
            self.settings_icon_scale_var.set(code)

    def _update_settings_theme_swatches(self):
        if not hasattr(self, 'settings_theme_swatches'):
            return
        theme_name = self.settings_theme_var.get()
        palette = self._SETTINGS_THEME_PALETTES.get(
            theme_name,
            ('#888888', '#bbbbbb', '#28a745', '#ffc107', '#dc3545'),
        )
        for sq, color in zip(self.settings_theme_swatches, palette):
            try:
                sq.configure(bg=color, highlightbackground=color)
            except tk.TclError:
                pass
        if hasattr(self, 'settings_theme_swatch_caption_var'):
            self.settings_theme_swatch_caption_var.set(theme_name or '')

    # ------------------------------------------------------------------
    # PART 1: friendly-label helpers
    # ------------------------------------------------------------------
    def _register_friendly_label(self, label_var, friendly_key, friendly_default,
                                 advanced_key=None, advanced_default=None):
        """Register a StringVar so the 'Show advanced names' toggle can refresh it."""
        if not hasattr(self, '_settings_label_specs'):
            self._settings_label_specs = []
        self._settings_label_specs.append(
            (label_var, friendly_key, friendly_default, advanced_key, advanced_default)
        )
        label_var.set(self._compute_friendly_label(
            friendly_key, friendly_default, advanced_key, advanced_default,
        ))

    def _compute_friendly_label(self, friendly_key, friendly_default,
                                advanced_key=None, advanced_default=None):
        friendly = self.tr(friendly_key, default=friendly_default)
        show_adv = bool(getattr(self, 'settings_show_advanced_names_var', None)
                        and self.settings_show_advanced_names_var.get())
        if show_adv and advanced_key:
            advanced = self.tr(advanced_key, default=advanced_default or '')
            if advanced and advanced != friendly:
                return f'{friendly} ({advanced})'
        return friendly

    def _refresh_settings_friendly_labels(self):
        """Recompute every registered friendly-label StringVar."""
        for spec in getattr(self, '_settings_label_specs', []):
            label_var, friendly_key, friendly_default, advanced_key, advanced_default = spec
            try:
                label_var.set(self._compute_friendly_label(
                    friendly_key, friendly_default, advanced_key, advanced_default,
                ))
            except tk.TclError:
                pass

    # ------------------------------------------------------------------
    # PART 2: color picker helpers
    # ------------------------------------------------------------------
    def _apply_accent_preset(self, color_hex):
        """Apply one of the preset accent colors."""
        if not hasattr(self, 'settings_accent_var'):
            return
        self.settings_accent_var.set(color_hex)

    def _pick_accent_color(self):
        """Open a system color chooser; if a color is picked, set the accent var."""
        if not hasattr(self, 'settings_accent_var'):
            return
        try:
            initial = self.settings_accent_var.get() or '#0d6efd'
        except tk.TclError:
            initial = '#0d6efd'
        try:
            result = colorchooser.askcolor(initialcolor=initial, parent=self.winfo_toplevel())
        except tk.TclError:
            return
        if not result or not result[1]:
            return
        chosen_hex = str(result[1])
        self.settings_accent_var.set(chosen_hex)

    def _refresh_settings_accent_swatch(self):
        """Update the 'Current:' swatch + hex label to reflect settings_accent_var."""
        if not hasattr(self, 'settings_accent_current_swatch'):
            return
        try:
            value = self.settings_accent_var.get() or ''
        except tk.TclError:
            value = ''
        value = str(value).strip() or '#0d6efd'
        try:
            self.settings_accent_current_swatch.configure(bg=value)
        except tk.TclError:
            try:
                self.settings_accent_current_swatch.configure(bg='#0d6efd')
            except tk.TclError:
                pass
        if hasattr(self, 'settings_accent_current_hex_var'):
            self.settings_accent_current_hex_var.set(value)

    # ------------------------------------------------------------------
    # PART 1: Heading size friendly options (Subtle/Standard/Bold)
    # ------------------------------------------------------------------
    def _on_settings_heading_size_selected(self, _event=None):
        if not hasattr(self, '_settings_heading_label_to_value'):
            return
        label = self.settings_heading_display_var.get()
        value = self._settings_heading_label_to_value.get(label)
        if value is not None:
            self.settings_heading_scale_var.set(float(value))

    def _sync_heading_size_display(self):
        """Sync the friendly heading display var to whatever heading_scale_var contains."""
        if not hasattr(self, 'settings_heading_display_var'):
            return
        try:
            current = float(self.settings_heading_scale_var.get())
        except (tk.TclError, ValueError):
            return
        # Snap to closest known option.
        if not getattr(self, '_settings_heading_value_to_label', None):
            return
        closest_label = None
        closest_dist = None
        for value, label in self._settings_heading_value_to_label.items():
            dist = abs(current - float(value))
            if closest_dist is None or dist < closest_dist:
                closest_dist = dist
                closest_label = label
        if closest_label:
            self.settings_heading_display_var.set(closest_label)

    # ------------------------------------------------------------------
    # PART 3: inline-help popups for confusing fields
    # ------------------------------------------------------------------
    _SETTINGS_INLINE_HELP = {
        'style_preset': (
            'About style presets',
            (
                "A style preset is a pre-designed color palette for the whole app — backgrounds, "
                "buttons, headers, and borders all coordinated. Pick one based on your environment: "
                "'Flatly' is a clean light style, 'Darkly' is a modern dark style, 'Cosmo' is bright "
                "and high-contrast. Hover over each option in the Live Preview to see how it looks."
            ),
        ),
        'highlight_color': (
            'About highlight color',
            (
                "The highlight color is used for primary actions — the Save button, active tabs, "
                "status badges. Pick a color that contrasts well with your chosen background and "
                "reflects your organization's identity."
            ),
        ),
        'stronger_contrast': (
            'About stronger contrast',
            (
                "Stronger contrast boosts text visibility, thickens borders, and increases focus "
                "indicators. It is recommended for users with low vision or in glare-prone environments. "
                "It does not change colors, only their intensity."
            ),
        ),
        'heading_size': (
            'About heading size',
            (
                "Heading size controls how much bigger headings are compared to regular text. 'Subtle' "
                "makes headings only slightly bigger; 'Bold' makes them much bigger. Choose 'Bold' for "
                "stronger visual hierarchy in long documents."
            ),
        ),
        'spacing': (
            'About spacing',
            (
                "Spacing controls the gaps between elements like form fields and buttons. 'Tight' fits "
                "more on screen; 'Spacious' is easier on the eyes during long sessions."
            ),
        ),
    }

    def _show_settings_inline_help(self, slug):
        descriptor = self._SETTINGS_INLINE_HELP.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(
            f'administration.v2.settings.inline_help.{slug}.title',
            default=default_title,
        )
        body = self.tr(
            f'administration.v2.settings.inline_help.{slug}.body',
            default=default_body,
        )
        self._show_admin_popup(title, body)

    def _show_settings_reset_overflow(self):
        if not hasattr(self, 'settings_reset_overflow_btn'):
            return
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(
            label=self.tr(
                'administration.v2.settings.btn.reset_all',
                default='Reset All Categories',
            ),
            command=self._reset_ui_defaults,
        )
        try:
            x = self.settings_reset_overflow_btn.winfo_rootx()
            y = self.settings_reset_overflow_btn.winfo_rooty() + self.settings_reset_overflow_btn.winfo_height()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def _reset_settings_category_from_controls(self):
        category = self.settings_category_var.get() if hasattr(self, 'settings_category_var') else None
        self._reset_settings_category(category)

    def _build_admin_page(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        header = create_page_header(
            header_row,
            title_key='admin.intro.title',
            subtitle_key='admin.intro.subtitle',
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')

        self.admin_page_help_btn = create_help_button(
            header_row,
            on_click=self._show_admin_help_popup,
        )
        self.admin_page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)

        self.admin_notebook = ttk.Notebook(frm)
        self.admin_notebook.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Administration')
        self.admin_tab_ids = {}
        self.admin_tab_frames = {}
        self.admin_tab_built = {}
        for tab_name in tab_names:
            tab_frame = ttk.Frame(self.admin_notebook)
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)
            localized_tab = self.tr(f"admin.tab.{tab_name.lower().replace(' ', '_')}", default=tab_name)
            self.admin_notebook.add(tab_frame, text=localized_tab)
            tab_id = self.admin_notebook.tabs()[-1]
            self.admin_tab_ids[tab_name] = tab_id
            self.admin_tab_frames[tab_name] = tab_frame
            self.admin_tab_built[tab_name] = False

        default_tab = 'Audit Log' if 'Audit Log' in self.admin_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_admin_tab_built(default_tab)
        self.admin_notebook.bind('<<NotebookTabChanged>>', self._on_admin_tab_changed)

    def _current_admin_tab_name(self):
        tab_name = safe_get_current_tab_name(getattr(self, 'admin_notebook', None), getattr(self, 'admin_tab_ids', {}))
        if not tab_name:
            print('[ui-safe] current Admin tab unavailable')
            return None
        return tab_name

    def _on_admin_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.admin_notebook, self.admin_tab_ids, 'Administration', 'Audit Log')
        if not tab_name:
            print('[ui-safe] skip Admin tab change: tab unavailable')
            return
        self._ensure_admin_tab_built(tab_name)
        self._refresh_admin_tab(tab_name)

    def _ensure_admin_tab_built(self, tab_name):
        if self.admin_tab_built.get(tab_name):
            return
        frame = self.admin_tab_frames[tab_name]
        if tab_name == 'Audit Log':
            self._build_audit_tab(frame)
        elif tab_name == 'Settings':
            self._build_settings_tab(frame)
        elif tab_name == 'Disposal Register':
            self._build_disposal_register_tab(frame)
        elif tab_name == 'Security':
            self._build_security_tab(frame)
        elif tab_name == 'Employees':
            self._build_employee_tab(frame)
        self.admin_tab_built[tab_name] = True

    def _refresh_admin_tab(self, tab_name):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_page_active('Administration'):
            return
        if tab_name is None:
            print('[ui-safe] skip Admin refresh: tab unavailable')
            return
        notebook = getattr(self, 'admin_notebook', None)
        if not widget_exists(notebook):
            print('[ui-safe] skip Admin refresh: notebook unavailable')
            return
        if not can_view_tab(self._current_user_role(), 'Administration', tab_name):
            tab_name = self._select_allowed_tab(notebook, self.admin_tab_ids, 'Administration', 'Audit Log')
            if not tab_name or not can_view_tab(self._current_user_role(), 'Administration', tab_name):
                self.show_page(self._first_allowed_page())
                return
        self._ensure_admin_tab_built(tab_name)
        if tab_name == 'Audit Log' and hasattr(self, 'audit_tv'):
            self.refresh_audit_filter_options()
            self.refresh_audit_logs(reset=True)
        elif tab_name == 'Disposal Register' and hasattr(self, 'disposal_tv'):
            self.refresh_disposal_register()
        elif tab_name == 'Security':
            self.refresh_access_log()
            self.refresh_legal_handling_log()
        elif tab_name == 'Employees':
            self.refresh_employees(caller='show_page:Administration/Employees')

    def _build_audit_tab(self, frm):
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        wrap = ttk.Frame(frm, padding=CARD_PAD)
        wrap.grid(row=0, column=0, sticky='nsew')
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(2, weight=1)

        title_row = ttk.Frame(wrap)
        title_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        title_row.grid_columnconfigure(0, weight=1)
        ttk.Label(
            title_row,
            text=self.tr('admin.tab.audit_log', default='Audit Log'),
            style='Title.TLabel',
        ).grid(row=0, column=0, sticky='w')
        self.audit_tab_help_btn = create_help_button(
            title_row,
            on_click=lambda: self._show_admin_tab_help_popup('audit_log'),
        )
        self.audit_tab_help_btn.grid(row=0, column=1, sticky='e', padx=(8, 0))

        filters = ttk.Frame(wrap)
        filters.grid(row=1, column=0, sticky='ew', pady=(0, 8))
        for i in range(8):
            filters.grid_columnconfigure(i, weight=1 if i in (1, 3, 7) else 0)

        ttk.Label(filters, text=self.tr('admin.audit.filter.entity', default='Entity:')).grid(row=0, column=0, sticky='w')
        self.audit_entity_var = tk.StringVar(value=self._admin_entity_display('All'))
        entity_values = [self._admin_entity_display(v) for v in ['All', 'process', 'task', 'actor', 'access_group', 'actor_access']]
        self.audit_entity_cb = ttk.Combobox(filters, textvariable=self.audit_entity_var, state='readonly', values=entity_values, width=16)
        self.audit_entity_cb.grid(row=0, column=1, sticky='ew', padx=(6, 12))

        ttk.Label(filters, text=self.tr('admin.audit.filter.actor', default='Actor:')).grid(row=0, column=2, sticky='w')
        self.audit_actor_var = tk.StringVar(value=self._admin_actor_all_display())
        self.audit_actor_cb = ttk.Combobox(filters, textvariable=self.audit_actor_var, state='readonly', width=20)
        self.audit_actor_cb.grid(row=0, column=3, sticky='ew', padx=(6, 12))

        ttk.Label(filters, text=self.tr('admin.audit.filter.range', default='Range:')).grid(row=0, column=4, sticky='w')
        self.audit_range_var = tk.StringVar(value=self._admin_range_display('30'))
        range_values = [self._admin_range_display(v) for v in ['7', '30', 'All']]
        self.audit_range_cb = ttk.Combobox(filters, textvariable=self.audit_range_var, state='readonly', values=range_values, width=10)
        self.audit_range_cb.grid(row=0, column=5, sticky='w', padx=(6, 12))

        ttk.Label(filters, text=self.tr('admin.audit.filter.search', default='Search:')).grid(row=0, column=6, sticky='w')
        self.audit_search_var = tk.StringVar()
        ttk.Entry(filters, textvariable=self.audit_search_var).grid(row=0, column=7, sticky='ew', padx=(6, 8))
        ttk.Button(filters, text=self.tr('admin.audit.btn.apply', default='Apply'), command=lambda: self.refresh_audit_logs(reset=True), style='Secondary.TButton').grid(row=0, column=8, padx=(0, 6))
        ttk.Button(filters, text=self.tr('administration.v2.btn.load_more', default='Load more'), command=lambda: self.refresh_audit_logs(reset=False), style='Secondary.TButton').grid(row=0, column=9)

        cols = ('ts', 'actor', 'action', 'entity_type', 'entity_id', 'notes')
        self.audit_tv = ttk.Treeview(wrap, columns=cols, show='headings', height=18)
        col_labels = {
            'ts': self.tr('admin.audit.col.ts', default='Timestamp'),
            'actor': self.tr('admin.audit.col.actor', default='Actor'),
            'action': self.tr('admin.audit.col.action', default='Action'),
            'entity_type': self.tr('admin.audit.col.entity_type', default='Entity Type'),
            'entity_id': self.tr('admin.audit.col.entity_id', default='Entity ID'),
            'notes': self.tr('admin.audit.col.notes', default='Notes'),
        }
        notes_label = col_labels['notes'] + '  (?)'
        for col, w, mw in [
            ('ts', 140, 110),
            ('actor', 140, 100),
            ('action', 140, 100),
            ('entity_type', 160, 130),
            ('entity_id', 80, 60),
            ('notes', 480, 480),
        ]:
            heading_text = notes_label if col == 'notes' else col_labels[col]
            self.audit_tv.heading(col, text=heading_text)
            self.audit_tv.column(col, width=w, minwidth=mw, anchor='w', stretch=(col == 'notes'))
        self.audit_tv.grid(row=2, column=0, sticky='nsew')
        self.audit_tv.bind('<Double-1>', lambda _e: self.show_selected_audit_details())
        self.audit_tv.bind('<Button-1>', self._on_audit_tv_click, add='+')

        self.audit_empty_state = create_empty_state(
            wrap,
            icon='🔍',
            title_key='administration.v2.empty.audit_log.title',
            body_key='administration.v2.empty.audit_log.body',
            tr_func=self.tr,
            anchor='top',
        )
        self.audit_empty_state.grid(row=2, column=0, sticky='nsew')
        self.audit_empty_state.grid_remove()

        self._audit_action_bar = ttk.Frame(wrap)
        self._audit_action_bar.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(self._audit_action_bar, text=self.tr('admin.audit.btn.view_details', default='View Details'), command=self.show_selected_audit_details, style='Secondary.TButton').pack(side=tk.LEFT)
        self.audit_notes_help_btn = create_help_button(
            self._audit_action_bar,
            on_click=lambda: self._show_admin_tab_help_popup('notes_column'),
            tooltip=self.tr('administration.v2.help.notes_column.title', default='About the Notes Column'),
        )
        self.audit_notes_help_btn.pack(side=tk.RIGHT)

        # Framework alignment footer (Audit Log)
        ttk.Label(
            wrap,
            text=self.tr(
                'administration.v2.framework_note.audit_log',
                default=(
                    'Framework alignment: ISO 27001 §A.12.4 (Logging and monitoring); '
                    'ISO 30401 §9.1 (monitoring, measurement, analysis, evaluation). '
                    'Retention: 5 years for events on Confidential/Restricted classified assets; '
                    '1 year otherwise (Annex E §3).'
                ),
            ),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=4, column=0, sticky='ew', pady=(SECTION_GAP, 4))

        self.audit_offset = 0
        self._audit_rows_by_iid = {}
        self.refresh_audit_filter_options()
        self.refresh_audit_logs(reset=True)

    def _on_audit_tv_click(self, event):
        if not hasattr(self, 'audit_tv'):
            return
        try:
            region = self.audit_tv.identify('region', event.x, event.y)
            col = self.audit_tv.identify_column(event.x)
        except tk.TclError:
            return
        if region == 'heading' and col == '#6':
            self._show_admin_tab_help_popup('notes_column')

    def refresh_audit_filter_options(self):
        actors = get_actors_for_filter()
        all_label = self._admin_actor_all_display()
        vals = [all_label] + [f"{aid}: {name}" for aid, name in actors]
        self.audit_actor_cb['values'] = vals
        self.audit_actor_var.set(all_label)

    def refresh_audit_logs(self, reset=True):
        if not hasattr(self, 'audit_tv'):
            return
        if reset:
            self.audit_offset = 0
            self.audit_tv.delete(*self.audit_tv.get_children())
            self._audit_rows_by_iid = {}
        range_internal = self._admin_range_internal(self.audit_range_var.get())
        days = None if range_internal == 'All' else range_internal
        actor_val = self.audit_actor_var.get()
        actor_id = None
        all_label = self._admin_actor_all_display()
        if actor_val and actor_val != all_label and actor_val != 'All' and ':' in actor_val:
            actor_id = int(actor_val.split(':', 1)[0])
        entity_internal = self._admin_entity_internal(self.audit_entity_var.get())
        rows = load_audit_log_rows(
            entity_type=entity_internal,
            actor_id=actor_id,
            days=days,
            text_query=self.audit_search_var.get().strip(),
            limit=500,
            offset=self.audit_offset,
        )
        for idx, row in enumerate(rows):
            audit_id, ts, actor, action, entity_type, entity_id, notes, before_json, after_json = row
            iid = f'audit-{audit_id}'
            row_tag = 'even' if (len(self.audit_tv.get_children()) + idx) % 2 == 0 else 'odd'
            display_ts = _format_audit_timestamp(ts)
            display_entity_type = self._admin_entity_type_label(entity_type)
            display_notes = _truncate_for_cell(_format_audit_notes_inline(notes), max_chars=160)
            self.audit_tv.insert(
                '', 'end', iid=iid,
                values=(display_ts, actor, action, display_entity_type, entity_id or '', display_notes),
                tags=(row_tag,),
            )
            self._audit_rows_by_iid[iid] = {
                'before_json': before_json,
                'after_json': after_json,
                'action': action,
                'id': audit_id,
                'ts': ts,
                'ts_display': display_ts,
                'actor': actor,
                'entity_type': entity_type,
                'entity_type_display': display_entity_type,
                'entity_id': entity_id,
                'notes': notes,
            }
        self.audit_offset += len(rows)
        self._apply_table_stripes(self.audit_tv)
        empty_state = getattr(self, 'audit_empty_state', None)
        action_bar = getattr(self, '_audit_action_bar', None)
        if empty_state is not None:
            if self.audit_tv.get_children():
                empty_state.grid_remove()
                self.audit_tv.grid()
                if action_bar is not None:
                    action_bar.grid()
            else:
                self.audit_tv.grid_remove()
                empty_state.grid()
                if action_bar is not None:
                    action_bar.grid_remove()

    def show_selected_audit_details(self):
        if not hasattr(self, 'audit_tv'):
            return
        if not widget_exists(self.audit_tv):
            return
        sel = self.audit_tv.selection()
        if not sel:
            return
        row = self._audit_rows_by_iid.get(sel[0]) or {}

        dlg = tk.Toplevel(self)
        dlg.title(self.tr(
            'administration.v2.view_details_title',
            default='Audit Log Entry Details',
        ))
        dlg.geometry('900x640')
        dlg.minsize(700, 480)
        try:
            dlg.transient(self.winfo_toplevel())
        except tk.TclError:
            pass
        dlg.grab_set()

        outer = ttk.Frame(dlg, padding=(14, 12))
        outer.pack(fill='both', expand=True)

        ttk.Label(
            outer,
            text=self.tr('administration.v2.view_details_title', default='Audit Log Entry Details'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        notes_raw = row.get('notes')
        notes_pretty = ''
        if notes_raw:
            text = str(notes_raw).strip()
            if text.startswith('{') or text.startswith('['):
                try:
                    notes_pretty = json.dumps(json.loads(text), indent=2, ensure_ascii=False)
                except Exception:
                    notes_pretty = text
            else:
                notes_pretty = text

        before_pretty = ''
        if row.get('before_json'):
            try:
                before_pretty = json.dumps(json.loads(row['before_json']), indent=2, ensure_ascii=False)
            except Exception:
                before_pretty = str(row['before_json'])

        after_pretty = ''
        if row.get('after_json'):
            try:
                after_pretty = json.dumps(json.loads(row['after_json']), indent=2, ensure_ascii=False)
            except Exception:
                after_pretty = str(row['after_json'])

        labels = {
            'id': self.tr('admin.audit.col.id', default='ID'),
            'ts': self.tr('admin.audit.col.ts', default='Timestamp'),
            'actor': self.tr('admin.audit.col.actor', default='Actor'),
            'action': self.tr('admin.audit.col.action', default='Action'),
            'entity_type': self.tr('admin.audit.col.entity_type', default='Entity Type'),
            'entity_id': self.tr('admin.audit.col.entity_id', default='Entity ID'),
            'notes': self.tr('admin.audit.col.notes', default='Notes'),
            'before': self.tr('admin.audit.details.before', default='Before'),
            'after': self.tr('admin.audit.details.after', default='After'),
            'null': self.tr('admin.audit.details.null', default='null'),
        }

        try:
            bg_color = ttk.Style(dlg).lookup('TFrame', 'background') or ''
        except tk.TclError:
            bg_color = ''
        if not bg_color:
            try:
                bg_color = dlg.cget('background')
            except tk.TclError:
                bg_color = '#ffffff'

        # Pack the button row first (side=bottom) so it always sticks to the
        # bottom regardless of the body frame's expansion.
        btn_row = ttk.Frame(outer)
        btn_row.pack(fill='x', side='bottom', pady=(10, 0))

        body_frame = ttk.Frame(outer)
        body_frame.pack(fill='both', expand=True)
        txt = tk.Text(body_frame, wrap='word', height=24, relief='flat', borderwidth=0,
                      font=('Segoe UI', 10), background=bg_color)
        sb = ttk.Scrollbar(body_frame, orient='vertical', command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        txt.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')

        def _append(label, value):
            txt.insert('end', f'{label}:\n', ('label',))
            txt.insert('end', f'{value or labels["null"]}\n\n')

        txt.tag_configure('label', font=('Segoe UI', 10, 'bold'))
        _append(labels['id'], row.get('id', ''))
        _append(labels['ts'], row.get('ts_display') or row.get('ts') or '')
        _append(labels['actor'], row.get('actor') or '')
        _append(labels['action'], row.get('action') or '')
        _append(labels['entity_type'],
                row.get('entity_type_display') or row.get('entity_type') or '')
        _append(labels['entity_id'], row.get('entity_id') or '')
        _append(labels['notes'], notes_pretty)
        _append(labels['before'], before_pretty)
        _append(labels['after'], after_pretty)
        txt.configure(state='disabled')

        # Build the plain-text payload for the clipboard.
        clipboard_lines = [
            f"{labels['id']}: {row.get('id', '')}",
            f"{labels['ts']}: {row.get('ts_display') or row.get('ts') or ''}",
            f"{labels['actor']}: {row.get('actor') or ''}",
            f"{labels['action']}: {row.get('action') or ''}",
            f"{labels['entity_type']}: {row.get('entity_type_display') or row.get('entity_type') or ''}",
            f"{labels['entity_id']}: {row.get('entity_id') or ''}",
            f"{labels['notes']}:\n{notes_pretty or labels['null']}",
            f"{labels['before']}:\n{before_pretty or labels['null']}",
            f"{labels['after']}:\n{after_pretty or labels['null']}",
        ]
        clipboard_payload = '\n'.join(clipboard_lines)

        def _copy_to_clipboard():
            try:
                dlg.clipboard_clear()
                dlg.clipboard_append(clipboard_payload)
                dlg.update()
            except tk.TclError:
                pass

        ttk.Button(
            btn_row,
            text=self.tr('administration.v2.btn.copy_to_clipboard', default='Copy to clipboard'),
            command=_copy_to_clipboard,
            width=22,
        ).pack(side='left')
        ttk.Button(
            btn_row,
            text=self.tr('administration.v2.help.close', default='Close'),
            command=dlg.destroy,
            width=10,
        ).pack(side='right')
        dlg.bind('<Escape>', lambda _e: dlg.destroy())

    def _build_disposal_register_tab(self, frm):
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        content = ttk.Frame(frm, padding=CARD_PAD)
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)

        title_row = ttk.Frame(content)
        title_row.grid(row=0, column=0, sticky='ew', pady=(0, 8))
        title_row.grid_columnconfigure(0, weight=1)
        ttk.Label(
            title_row,
            text=self.tr('admin.disposal.title', default='Disposal Register'),
            style='Title.TLabel',
        ).grid(row=0, column=0, sticky='w')
        self.disposal_tab_help_btn = create_help_button(
            title_row,
            on_click=lambda: self._show_admin_tab_help_popup('disposal'),
        )
        self.disposal_tab_help_btn.grid(row=0, column=1, sticky='e', padx=(8, 0))

        wrap = ttk.Frame(content)
        wrap.grid(row=1, column=0, sticky='nsew')
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        cols = ('id', 'asset_title', 'version', 'reason', 'disposal_date', 'approver_name', 'evidence_notes')
        self.disposal_tv = ttk.Treeview(wrap, columns=cols, show='headings', height=20)
        for col, text, width in [
            ('id', self.tr('admin.disposal.col.id', default='ID'), 50),
            ('asset_title', self.tr('admin.disposal.col.asset_title', default='Asset Title'), 220),
            ('version', self.tr('admin.disposal.col.version', default='Version'), 70),
            ('reason', self.tr('admin.disposal.col.reason', default='Reason'), 200),
            ('disposal_date', self.tr('admin.disposal.col.date', default='Date'), 110),
            ('approver_name', self.tr('admin.disposal.col.approver', default='Approver'), 150),
            ('evidence_notes', self.tr('admin.disposal.col.notes', default='Notes'), 280),
        ]:
            self.disposal_tv.heading(col, text=text)
            self.disposal_tv.column(col, width=width, anchor='w')
        self.disposal_tv.grid(row=0, column=0, sticky='nsew')
        self.disposal_tv.bind('<<TreeviewSelect>>',
                              lambda _e: self._disposal_update_action_state(),
                              add='+')
        self.disposal_tv.bind('<Double-1>',
                              lambda _e: self._disposal_open_selected(),
                              add='+')

        sb = ttk.Scrollbar(wrap, orient='vertical', command=self.disposal_tv.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.disposal_tv.configure(yscrollcommand=sb.set)

        self.disposal_empty_state = create_empty_state(
            wrap,
            icon='📦',
            title_key='administration.v2.empty.disposal.title',
            body_key='administration.v2.empty.disposal.body',
            tr_func=self.tr,
            anchor='top',
        )
        self.disposal_empty_state.grid(row=0, column=0, columnspan=2, sticky='nsew')
        self.disposal_empty_state.grid_remove()
        self._disposal_table_widgets = (self.disposal_tv, sb)

        role = self._current_user_role()
        action_bar = ttk.Frame(content)
        action_bar.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        action_bar.grid_columnconfigure(99, weight=1)
        col_idx = 0
        ttk.Button(action_bar,
                   text=self.tr('admin.disposal.btn.refresh', default='Refresh'),
                   style='Secondary.TButton',
                   command=self.refresh_disposal_register).grid(row=0, column=col_idx, padx=(0, 6))
        col_idx += 1
        if role == 'Admin':
            self.disposal_new_btn = ttk.Button(
                action_bar,
                text=self.tr('administration.v2.btn.new_disposal',
                             default='New Disposal Entry'),
                style='Primary.TButton',
                command=self._disposal_open_new_dialog,
            )
            self.disposal_new_btn.grid(row=0, column=col_idx, padx=(0, 6))
            col_idx += 1
        else:
            self.disposal_new_btn = None
        self.disposal_open_btn = ttk.Button(
            action_bar,
            text=self.tr('administration.v2.btn.open_disposal',
                         default='Open Disposal'),
            command=self._disposal_open_selected,
            state='disabled',
        )
        self.disposal_open_btn.grid(row=0, column=col_idx, padx=(0, 6))
        col_idx += 1
        if role == 'Admin':
            self.disposal_edit_btn = ttk.Button(
                action_bar,
                text=self.tr('administration.v2.btn.edit_disposal',
                             default='Edit Disposal'),
                command=self._disposal_edit_selected,
                state='disabled',
            )
            self.disposal_edit_btn.grid(row=0, column=col_idx, padx=(0, 6))
            col_idx += 1
        else:
            self.disposal_edit_btn = None
        self.disposal_hint_lbl = ttk.Label(
            action_bar,
            text=self.tr('administration.v2.hint.select_to_act',
                         default='Select a row to act.'),
            foreground='gray',
        )
        self.disposal_hint_lbl.grid(row=0, column=col_idx, sticky='w', padx=(8, 0))

        # Framework alignment footer
        ttk.Label(
            content,
            text=self.tr(
                'administration.v2.framework_note.disposal',
                default=(
                    'Framework alignment: Annex D §4 (Retention and Disposal); '
                    'ISO 9001 §7.5.3 (Control of documented information). '
                    'Every disposal must have a recorded approver and reason.'
                ),
            ),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=3, column=0, sticky='ew', pady=(SECTION_GAP, 4))

        self.refresh_disposal_register()
        self._disposal_update_action_state()

    def _disposal_selected_id(self):
        if not hasattr(self, 'disposal_tv'):
            return None
        if not widget_exists(self.disposal_tv):
            return None
        sel = self.disposal_tv.selection()
        if not sel:
            return None
        item = self.disposal_tv.item(sel[0])
        values = item.get('values') or []
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _disposal_update_action_state(self):
        has_selection = self._disposal_selected_id() is not None
        for attr in ('disposal_open_btn', 'disposal_edit_btn'):
            if not hasattr(self, attr):
                continue
            btn = getattr(self, attr, None)
            if btn is None:
                continue
            try:
                btn.configure(state='normal' if has_selection else 'disabled')
            except tk.TclError:
                pass
        hint = getattr(self, 'disposal_hint_lbl', None)
        if hint is not None and widget_exists(hint):
            try:
                if has_selection:
                    hint.grid_remove()
                else:
                    hint.grid()
            except tk.TclError:
                pass

    def _disposal_reason_options(self):
        """Localized list of canned disposal reasons; the last opens free text."""
        return [
            self.tr('administration.v2.disposal.reason.replaced',
                    default='Replaced by new SOP'),
            self.tr('administration.v2.disposal.reason.inaccurate',
                    default='Information no longer accurate'),
            self.tr('administration.v2.disposal.reason.retired',
                    default='Process retired'),
            self.tr('administration.v2.disposal.reason.compliance',
                    default='Compliance requirement'),
            self.tr('administration.v2.disposal.reason.other',
                    default='Other — specify'),
        ]

    def _disposal_open_selected(self):
        if not hasattr(self, 'disposal_tv'):
            return
        entry_id = self._disposal_selected_id()
        if entry_id is None:
            return
        record = get_disposal_record(entry_id)
        if not record:
            return
        self._disposal_show_detail_dialog(record)

    def _disposal_show_detail_dialog(self, record):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('administration.v2.btn.open_disposal',
                          default='Open Disposal'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, False)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr('administration.v2.btn.open_disposal',
                         default='Open Disposal'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))
        rows = [
            (self.tr('admin.disposal.col.id', default='ID'), record.get('id', '')),
            (self.tr('admin.disposal.col.asset_title', default='Asset Title'),
             record.get('asset_title') or '—'),
            (self.tr('admin.disposal.col.version', default='Version'),
             record.get('version') or '—'),
            (self.tr('admin.disposal.col.reason', default='Reason'),
             record.get('reason') or '—'),
            (self.tr('admin.disposal.col.date', default='Date'),
             record.get('disposal_date') or '—'),
            (self.tr('admin.disposal.col.approver', default='Approver'),
             record.get('approver_name') or '—'),
            (self.tr('admin.disposal.col.notes', default='Notes'),
             record.get('evidence_notes') or '—'),
        ]
        if self._current_user_role() == 'Admin':
            rows.insert(
                2,
                (self.tr('administration.v2.disposal.field.asset_id',
                         default='Asset ID (linked)'),
                 record.get('asset_id') or '—'),
            )
        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        for r, (label, value) in enumerate(rows):
            ttk.Label(body, text=label + ':',
                      font=('Segoe UI', 10, 'bold')).grid(
                row=r, column=0, sticky='nw', padx=(0, 10), pady=2,
            )
            ttk.Label(body, text=str(value), wraplength=420,
                      justify='left').grid(row=r, column=1, sticky='w', pady=2)
        ttk.Button(
            outer,
            text=self.tr('administration.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _disposal_edit_selected(self):
        if self._current_user_role() != 'Admin':
            return
        entry_id = self._disposal_selected_id()
        if entry_id is None:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('administration.v2.confirm.edit_disposal',
                    default='Editing a disposal record changes the audit trail. Continue?'),
        ):
            return
        record = get_disposal_record(entry_id)
        if not record:
            return
        self._disposal_open_new_dialog(record=record)

    def _disposal_open_new_dialog(self, record=None):
        if self._current_user_role() != 'Admin':
            messagebox.showwarning(
                self.tr('common.dialog.access_denied_title',
                        default='Access Denied'),
                self.tr('admin.disposal.permission.add',
                        default='Only Admins may add or edit disposal entries.'),
            )
            return
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        is_edit = record is not None
        title_key = ('administration.v2.btn.edit_disposal' if is_edit
                     else 'administration.v2.btn.new_disposal')
        title_default = ('Edit Disposal' if is_edit else 'New Disposal Entry')
        dlg.title(self.tr(title_key, default=title_default))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.geometry('560x500')
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr(title_key, default=title_default),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        form = ttk.Frame(outer)
        form.pack(fill='both', expand=True)
        form.grid_columnconfigure(1, weight=1)

        # Asset picker
        try:
            assets = get_knowledge_assets_catalog()
        except Exception:
            assets = []
        asset_labels = [
            f"{a.get('id')}: {a.get('title') or ''}"
            for a in assets
        ]
        asset_by_label = {
            f"{a.get('id')}: {a.get('title') or ''}": a for a in assets
        }
        ttk.Label(form, text=self.tr('administration.v2.disposal.field.asset',
                                     default='Asset:')).grid(
            row=0, column=0, sticky='e', padx=(0, 8), pady=4)
        asset_var = tk.StringVar()
        asset_cb = ttk.Combobox(form, textvariable=asset_var,
                                values=asset_labels, state='readonly')
        asset_cb.grid(row=0, column=1, sticky='ew', pady=4)

        # Version (auto-populated)
        ttk.Label(form, text=self.tr('admin.disposal.col.version',
                                     default='Version') + ':').grid(
            row=1, column=0, sticky='e', padx=(0, 8), pady=4)
        version_var = tk.StringVar()
        version_entry = ttk.Entry(form, textvariable=version_var)
        version_entry.grid(row=1, column=1, sticky='ew', pady=4)

        def _on_asset_select(_event=None):
            label = asset_var.get()
            asset = asset_by_label.get(label)
            if asset:
                version_var.set(str(asset.get('version') or ''))
        asset_cb.bind('<<ComboboxSelected>>', _on_asset_select)

        # Reason combobox
        ttk.Label(form, text=self.tr('admin.disposal.col.reason',
                                     default='Reason') + ':').grid(
            row=2, column=0, sticky='e', padx=(0, 8), pady=4)
        reason_var = tk.StringVar()
        reason_options = self._disposal_reason_options()
        reason_cb = ttk.Combobox(form, textvariable=reason_var,
                                 values=reason_options)
        reason_cb.grid(row=2, column=1, sticky='ew', pady=4)

        # Approver picker
        try:
            actors = get_actors_for_filter()
        except Exception:
            actors = []
        approver_labels = [f"{aid}: {name}" for aid, name in actors]
        approver_by_label = {
            f"{aid}: {name}": aid for aid, name in actors
        }
        ttk.Label(form, text=self.tr('administration.v2.disposal.field.approver',
                                     default='Approver:')).grid(
            row=3, column=0, sticky='e', padx=(0, 8), pady=4)
        approver_var = tk.StringVar()
        current_id = getattr(self, 'current_user_actor_id', None)
        if current_id is not None:
            for label, aid in approver_by_label.items():
                if aid == current_id:
                    approver_var.set(label)
                    break
        approver_cb = ttk.Combobox(form, textvariable=approver_var,
                                   values=approver_labels, state='readonly')
        approver_cb.grid(row=3, column=1, sticky='ew', pady=4)

        # Date picker
        ttk.Label(form, text=self.tr('admin.disposal.col.date',
                                     default='Date') + ':').grid(
            row=4, column=0, sticky='e', padx=(0, 8), pady=4)
        date_var = tk.StringVar(value=date.today().isoformat())
        date_entry = ttk.Entry(form, textvariable=date_var)
        date_entry.grid(row=4, column=1, sticky='ew', pady=4)

        # Notes (multi-line)
        ttk.Label(form, text=self.tr('admin.disposal.col.notes',
                                     default='Notes') + ':').grid(
            row=5, column=0, sticky='ne', padx=(0, 8), pady=4)
        notes_text = tk.Text(form, height=6, wrap='word')
        notes_text.grid(row=5, column=1, sticky='ew', pady=4)

        # Pre-populate from record (Edit mode)
        if is_edit and record:
            asset_id = record.get('asset_id')
            asset_title = record.get('asset_title') or ''
            preset_label = f"{asset_id}: {asset_title}" if asset_id else ''
            if preset_label and preset_label not in asset_labels:
                asset_labels.append(preset_label)
                asset_cb.configure(values=asset_labels)
                asset_by_label[preset_label] = {
                    'id': asset_id, 'title': asset_title,
                    'version': record.get('version') or '',
                }
            asset_var.set(preset_label)
            version_var.set(record.get('version') or '')
            reason_var.set(record.get('reason') or '')
            approver_id = record.get('approver_actor_id')
            for label, aid in approver_by_label.items():
                if aid == approver_id:
                    approver_var.set(label)
                    break
            date_var.set(record.get('disposal_date') or date.today().isoformat())
            notes_text.insert('1.0', record.get('evidence_notes') or '')

        def _save():
            label = asset_var.get()
            asset = asset_by_label.get(label, {})
            asset_id = asset.get('id')
            asset_title = asset.get('title') or ''
            if asset_id is None and not is_edit:
                messagebox.showwarning(
                    self.tr('common.dialog.input_title', default='Input'),
                    self.tr('administration.v2.disposal.validation.asset_required',
                            default='Pick an asset to dispose.'),
                )
                return
            reason_val = (reason_var.get() or '').strip()
            if not reason_val:
                messagebox.showwarning(
                    self.tr('common.dialog.input_title', default='Input'),
                    self.tr('administration.v2.disposal.validation.reason_required',
                            default='Reason required.'),
                )
                return
            approver_id = approver_by_label.get(approver_var.get())
            disposal_date = (date_var.get() or '').strip() or date.today().isoformat()
            notes_val = notes_text.get('1.0', 'end').strip()
            if is_edit:
                update_disposal_record(
                    record['id'], asset_id or record.get('asset_id'),
                    asset_title or record.get('asset_title') or '',
                    version_var.get().strip(),
                    reason_val, disposal_date, approver_id, notes_val,
                    actor_id=getattr(self, 'current_user_actor_id', None),
                )
            else:
                insert_disposal_record(
                    asset_id, asset_title, version_var.get().strip(),
                    reason_val, disposal_date, approver_id, notes_val,
                    actor_id=getattr(self, 'current_user_actor_id', None),
                )
            dlg.destroy()
            self.refresh_disposal_register()

        btn_row = ttk.Frame(outer)
        btn_row.pack(fill='x', pady=(10, 0))
        ttk.Button(
            btn_row,
            text=self.tr('admin.security.legal.btn.save', default='Save'),
            style='Primary.TButton',
            command=_save,
        ).pack(side='left', padx=(0, 8))
        ttk.Button(
            btn_row,
            text=self.tr('admin.security.legal.btn.cancel', default='Cancel'),
            style='Secondary.TButton',
            command=dlg.destroy,
        ).pack(side='left')

    def refresh_disposal_register(self):
        if not hasattr(self, 'disposal_tv'):
            return
        self.disposal_tv.delete(*self.disposal_tv.get_children())
        rows = get_disposal_register()
        for i, row in enumerate(rows):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.disposal_tv.insert('', 'end', values=(
                row['id'],
                row['asset_title'] or '',
                row['version'] or '',
                row['reason'] or '',
                row['disposal_date'] or '',
                row['approver_name'] or '',
                row['evidence_notes'] or '',
            ), tags=(tag,))
        self._apply_table_stripes(self.disposal_tv)
        empty_state = getattr(self, 'disposal_empty_state', None)
        table_widgets = getattr(self, '_disposal_table_widgets', None)
        if empty_state is not None and table_widgets is not None:
            if rows:
                empty_state.grid_remove()
                for w in table_widgets:
                    w.grid()
            else:
                for w in table_widgets:
                    w.grid_remove()
                empty_state.grid()
        if hasattr(self, '_disposal_update_action_state'):
            self._disposal_update_action_state()

    # ------------------------------------------------------------------
    # Security tab – Access Log + Legal Handling (Annex E)
    # ------------------------------------------------------------------

    def _build_security_tab(self, frm):
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        content = ttk.Frame(frm, padding=CARD_PAD)
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1, uniform='sec_section')
        content.grid_rowconfigure(1, weight=1, uniform='sec_section')

        # ---- Access Log section ----
        access_section = ttk.Frame(content)
        access_section.grid(row=0, column=0, sticky='nsew', pady=(0, 8))
        access_section.grid_columnconfigure(0, weight=1)
        access_section.grid_rowconfigure(2, weight=1)

        access_header = ttk.Frame(access_section)
        access_header.grid(row=0, column=0, sticky='ew', pady=(0, 4))
        access_header.grid_columnconfigure(0, weight=1)
        ttk.Label(access_header, text=self.tr('admin.security.access_log.title', default='Access Log'), style='Title.TLabel').grid(
            row=0, column=0, sticky='w')
        self.security_tab_help_btn = create_help_button(
            access_header,
            on_click=lambda: self._show_admin_tab_help_popup('security'),
        )
        self.security_tab_help_btn.grid(row=0, column=1, sticky='e', padx=(0, 8))
        ttk.Button(access_header, text=self.tr('admin.security.btn.refresh', default='Refresh'), style='Secondary.TButton',
                   command=lambda: self.refresh_access_log(reset=True)).grid(row=0, column=2, sticky='e')

        filter_bar = ttk.Frame(access_section)
        filter_bar.grid(row=1, column=0, sticky='ew', pady=(0, 6))
        for i in range(12):
            filter_bar.grid_columnconfigure(i, weight=1 if i in (1, 3, 5) else 0)

        ttk.Label(filter_bar, text=self.tr('admin.security.filter.actor', default='Actor:')).grid(row=0, column=0, sticky='w')
        sec_all_label = self.tr('admin.security.filter.all', default='All')
        self.sec_log_actor_var = tk.StringVar(value=sec_all_label)
        self.sec_log_actor_cb = ttk.Combobox(filter_bar, textvariable=self.sec_log_actor_var,
                                              state='readonly', width=22)
        self.sec_log_actor_cb.grid(row=0, column=1, sticky='ew', padx=(6, 12))

        ttk.Label(filter_bar, text=self.tr('admin.security.filter.classification', default='Classification:')).grid(row=0, column=2, sticky='w')
        self.sec_log_class_var = tk.StringVar(value=self._admin_classification_display('All'))
        class_values = [self._admin_classification_display(v) for v in ['All', 'Confidential', 'Restricted']]
        self.sec_log_class_cb = ttk.Combobox(
            filter_bar, textvariable=self.sec_log_class_var, state='readonly',
            values=class_values, width=16)
        self.sec_log_class_cb.grid(row=0, column=3, sticky='ew', padx=(6, 12))

        ttk.Label(filter_bar, text=self.tr('administration.v2.access_log.range_label',
                                            default='Range:')).grid(row=0, column=4, sticky='w')
        self.sec_log_range_var = tk.StringVar(value=self._access_log_range_display('30d'))
        range_values = [self._access_log_range_display(v)
                        for v in ['24h', '7d', '30d', '90d', 'custom']]
        self.sec_log_range_cb = ttk.Combobox(
            filter_bar, textvariable=self.sec_log_range_var, state='readonly',
            values=range_values, width=16)
        self.sec_log_range_cb.grid(row=0, column=5, sticky='ew', padx=(6, 12))
        self.sec_log_range_cb.bind('<<ComboboxSelected>>',
                                    lambda _e: self._access_log_toggle_custom())

        # Custom date pickers (hidden until 'Custom' is selected)
        self.sec_log_custom_frame = ttk.Frame(filter_bar)
        self.sec_log_custom_frame.grid(row=0, column=6, sticky='w')
        ttk.Label(self.sec_log_custom_frame,
                  text=self.tr('administration.v2.access_log.from',
                               default='From:')).pack(side='left', padx=(0, 4))
        self.sec_log_from_var = tk.StringVar(
            value=(date.today() - timedelta(days=30)).isoformat())
        ttk.Entry(self.sec_log_custom_frame, textvariable=self.sec_log_from_var,
                  width=12).pack(side='left', padx=(0, 8))
        ttk.Label(self.sec_log_custom_frame,
                  text=self.tr('administration.v2.access_log.to',
                               default='To:')).pack(side='left', padx=(0, 4))
        self.sec_log_to_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(self.sec_log_custom_frame, textvariable=self.sec_log_to_var,
                  width=12).pack(side='left', padx=(0, 8))
        self.sec_log_custom_frame.grid_remove()

        ttk.Button(filter_bar, text=self.tr('admin.security.filter.apply', default='Apply'),
                   style='Secondary.TButton',
                   command=lambda: self.refresh_access_log(reset=True)).grid(
            row=0, column=7, padx=(0, 6))
        ttk.Button(filter_bar, text=self.tr('administration.v2.btn.load_more',
                                             default='Load more'),
                   style='Secondary.TButton',
                   command=lambda: self.refresh_access_log(reset=False)).grid(
            row=0, column=8)

        al_cols = ('ts', 'actor', 'asset_type', 'asset_id', 'classification', 'action')
        al_wrap = ttk.Frame(access_section)
        al_wrap.grid(row=2, column=0, sticky='nsew')
        al_wrap.grid_columnconfigure(0, weight=1)
        al_wrap.grid_rowconfigure(0, weight=1)

        self.sec_access_tv = ttk.Treeview(al_wrap, columns=al_cols, show='headings', height=8)
        for col, text, width in [
            ('ts', self.tr('admin.security.access_log.col.timestamp', default='Timestamp'), 155),
            ('actor', self.tr('admin.security.access_log.col.actor', default='Actor'), 140),
            ('asset_type', self.tr('admin.security.access_log.col.asset_type', default='Asset Type'), 110),
            ('asset_id', self.tr('admin.security.access_log.col.asset_id', default='Asset ID'), 70),
            ('classification', self.tr('admin.security.access_log.col.classification', default='Classification'), 110),
            ('action', self.tr('admin.security.access_log.col.action', default='Action'), 90),
        ]:
            self.sec_access_tv.heading(col, text=text)
            self.sec_access_tv.column(col, width=width, anchor='w')
        self.sec_access_tv.grid(row=0, column=0, sticky='nsew')

        al_sb = ttk.Scrollbar(al_wrap, orient='vertical', command=self.sec_access_tv.yview)
        al_sb.grid(row=0, column=1, sticky='ns')
        self.sec_access_tv.configure(yscrollcommand=al_sb.set)

        self.sec_access_empty_state = create_empty_state(
            al_wrap,
            icon='🛡️',
            title_key='administration.v2.empty.access_log.title',
            body_key='administration.v2.empty.access_log.body',
            tr_func=self.tr,
        )
        self.sec_access_empty_state.grid(row=0, column=0, columnspan=2, sticky='nsew')
        self.sec_access_empty_state.grid_remove()
        self._sec_access_table_widgets = (self.sec_access_tv, al_sb)
        self._sec_access_offset = 0

        # ---- Legal Handling section ----
        legal_section = ttk.Frame(content)
        legal_section.grid(row=1, column=0, sticky='nsew', pady=(8, 0))
        legal_section.grid_columnconfigure(0, weight=1)
        legal_section.grid_rowconfigure(1, weight=1)

        legal_header = ttk.Frame(legal_section)
        legal_header.grid(row=0, column=0, sticky='ew', pady=(0, 4))
        legal_header.grid_columnconfigure(0, weight=1)
        ttk.Label(legal_header, text=self.tr('admin.security.legal.title', default='Legal Handling Log'), style='Title.TLabel').grid(
            row=0, column=0, sticky='w')
        legal_actions = ttk.Frame(legal_header)
        legal_actions.grid(row=0, column=1, sticky='e')
        role = self._current_user_role()
        if role == 'Admin':
            ttk.Button(legal_actions, text=self.tr('admin.security.legal.btn.new', default='New Entry'), style='Primary.TButton',
                       command=self.open_legal_handling_entry_dialog).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(legal_actions, text=self.tr('admin.security.legal.btn.refresh', default='Refresh'), style='Secondary.TButton',
                   command=self.refresh_legal_handling_log).pack(side=tk.LEFT)

        lh_cols = ('id', 'asset_title', 'version', 'decision', 'legal_basis',
                   'redaction', 'decided_by', 'decided_at')
        lh_wrap = ttk.Frame(legal_section)
        lh_wrap.grid(row=1, column=0, sticky='nsew')
        lh_wrap.grid_columnconfigure(0, weight=1)
        lh_wrap.grid_rowconfigure(0, weight=1)

        self.sec_legal_tv = ttk.Treeview(lh_wrap, columns=lh_cols, show='headings', height=8)
        for col, text, width in [
            ('id', self.tr('admin.security.legal.col.id', default='ID'), 40),
            ('asset_title', self.tr('admin.security.legal.col.asset', default='Asset'), 200),
            ('version', self.tr('admin.security.legal.col.version', default='Version'), 65),
            ('decision', self.tr('admin.security.legal.col.decision', default='Decision'), 130),
            ('legal_basis', self.tr('admin.security.legal.col.legal_basis', default='Legal Basis'), 170),
            ('redaction', self.tr('admin.security.legal.col.redacted', default='Redacted'), 70),
            ('decided_by', self.tr('admin.security.legal.col.decided_by', default='Decided By'), 130),
            ('decided_at', self.tr('admin.security.legal.col.date', default='Date'), 140),
        ]:
            self.sec_legal_tv.heading(col, text=text)
            self.sec_legal_tv.column(col, width=width, anchor='w')
        self.sec_legal_tv.grid(row=0, column=0, sticky='nsew')
        self.sec_legal_tv.bind('<<TreeviewSelect>>',
                               lambda _e: self._legal_update_action_state(),
                               add='+')
        self.sec_legal_tv.bind('<Double-1>',
                               lambda _e: self._legal_open_selected(), add='+')

        lh_sb = ttk.Scrollbar(lh_wrap, orient='vertical', command=self.sec_legal_tv.yview)
        lh_sb.grid(row=0, column=1, sticky='ns')
        self.sec_legal_tv.configure(yscrollcommand=lh_sb.set)

        self.sec_legal_empty_state = create_empty_state(
            lh_wrap,
            icon='📄',
            title_key='administration.v2.empty.legal.title',
            body_key='administration.v2.empty.legal.body',
            tr_func=self.tr,
        )
        self.sec_legal_empty_state.grid(row=0, column=0, columnspan=2, sticky='nsew')
        self.sec_legal_empty_state.grid_remove()
        self._sec_legal_table_widgets = (self.sec_legal_tv, lh_sb)

        # Legal handling action bar (Open / Edit / Close + hint)
        legal_action_bar = ttk.Frame(legal_section)
        legal_action_bar.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        legal_action_bar.grid_columnconfigure(99, weight=1)
        col_idx = 0
        self.legal_open_btn = ttk.Button(
            legal_action_bar,
            text=self.tr('administration.v2.btn.open_decision',
                         default='Open Decision'),
            command=self._legal_open_selected,
            state='disabled',
        )
        self.legal_open_btn.grid(row=0, column=col_idx, padx=(0, 6))
        col_idx += 1
        if role == 'Admin':
            self.legal_edit_btn = ttk.Button(
                legal_action_bar,
                text=self.tr('administration.v2.btn.edit_decision',
                             default='Edit Decision'),
                command=self._legal_edit_selected,
                state='disabled',
            )
            self.legal_edit_btn.grid(row=0, column=col_idx, padx=(0, 6))
            col_idx += 1
            self.legal_close_btn = ttk.Menubutton(
                legal_action_bar,
                text=self.tr('administration.v2.btn.close_decision',
                             default='Close'),
                state='disabled',
            )
            close_menu = tk.Menu(self.legal_close_btn, tearoff=0)
            for status in ('Active', 'Superseded', 'Withdrawn'):
                close_menu.add_command(
                    label=self.tr(f'administration.v2.legal.status.{status.lower()}',
                                   default=status),
                    command=lambda s=status: self._legal_close_selected(s),
                )
            self.legal_close_btn.configure(menu=close_menu)
            self.legal_close_btn.grid(row=0, column=col_idx, padx=(0, 6))
            col_idx += 1
        else:
            self.legal_edit_btn = None
            self.legal_close_btn = None
        self.legal_hint_lbl = ttk.Label(
            legal_action_bar,
            text=self.tr('administration.v2.hint.select_decision',
                         default='Select a decision to act.'),
            foreground='gray',
        )
        self.legal_hint_lbl.grid(row=0, column=col_idx, sticky='w', padx=(8, 0))

        # Framework alignment footer (Security)
        ttk.Label(
            content,
            text=self.tr(
                'administration.v2.framework_note.security',
                default=(
                    'Framework alignment: ISO 27001 §A.9 (Access control), §A.12.4 (Logging); '
                    'ISO 30401 §7.5 (documented information control); '
                    'Annex E §5 (Privacy and Legal).'
                ),
            ),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=2, column=0, sticky='ew', pady=(SECTION_GAP, 4))

        self._refresh_sec_actor_filter()
        self.refresh_access_log(reset=True)
        self.refresh_legal_handling_log()
        self._legal_update_action_state()

    def _refresh_sec_actor_filter(self):
        if not hasattr(self, 'sec_log_actor_cb'):
            return
        actors = get_actors_for_filter()
        all_label = self.tr('admin.security.filter.all', default='All')
        vals = [all_label] + [f"{aid}: {name}" for aid, name in actors]
        self.sec_log_actor_cb['values'] = vals
        self.sec_log_actor_var.set(all_label)

    def _access_log_range_display(self, internal):
        mapping = {
            '24h': self.tr('administration.v2.access_log.range.24h',
                           default='Last 24 hours'),
            '7d': self.tr('administration.v2.access_log.range.7d',
                          default='Last 7 days'),
            '30d': self.tr('administration.v2.access_log.range.30d',
                           default='Last 30 days'),
            '90d': self.tr('administration.v2.access_log.range.90d',
                           default='Last 90 days'),
            'custom': self.tr('administration.v2.access_log.range.custom',
                              default='Custom'),
        }
        return mapping.get(internal, internal)

    def _access_log_range_internal(self, display):
        reverse = {
            self.tr('administration.v2.access_log.range.24h',
                    default='Last 24 hours'): '24h',
            self.tr('administration.v2.access_log.range.7d',
                    default='Last 7 days'): '7d',
            self.tr('administration.v2.access_log.range.30d',
                    default='Last 30 days'): '30d',
            self.tr('administration.v2.access_log.range.90d',
                    default='Last 90 days'): '90d',
            self.tr('administration.v2.access_log.range.custom',
                    default='Custom'): 'custom',
        }
        return reverse.get(display, '30d')

    def _access_log_toggle_custom(self):
        frame = getattr(self, 'sec_log_custom_frame', None)
        if not frame or not widget_exists(frame):
            return
        internal = self._access_log_range_internal(
            getattr(self, 'sec_log_range_var', tk.StringVar()).get())
        if internal == 'custom':
            try:
                frame.grid()
            except tk.TclError:
                pass
        else:
            try:
                frame.grid_remove()
            except tk.TclError:
                pass

    def _access_log_compute_range(self):
        """Return (since_iso, until_iso) for the current Range filter."""
        internal = self._access_log_range_internal(
            getattr(self, 'sec_log_range_var', tk.StringVar()).get())
        now = utc_now()
        if internal == '24h':
            return ((now - timedelta(hours=24)).isoformat(timespec='seconds'),
                    None)
        if internal == '7d':
            return ((now - timedelta(days=7)).isoformat(timespec='seconds'),
                    None)
        if internal == '30d':
            return ((now - timedelta(days=30)).isoformat(timespec='seconds'),
                    None)
        if internal == '90d':
            return ((now - timedelta(days=90)).isoformat(timespec='seconds'),
                    None)
        if internal == 'custom':
            from_val = getattr(self, 'sec_log_from_var',
                               tk.StringVar()).get().strip()
            to_val = getattr(self, 'sec_log_to_var',
                             tk.StringVar()).get().strip()
            since_iso = from_val or None
            until_iso = (to_val + 'T23:59:59') if to_val else None
            return (since_iso, until_iso)
        return (None, None)

    def refresh_access_log(self, reset=True):
        if not hasattr(self, 'sec_access_tv'):
            return
        if reset:
            self._sec_access_offset = 0
            self.sec_access_tv.delete(*self.sec_access_tv.get_children())
        all_label = self.tr('admin.security.filter.all', default='All')
        actor_val = getattr(self, 'sec_log_actor_var',
                            tk.StringVar(value=all_label)).get()
        actor_id = None
        if actor_val and actor_val != all_label and actor_val != 'All' and ':' in actor_val:
            try:
                actor_id = int(actor_val.split(':', 1)[0])
            except ValueError:
                actor_id = None
        cls_display = getattr(self, 'sec_log_class_var',
                              tk.StringVar(value=all_label)).get()
        cls_filter = self._admin_classification_internal(cls_display)
        since_iso, until_iso = self._access_log_compute_range()
        page_size = 100
        rows = list_access_log(
            actor_id=actor_id,
            limit=page_size,
            offset=self._sec_access_offset,
            since_iso=since_iso,
            until_iso=until_iso,
            classification=cls_filter if cls_filter and cls_filter != 'All' else None,
        )
        existing = len(self.sec_access_tv.get_children())
        for i, row in enumerate(rows):
            tag = 'even' if (existing + i) % 2 == 0 else 'odd'
            self.sec_access_tv.insert('', 'end', values=(
                _format_audit_timestamp(row.get('ts') or ''),
                row.get('actor_name') or str(row.get('actor_id') or ''),
                row.get('asset_type') or '',
                row.get('asset_id') or '',
                self._admin_classification_display(row.get('classification') or ''),
                row.get('access_action') or '',
            ), tags=(tag,))
        self._sec_access_offset += len(rows)
        self._apply_table_stripes(self.sec_access_tv)
        empty_state = getattr(self, 'sec_access_empty_state', None)
        table_widgets = getattr(self, '_sec_access_table_widgets', None)
        if empty_state is not None and table_widgets is not None:
            if self.sec_access_tv.get_children():
                empty_state.grid_remove()
                for w in table_widgets:
                    w.grid()
            else:
                for w in table_widgets:
                    w.grid_remove()
                empty_state.grid()

    def refresh_legal_handling_log(self):
        if not hasattr(self, 'sec_legal_tv'):
            return
        rows = list_legal_handling_entries(limit=100)
        self.sec_legal_tv.delete(*self.sec_legal_tv.get_children())
        for i, row in enumerate(rows):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.sec_legal_tv.insert('', 'end', values=(
                row.get('id') or '',
                row.get('asset_title') or '',
                row.get('version') or '',
                self._admin_decision_display(row.get('decision') or ''),
                row.get('legal_basis') or '',
                self.tr('admin.security.legal.redacted.yes', default='Yes') if row.get('redaction_applied') else self.tr('admin.security.legal.redacted.no', default='No'),
                row.get('decided_by_name') or str(row.get('decided_by_actor_id') or ''),
                row.get('decided_at') or '',
            ), tags=(tag,))
        self._apply_table_stripes(self.sec_legal_tv)
        empty_state = getattr(self, 'sec_legal_empty_state', None)
        table_widgets = getattr(self, '_sec_legal_table_widgets', None)
        if empty_state is not None and table_widgets is not None:
            if rows:
                empty_state.grid_remove()
                for w in table_widgets:
                    w.grid()
            else:
                for w in table_widgets:
                    w.grid_remove()
                empty_state.grid()
        if hasattr(self, '_legal_update_action_state'):
            self._legal_update_action_state()

    def _legal_selected_id(self):
        if not hasattr(self, 'sec_legal_tv'):
            return None
        if not widget_exists(self.sec_legal_tv):
            return None
        sel = self.sec_legal_tv.selection()
        if not sel:
            return None
        item = self.sec_legal_tv.item(sel[0])
        values = item.get('values') or []
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _legal_update_action_state(self):
        has_selection = self._legal_selected_id() is not None
        for attr in ('legal_open_btn', 'legal_edit_btn', 'legal_close_btn'):
            if not hasattr(self, attr):
                continue
            btn = getattr(self, attr, None)
            if btn is None:
                continue
            try:
                btn.configure(state='normal' if has_selection else 'disabled')
            except tk.TclError:
                pass
        hint = getattr(self, 'legal_hint_lbl', None)
        if hint is not None and widget_exists(hint):
            try:
                if has_selection:
                    hint.grid_remove()
                else:
                    hint.grid()
            except tk.TclError:
                pass

    def _legal_open_selected(self):
        entry_id = self._legal_selected_id()
        if entry_id is None:
            return
        entry = get_legal_handling_entry(entry_id)
        if not entry:
            return
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('administration.v2.btn.open_decision',
                          default='Open Decision'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, False)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr('administration.v2.btn.open_decision',
                         default='Open Decision'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))
        rows = [
            (self.tr('admin.security.legal.col.id', default='ID'),
             entry.get('id') or '—'),
            (self.tr('admin.security.legal.col.asset', default='Asset'),
             entry.get('asset_title') or '—'),
            (self.tr('admin.security.legal.col.version', default='Version'),
             entry.get('version') or '—'),
            (self.tr('admin.security.legal.col.decision', default='Decision'),
             self._admin_decision_display(entry.get('decision') or '') or '—'),
            (self.tr('admin.security.legal.col.legal_basis',
                     default='Legal Basis'),
             entry.get('legal_basis') or '—'),
            (self.tr('admin.security.legal.col.redacted', default='Redacted'),
             self.tr('admin.security.legal.redacted.yes', default='Yes')
             if entry.get('redaction_applied')
             else self.tr('admin.security.legal.redacted.no', default='No')),
            (self.tr('admin.security.legal.col.decided_by',
                     default='Decided By'),
             entry.get('decided_by_name') or '—'),
            (self.tr('admin.security.legal.col.date', default='Date'),
             entry.get('decided_at') or '—'),
            (self.tr('admin.security.legal.field.notes', default='Notes'),
             entry.get('notes') or '—'),
            (self.tr('administration.v2.legal.field.status', default='Status'),
             self.tr(f"administration.v2.legal.status.{(entry.get('status') or 'Active').lower()}",
                     default=entry.get('status') or 'Active')),
        ]
        if entry.get('status_rationale'):
            rows.append((
                self.tr('administration.v2.legal.field.status_rationale',
                        default='Status Rationale'),
                entry.get('status_rationale') or '—',
            ))
        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        for r, (label, value) in enumerate(rows):
            ttk.Label(body, text=label + ':',
                      font=('Segoe UI', 10, 'bold')).grid(
                row=r, column=0, sticky='nw', padx=(0, 10), pady=2,
            )
            ttk.Label(body, text=str(value), wraplength=440,
                      justify='left').grid(row=r, column=1, sticky='w', pady=2)
        ttk.Button(
            outer,
            text=self.tr('administration.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _legal_edit_selected(self):
        if self._current_user_role() != 'Admin':
            return
        entry_id = self._legal_selected_id()
        if entry_id is None:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('administration.v2.confirm.edit_decision',
                    default='Editing a legal handling decision changes the audit trail. Continue?'),
        ):
            return
        entry = get_legal_handling_entry(entry_id)
        if not entry:
            return
        self.open_legal_handling_entry_dialog(entry=entry)

    def _legal_close_selected(self, status):
        if self._current_user_role() != 'Admin':
            return
        entry_id = self._legal_selected_id()
        if entry_id is None:
            return
        # Optional rationale prompt
        title = self.tr('administration.v2.legal.close.dialog.title',
                        default='Set Decision Status')
        prompt = self.tr(
            'administration.v2.legal.close.dialog.prompt',
            default='Optional rationale (leave blank to skip):',
        )
        rationale = simpledialog.askstring(title, prompt, parent=self)
        # Cancel returns None — treat as cancel; empty string is accepted.
        if rationale is None:
            return
        update_legal_handling_status(
            entry_id, status, rationale=rationale,
            actor_id=getattr(self, 'current_user_actor_id', None),
        )
        self.refresh_legal_handling_log()

    def open_legal_handling_entry_dialog(self, entry=None):
        role = self._current_user_role()
        if role != 'Admin':
            messagebox.showwarning(
                self.tr('admin.security.legal.dialog.access_denied_title', default='Access Denied'),
                self.tr('admin.security.legal.dialog.access_denied_msg', default='Only Admins may add legal handling entries.'))
            return
        actor_id = getattr(self, 'current_user_actor_id', None)
        is_edit = entry is not None
        dlg = tk.Toplevel(self)
        title_default = ('Edit Legal Handling Entry' if is_edit
                         else 'New Legal Handling Entry')
        title_key = ('admin.security.legal.dialog.edit_title' if is_edit
                     else 'admin.security.legal.dialog.title')
        dlg.title(self.tr(title_key, default=title_default))
        dlg.geometry('540x480')
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

        frm = ttk.Frame(dlg)
        frm.pack(fill='both', expand=True, padx=16, pady=12)
        frm.grid_columnconfigure(1, weight=1)

        fields = [
            ('asset_id', self.tr('admin.security.legal.field.asset_id', default='Asset ID')),
            ('asset_title', self.tr('admin.security.legal.field.asset_title', default='Asset Title')),
            ('version', self.tr('admin.security.legal.field.version', default='Version')),
            ('legal_basis', self.tr('admin.security.legal.field.legal_basis', default='Legal Basis')),
            ('notes', self.tr('admin.security.legal.field.notes', default='Notes')),
        ]
        vars_ = {}
        for r, (key, label) in enumerate(fields):
            ttk.Label(frm, text=label).grid(row=r, column=0, sticky='e', padx=(0, 8), pady=4)
            v = tk.StringVar()
            if is_edit:
                preset = entry.get(key)
                v.set('' if preset is None else str(preset))
            ttk.Entry(frm, textvariable=v).grid(row=r, column=1, sticky='ew', pady=4)
            vars_[key] = v

        ttk.Label(frm, text=self.tr('admin.security.legal.field.decision', default='Decision')).grid(row=len(fields), column=0, sticky='e', padx=(0, 8), pady=4)
        default_decision = (entry.get('decision') if is_edit and entry.get('decision')
                            else 'Full Disclosure')
        decision_var = tk.StringVar(value=self._admin_decision_display(default_decision))
        decision_values = [self._admin_decision_display(v) for v in ['Full Disclosure', 'Partial Disclosure', 'Refusal']]
        ttk.Combobox(frm, textvariable=decision_var, state='readonly',
                     values=decision_values).grid(
            row=len(fields), column=1, sticky='ew', pady=4)

        redaction_var = tk.BooleanVar(
            value=bool(entry.get('redaction_applied')) if is_edit else False,
        )
        ttk.Checkbutton(frm, text=self.tr('admin.security.legal.field.redaction_applied', default='Redaction Applied'), variable=redaction_var).grid(
            row=len(fields) + 1, column=0, columnspan=2, sticky='w', pady=4)

        def _save():
            data = {k: v.get().strip() for k, v in vars_.items()}
            data['decision'] = self._admin_decision_internal(decision_var.get())
            data['redaction_applied'] = redaction_var.get()
            data['decided_by_actor_id'] = actor_id
            if data.get('asset_id'):
                try:
                    data['asset_id'] = int(data['asset_id'])
                except ValueError:
                    data['asset_id'] = None
            if is_edit:
                update_legal_handling_entry(entry['id'], data, actor_id=actor_id)
            else:
                insert_legal_handling_entry(data)
            dlg.destroy()
            self.refresh_legal_handling_log()

        btn_row = ttk.Frame(dlg)
        btn_row.pack(fill='x', padx=16, pady=(0, 12))
        ttk.Button(btn_row, text=self.tr('admin.security.legal.btn.save', default='Save'), style='Primary.TButton', command=_save).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text=self.tr('admin.security.legal.btn.cancel', default='Cancel'), style='Secondary.TButton', command=dlg.destroy).pack(side=tk.LEFT)
