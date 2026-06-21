from tkinter import ttk

from policy.navigation_policy import can_view_tab, get_allowed_tabs
from ui_components.design_system import SUBTITLE_FONT, TITLE_FONT, PAGE_PAD_X
from ui_infra.ui_safe import safe_get_current_tab_name, widget_exists

PADX, PADY = 12, 8

# Maps a single-tab navigation context (sidebar entry) to the localization keys
# used for the contextual page header shown above the selected tab.
SINGLE_TAB_HEADERS = {
    'Process Form': ('model.processes.page_title', 'model.processes.page_subtitle'),
    'Knowledge Assets': ('model.knowledge_assets.page_title', 'model.knowledge_assets.page_subtitle'),
    'Capture Wizard': ('model.capture_wizard.page_title', 'model.capture_wizard.page_subtitle'),
    'Process Wizard': ('model.process_wizard.page_title', 'model.process_wizard.page_subtitle'),
}
DEFAULT_HEADER = ('model.intro.title', 'model.intro.subtitle')


def _frame_in_notebook(notebook, frame):
    try:
        return str(frame) in notebook.tabs()
    except Exception:
        return False


class ModelPageMixin:
    def show_model(self, tab='Process Form'):
        t = self.tr
        tab_aliases = {
            'Process Form': 'Process Form',
            'Knowledge Assets': 'Knowledge Assets',
            'Capture Wizard': 'Capture Wizard',
            'Process Wizard': 'Process Wizard',
            t('model.tab.process_form', default='Process Form'): 'Process Form',
            t('model.tab.knowledge_assets', default='Knowledge Assets'): 'Knowledge Assets',
            t('model.tab.capture_wizard', default='Capture Wizard'): 'Capture Wizard',
            t('model.tab.process_wizard', default='Process Wizard'): 'Process Wizard',
        }
        target = tab_aliases.get(tab, 'Process Form')

        # Reverse-map the target tab to a sidebar nav route. Routing through
        # show_page ensures sibling-button navigation (e.g. Knowledge Assets →
        # New Wizard) preserves the single-tab presentation rather than
        # falling back to the multi-tab Model shell.
        nav_for_tab = {
            target_tab: nav_name
            for nav_name, (page, target_tab) in getattr(self, 'PAGE_TAB_ROUTES', {}).items()
            if page == 'Model'
        }
        nav_name = nav_for_tab.get(target)
        if nav_name:
            self.show_page(nav_name)
            return

        self.show_page('Model')
        if not hasattr(self, 'model_tab_ids'):
            return
        if not can_view_tab(self._current_user_role(), 'Model', target):
            allowed_tabs = get_allowed_tabs(self._current_user_role(), 'Model')
            target = allowed_tabs[0] if allowed_tabs else None
            if not target:
                self.show_page(self._first_allowed_page())
                return
        tab_id = self.model_tab_ids.get(target)
        if tab_id:
            self.model_notebook.select(tab_id)
            self._ensure_model_tab_built(target)
            self._refresh_model_tab(target)

    def _build_model_page(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)
        self.model_frm = frm

        self.model_page_header = ttk.Frame(frm)
        self.model_page_header.grid(row=0, column=0, sticky='ew')
        self.model_header_title = ttk.Label(
            self.model_page_header,
            text=self.tr(DEFAULT_HEADER[0]),
            font=TITLE_FONT,
        )
        self.model_header_title.pack(anchor='w', padx=PAGE_PAD_X, pady=(4, 0))
        self.model_header_subtitle = ttk.Label(
            self.model_page_header,
            text=self.tr(DEFAULT_HEADER[1]),
            font=SUBTITLE_FONT,
            foreground='gray',
            wraplength=900,
        )
        self.model_header_subtitle.pack(anchor='w', padx=PAGE_PAD_X, pady=(0, 2))
        ttk.Separator(self.model_page_header, orient='horizontal').pack(
            fill='x', padx=PAGE_PAD_X, pady=(0, 0)
        )
        self._model_header_keys = DEFAULT_HEADER

        self.model_notebook = ttk.Notebook(frm)
        self.model_notebook.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Model')
        self.model_tab_ids = {}
        self.model_tab_frames = {}
        self.model_tab_built = {}
        # Tab content frames are parented to ``frm`` (not the notebook) so that
        # set_single_tab_mode can detach them from the notebook and grid them
        # directly under the page frame, fully bypassing the notebook tab bar.
        self.model_tab_labels = {}
        for tab_name in tab_names:
            tab_frame = ttk.Frame(frm)
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)
            label = self.tr(f"model.tab.{tab_name.lower().replace(' ', '_')}", default=tab_name)
            self.model_notebook.add(tab_frame, text=label)
            tab_id = self.model_notebook.tabs()[-1]
            self.model_tab_ids[tab_name] = tab_id
            self.model_tab_frames[tab_name] = tab_frame
            self.model_tab_labels[tab_name] = label
            self.model_tab_built[tab_name] = False
        self.model_single_tab_mode = None
        default_tab = 'Process Form' if 'Process Form' in self.model_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_model_tab_built(default_tab)
            self.model_notebook.select(self.model_tab_ids[default_tab])
        self.model_notebook.bind('<<NotebookTabChanged>>', self._on_model_tab_changed)

    def _set_model_header(self, title_key, subtitle_key):
        self._model_header_keys = (title_key, subtitle_key)
        if widget_exists(getattr(self, 'model_header_title', None)):
            self.model_header_title.configure(text=self.tr(title_key))
        if widget_exists(getattr(self, 'model_header_subtitle', None)):
            self.model_header_subtitle.configure(text=self.tr(subtitle_key))

    def set_single_tab_mode(self, tab_name):
        """Detach every Model tab from the notebook and grid the requested tab's
        content frame directly under the page frame. Used when the sidebar
        routes to a single Model section (Processes, Knowledge Assets, Capture
        Wizard, Process Wizard): the user should feel like they opened a
        standalone page, not a tabbed shell.

        Hiding the tab strip purely via ttk Style (a layout that omits
        Notebook.tab) leaves ~25px of residual notebook border padding under
        ttkbootstrap's flatly theme; setting the visible tab to text=' ' and
        padding=[0,0] still leaves a ~32px tab. xvfb-run tests confirmed only
        the full bypass — forgetting all tabs and grid_remove'ing the notebook
        — actually drops the strip to 0px. We additionally apply a NoTabs
        layout style as defense-in-depth so a future theme swap can't
        accidentally re-show the strip while the notebook is hidden."""
        notebook = getattr(self, 'model_notebook', None)
        frm = getattr(self, 'model_frm', None)
        frames = getattr(self, 'model_tab_frames', {}) or {}
        if not widget_exists(notebook) or not widget_exists(frm):
            return
        if tab_name not in frames:
            return
        if self.model_single_tab_mode == tab_name and not _frame_in_notebook(notebook, frames[tab_name]):
            self._set_model_header(*SINGLE_TAB_HEADERS.get(tab_name, DEFAULT_HEADER))
            return

        # If we were previously single-tabbed on a different section, release
        # that frame from the page grid before swapping in the new one.
        prev_single = self.model_single_tab_mode
        if prev_single and prev_single != tab_name:
            prev_frame = frames.get(prev_single)
            if widget_exists(prev_frame):
                try:
                    prev_frame.grid_forget()
                except Exception:
                    pass

        for name, tab_id in list((getattr(self, 'model_tab_ids', {}) or {}).items()):
            try:
                notebook.forget(tab_id)
            except Exception:
                pass
        self.model_tab_ids = {}

        try:
            style = ttk.Style()
            style.layout('NoTabs.TNotebook', [('Notebook.client', {'sticky': 'nswe'})])
            notebook.configure(style='NoTabs.TNotebook')
        except Exception:
            pass

        try:
            notebook.grid_remove()
        except Exception:
            pass

        frame = frames[tab_name]
        try:
            frame.grid(in_=frm, row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        except Exception:
            pass

        self.model_single_tab_mode = tab_name
        self._set_model_header(*SINGLE_TAB_HEADERS.get(tab_name, DEFAULT_HEADER))

    def set_multi_tab_mode(self):
        """Restore the notebook with all allowed tabs and the default Content
        Workshop header. Used when navigating to ``Model`` directly (legacy)."""
        notebook = getattr(self, 'model_notebook', None)
        frm = getattr(self, 'model_frm', None)
        frames = getattr(self, 'model_tab_frames', {}) or {}
        labels = getattr(self, 'model_tab_labels', {}) or {}
        if not widget_exists(notebook):
            return

        # If a frame is currently gridded standalone, release it before re-adding
        # to the notebook (geometry managers are mutually exclusive).
        for frame in frames.values():
            if widget_exists(frame):
                try:
                    frame.grid_forget()
                except Exception:
                    pass

        # Restore the default notebook style so the tab strip reappears when
        # leaving single-tab mode (set_single_tab_mode swaps to NoTabs.TNotebook).
        try:
            notebook.configure(style='TNotebook')
        except Exception:
            pass

        # Re-add any tabs that aren't currently in the notebook.
        new_ids = {}
        existing_tabs = set(notebook.tabs())
        for tab_name, frame in frames.items():
            if not widget_exists(frame):
                continue
            try:
                if str(frame) not in existing_tabs:
                    notebook.add(frame, text=labels.get(tab_name, tab_name))
                new_ids[tab_name] = str(frame)
            except Exception:
                pass
        self.model_tab_ids = new_ids

        if widget_exists(frm):
            try:
                notebook.grid(in_=frm, row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
            except Exception:
                pass

        self.model_single_tab_mode = None
        self._set_model_header(*DEFAULT_HEADER)

    def _current_model_tab_name(self):
        # In single-tab mode the notebook holds no tabs (we forget them all),
        # so fall back to the single-tab mode tracker before consulting it.
        single = getattr(self, 'model_single_tab_mode', None)
        if single:
            print(f'[ui-safe] current model tab={single} (single-tab mode)')
            return single
        tab_name = safe_get_current_tab_name(getattr(self, 'model_notebook', None), getattr(self, 'model_tab_ids', {}))
        if not tab_name:
            print('[ui-safe] current Model tab unavailable')
            return None
        print(f'[ui-safe] current model tab={tab_name}')
        return tab_name
    def _on_model_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.model_notebook, self.model_tab_ids, 'Model', 'Process Form')
        if not tab_name:
            print('[ui-safe] skip Model tab change: tab unavailable')
            return
        self._ensure_model_tab_built(tab_name)
        self._refresh_model_tab(tab_name)

    def _ensure_model_tab_built(self, tab_name):
        if self.model_tab_built.get(tab_name):
            return
        frame = self.model_tab_frames[tab_name]
        if tab_name == 'Process Form':
            self._build_form_tab(frame)
        elif tab_name == 'Knowledge Assets':
            self._build_knowledge_assets_tab(frame)
        elif tab_name == 'Capture Wizard':
            self._build_capture_wizard_tab(frame)
        elif tab_name == 'Process Wizard':
            self._build_process_wizard_tab(frame)
        self.model_tab_built[tab_name] = True

    def _refresh_model_tab(self, tab_name):
        if getattr(self, '_ui_rebuilding', False):
            return
        if tab_name is None:
            print('[ui-safe] skip Model refresh: tab unavailable')
            return
        if not self.is_page_active('Model'):
            return
        notebook = getattr(self, 'model_notebook', None)
        if not widget_exists(notebook):
            print("[ui-safe] skipped model tab refresh: notebook unavailable")
            return
        if tab_name not in getattr(self, 'model_tab_frames', {}):
            return
        if not widget_exists(self.model_tab_frames.get(tab_name)):
            return
        if not can_view_tab(self._current_user_role(), 'Model', tab_name):
            tab_name = self._select_allowed_tab(notebook, self.model_tab_ids, 'Model', 'Process Form')
            if not tab_name or not can_view_tab(self._current_user_role(), 'Model', tab_name):
                self.show_page(self._first_allowed_page())
                return
        if tab_name not in self.model_tab_frames or not widget_exists(self.model_tab_frames.get(tab_name)):
            return
        self._ensure_model_tab_built(tab_name)
        if tab_name == 'Process Form':
            self.refresh_list(caller='show_page:Model/Process Form')
            self.refresh_permissions_ui()
        elif tab_name == 'Knowledge Assets':
            self.refresh_knowledge_assets_list()
        elif tab_name == 'Capture Wizard':
            self._refresh_capture_wizard_ui()
        elif tab_name == 'Process Wizard':
            self._refresh_process_wizard_ui()
