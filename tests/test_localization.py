from ui_infra.config import UIConfigStore
from ui_infra.localization import Localizer


def test_translation_lookup_and_fallback():
    loc = Localizer(language='fr')
    assert loc.tr('nav.search') == 'Recherche'
    assert loc.tr('nonexistent.key', default='fallback') == 'fallback'


def test_status_and_role_display_translation_keeps_internal_codes():
    loc = Localizer(language='fr')
    internal_status = 'Under Review'
    internal_role = 'Reviewer'
    assert loc.tr_status(internal_status) == 'En validation'
    assert loc.tr_role(internal_role) == 'Validateur'
    assert internal_status == 'Under Review'
    assert internal_role == 'Reviewer'


def test_language_selection_persistence(tmp_path):
    store = UIConfigStore(tmp_path / 'settings.json')
    settings = store.load()
    settings['language'] = 'fr'
    store.save(settings)
    reloaded = store.load()
    assert reloaded['language'] == 'fr'


def test_high_value_navigation_labels_available_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('nav.home') == 'Accueil'
    assert loc.tr('nav.knowledge_audit') == 'Audit des connaissances'
    assert loc.tr('nav.governance') == 'Gouvernance'


def test_settings_language_section_labels_are_localized():
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('settings.advanced.language_label') == 'UI Language'
    assert loc_fr.tr('settings.advanced.language_label') == "Langue de l’interface"


def test_process_and_employee_field_labels_are_localized_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('process.field.next_review_date') == 'Date de prochaine révision :'
    assert loc.tr('process.field.access_group') == "Groupe d'accès :"
    assert loc.tr('employees.title') == 'Employés'


def test_common_dialogs_and_task_editor_localization_and_fallback():
    loc = Localizer(language='fr')
    assert loc.tr('common.dialog.confirm_title') == 'Confirmation'
    assert loc.tr('task_editor.title.edit') == 'Modifier la tâche'
    assert loc.tr('task_editor.validation.label_required') == 'Le libellé de la tâche est requis.'
    assert loc.tr('unknown.ui.key', default='fallback-value') == 'fallback-value'


def test_user_guide_body_content_localized_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('user_guide.section1.title') == "1) Ce qu'est cette application"
    assert loc.tr('user_guide.section2.title') == '2) Votre rôle actuel'
    assert loc.tr('user_guide.section3.can') == 'Vous pouvez'
    assert loc.tr('user_guide.refresh') == 'Actualiser le guide'


def test_user_guide_role_guidance_and_links_localized():
    loc = Localizer(language='fr')
    assert loc.tr('user_guide.role.viewer.can_do.1').startswith('Rechercher')
    assert loc.tr('user_guide.role.viewer.next_links.1.label') == 'Ouvrir Recherche'
    assert loc.tr('user_guide.role.viewer.next_links.2.page') == 'Visualize'


def test_user_guide_translation_fallback_still_works():
    # admin/editor/reviewer user_guide keys are not yet translated in FR.
    # Localizer falls back to the EN value rather than the caller-supplied default,
    # so the user sees English content rather than a raw fallback string.
    loc = Localizer(language='fr')
    result = loc.tr('user_guide.role.admin.intro', default='admin-fallback')
    assert result != 'admin-fallback'  # EN fallback is in effect, not the default param
    assert 'Admin' in result


def test_framework_french_body_content_is_localized():
    loc = Localizer(language='fr')
    txt = loc.tr('framework.capture.counts', draft_proc=2, draft_adr=1, draft_ka=3, missing_meta=1, requested=0)
    assert 'Processus en brouillon' in txt
    assert 'Processus en validation' in loc.tr('framework.validate.counts', proc=1, adr=1, ka=2, assigned=0, blocked=0)
    assert 'Retards=' in loc.tr('framework.review.needs.overdue', overdue=3, repeat_overdue=1)
    assert loc.tr('framework.strategy.action.primary') == 'Accéder à la stratégie'
    assert loc.tr('framework.strategy.needs.none') == 'Aucun signal de risque actif'


def test_major_pages_body_labels_localized_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('strategy.overview.title') == 'Vue d’ensemble de la stratégie KM'
    assert loc.tr('sharing.tab.feedback') == 'Retours / amélioration'
    assert loc.tr('search.explain').startswith('Recherche par nom de processus')
    assert loc.tr('knowledge_audit.summary.title').startswith('Synthèse')
    assert loc.tr('governance.validation.title') == 'File de validation'
    assert loc.tr('home.section.quick') == 'Actions rapides'


def test_language_switch_and_fallback_logic_still_work():
    loc = Localizer(language='en')
    assert loc.tr('search.ask.button') == 'Ask'
    loc.set_language('fr')
    assert loc.tr('search.ask.button') == 'Rechercher'
    loc.set_language('xx')
    assert loc.language == 'en'
    assert loc.tr('strategy.unknown.key', default='fallback-strategy') == 'fallback-strategy'


def test_admin_settings_french_labels_and_dialogs_are_localized():
    loc = Localizer(language='fr')
    assert loc.tr('admin.settings.title') == 'Centre de contrôle des paramètres'
    assert loc.tr('admin.settings.preview.live') == 'Aperçu en direct'
    assert loc.tr('admin.settings.action.apply') == 'Appliquer'
    assert loc.tr('admin.settings.action.reset_defaults') == 'Réinitialiser les valeurs par défaut'
    assert loc.tr('admin.settings.dialog.reset_title') == 'Réinitialiser les paramètres'


def test_model_visualize_insights_primary_tab_aliases_localized():
    loc = Localizer(language='fr')
    assert loc.tr('model.tab.process_form') == 'Formulaire de processus'
    assert loc.tr('visualize.tab.system_map') == "Vue d'ensemble du système"
    assert loc.tr('visualize.tab.process_read') == 'Consultation du processus'
    assert loc.tr('insights.tab.monthly_review') == 'Revue mensuelle'


def test_common_dialog_and_export_messages_localized_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('common.dialog.warning_title') == 'Avertissement'
    assert 'exporté' in loc.tr('insights.dialog.csv_exported_to', path='/tmp/a.csv')
    assert loc.tr('sharing.dialog.select_feedback_first').startswith('Sélectionnez')
    assert loc.tr('model.process.dialog.confirm_delete_process') == 'Supprimer le processus ?'


def test_priority_operational_page_body_strings_localized_in_french():
    loc = Localizer(language='fr')
    assert loc.tr('knowledge_audit.section.governance') == 'Lacunes de gouvernance'
    assert loc.tr('governance.action.approve_publish') == 'Approuver la publication'
    assert loc.tr('strategy.action.request_changes') == 'Demander des modifications'
    assert loc.tr('sharing.feedback.action.promote_improvement').startswith('Promouvoir')
    assert loc.tr('search.table.classification') == 'Classification'
    assert loc.tr('my_work.tab.validation_assigned.title').startswith('File de validation')


def test_french_admin_sidebar_section_and_tab_labels_localized():
    # Regression: previously 'nav.section.admin' fell back to 'ADMIN' in French
    # while every other sidebar group header was translated. Three Admin tabs
    # (Disposal Register, Security, Employees) also lacked French entries and
    # rendered in English even when the UI language was set to French.
    loc = Localizer(language='fr')
    assert loc.tr('nav.section.admin') == 'ADMINISTRATION'
    assert loc.tr('admin.tab.disposal_register') == "Registre d'élimination"
    assert loc.tr('admin.tab.security') == 'Sécurité'
    assert loc.tr('admin.tab.employees') == 'Employés'


def test_raci_dialog_roles_section_heading_is_localized():
    # The RACI Add Activity dialog calls _gov_t('raci.dialog.roles_section', ...),
    # which resolves to 'governance.raci.dialog.roles_section'. The translation
    # entry must use that exact key (not 'governance.dialog.roles_section') or
    # the FR heading silently falls back to the EN default.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('governance.raci.dialog.roles_section') == 'Role assignments'
    assert loc_fr.tr('governance.raci.dialog.roles_section') == 'Attribution des rôles'


def test_knowledge_assets_advanced_filters_toggle_is_localized():
    # Commit 6b0f9ef collapsed Status / Class / Linked Process behind a single
    # 'Advanced filters' toggle. The two keys
    # ('knowledge_assets.v2.advanced_filters.label' and '...with_count') were
    # used in pages/model/knowledge_assets_section.py:1950-1957 but never added
    # to the localization tables, so French users saw the English default
    # ('▸ Advanced filters') instead of '▸ Filtres avancés'.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('knowledge_assets.v2.advanced_filters.label', chev='▸') == '▸ Advanced filters'
    assert loc_fr.tr('knowledge_assets.v2.advanced_filters.label', chev='▸') == '▸ Filtres avancés'
    assert loc_en.tr('knowledge_assets.v2.advanced_filters.with_count', chev='▾', n=2) == '▾ Advanced filters (2)'
    assert loc_fr.tr('knowledge_assets.v2.advanced_filters.with_count', chev='▾', n=2) == '▾ Filtres avancés (2)'


def test_knowledge_assets_action_group_labels_are_localized():
    # Commit 3b1b4c0 split the Knowledge Assets action bar into three role-grouped
    # rows; the third row's label was renamed from 'Admin actions' to
    # 'Lifecycle actions' and now uses the key
    # 'knowledge_assets.v2.actions.lifecycle_label'. The translation entries must
    # carry the new key in both EN and FR — otherwise FR users would see the
    # English default ('Lifecycle actions') instead of a French translation
    # because the old 'admin_label' key is unused.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('knowledge_assets.v2.actions.editor_label') == 'Editor actions'
    assert loc_en.tr('knowledge_assets.v2.actions.reviewer_label') == 'Reviewer actions'
    assert loc_en.tr('knowledge_assets.v2.actions.lifecycle_label') == 'Lifecycle actions'
    assert loc_fr.tr('knowledge_assets.v2.actions.editor_label') == 'Actions Éditeur'
    assert loc_fr.tr('knowledge_assets.v2.actions.reviewer_label') == 'Actions Validateur'
    assert loc_fr.tr('knowledge_assets.v2.actions.lifecycle_label') == 'Actions cycle de vie'


def test_framework_trend_labels_are_compact():
    # Commit 3bbc4c9 shrank the Framework Health pipeline cards to fit all six
    # stages on a 1400px window and changed the trend label format to a compact
    # "+8" / "-3" form (the surrounding " ↑" arrow is added by the renderer).
    # The translation entries must match — a verbose " this month" / " ce mois"
    # suffix would re-introduce the overflow the commit was meant to fix.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('framework.v2.trend.up', n=8) == '+8'
    assert loc_en.tr('framework.v2.trend.down', n=-3) == '-3'
    assert loc_fr.tr('framework.v2.trend.up', n=8) == '+8'
    assert loc_fr.tr('framework.v2.trend.down', n=-3) == '-3'
    # 'no change' may stay verbose since it is the only literal text on
    # the no-change card and does not need to fit alongside a number.
    assert loc_en.tr('framework.v2.trend.no_change') == 'no change'
    assert loc_fr.tr('framework.v2.trend.no_change') == 'pas de changement'


def test_strategy_overview_overdue_subtitle_uses_separate_key():
    # Commit 2b190ab introduced a "Next Review" overview card whose subtitle
    # was 'in {n} days' regardless of sign — past dates rendered as
    # "in -5 days". The fix branches on sign: negative deltas now route to
    # 'strategy.v2.overview.overdue_by_n_days'. Both keys must exist in EN/FR.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('strategy.v2.overview.in_n_days', n=5) == 'in 5 days'
    assert loc_fr.tr('strategy.v2.overview.in_n_days', n=5) == 'dans 5 jours'
    assert loc_en.tr('strategy.v2.overview.overdue_by_n_days', n=5) == 'overdue by 5 days'
    assert loc_fr.tr('strategy.v2.overview.overdue_by_n_days', n=5) == 'en retard de 5 jours'


def test_common_dialog_error_title_is_localized():
    # Commits 6ef8673/89ad020 added messagebox.showerror() calls in
    # pages/knowledge_audit_page.py keyed on 'common.dialog.error_title'.
    # The key was new — without entries in EN/FR, French users see the
    # English default ('Error') instead of 'Erreur'. The neighboring
    # 'common.dialog.validation_title' / 'warning_title' / 'info_title'
    # / 'confirm_title' family already follows this convention.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('common.dialog.error_title') == 'Error'
    assert loc_fr.tr('common.dialog.error_title') == 'Erreur'


def test_sharing_section_headings_are_localized():
    # Commits 16f411b/8f4d0e3 added section headings on three Sharing &
    # Culture tabs (routines, communities, recognition) via _shr('xxx.heading')
    # but only seeded sharing.feedback.heading. The other three keys must
    # exist in both EN and FR — otherwise the headings render in English for
    # French users via the in-code default.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('sharing.routines.heading') == 'Contribution routines'
    assert loc_fr.tr('sharing.routines.heading') == 'Routines de contribution'
    assert loc_en.tr('sharing.communities.heading') == 'Communities of practice'
    assert loc_fr.tr('sharing.communities.heading') == 'Communautés de pratique'
    assert loc_en.tr('sharing.recognition.heading') == 'Recognition log'
    assert loc_fr.tr('sharing.recognition.heading') == 'Journal de reconnaissance'


def test_governance_dialog_and_status_keys_are_localized():
    # Commit e42f921 wired up new view/edit/status messages on the
    # Decisions, Meetings, and RACI tabs via _gov_t(...) (which prefixes
    # 'governance.'), but never seeded the matching entries in either
    # language. Without these entries _gov_t() falls back to the in-code
    # English default for both EN and FR users.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')

    assert loc_en.tr('governance.decisions.dialog.view_title', id=42) == 'Decision #42'
    assert loc_fr.tr('governance.decisions.dialog.view_title', id=42) == 'Décision n°42'

    assert loc_en.tr('governance.decisions.error.close_not_owner').startswith('Only the decision owner')
    assert loc_fr.tr('governance.decisions.error.close_not_owner').startswith('Seul le propriétaire')

    assert loc_en.tr('governance.decisions.status.selected', id=7) == 'Selected decision #7'
    assert loc_fr.tr('governance.decisions.status.selected', id=7) == 'Décision sélectionnée n°7'

    assert loc_en.tr('governance.meetings.dialog.view_title', id=3) == 'Meeting #3'
    assert loc_fr.tr('governance.meetings.dialog.view_title', id=3) == 'Réunion n°3'

    assert loc_en.tr('governance.meetings.dialog.edit_title', id=3) == 'Edit Meeting #3'
    assert loc_fr.tr('governance.meetings.dialog.edit_title', id=3) == 'Modifier la réunion n°3'

    assert loc_en.tr('governance.meetings.status.selected', id=5) == 'Selected meeting #5'
    assert loc_fr.tr('governance.meetings.status.selected', id=5) == 'Réunion sélectionnée n°5'

    assert loc_en.tr('governance.raci.dialog.remove_title') == 'Remove Activity'
    assert loc_fr.tr('governance.raci.dialog.remove_title') == 'Supprimer l’activité'

    en_confirm = loc_en.tr('governance.raci.dialog.remove_confirm', name='Identify')
    fr_confirm = loc_fr.tr('governance.raci.dialog.remove_confirm', name='Identify')
    assert 'Identify' in en_confirm and 'Identify' in fr_confirm
    assert en_confirm.startswith('Remove activity')
    assert fr_confirm.startswith('Supprimer l’activité')


def test_calendar_date_picker_titles_and_weekday_labels_are_localized():
    # Regression: pages/model/process_form_section.py:_open_calendar_date_picker
    # and its callers previously hard-coded the English titles
    # ('Select Effective Date' / 'Select ADR Effective Date') and the weekday
    # header row (['Mo','Tu','We','Th','Fr','Sa','Su']). When the UI language
    # was set to French, the calendar popup rendered entirely in English while
    # the surrounding form was translated. These keys are the lookups the
    # picker now performs.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('model.process.dialog.select_effective_date_title') == 'Select Effective Date'
    assert loc_fr.tr('model.process.dialog.select_effective_date_title') == "Sélectionner la date d'effet"
    assert loc_en.tr('model.ka.dialog.select_effective_date_title') == 'Select ADR Effective Date'
    assert loc_fr.tr('model.ka.dialog.select_effective_date_title').startswith('Sélectionner la date')
    en_days = [loc_en.tr(f'common.weekday.short.{k}') for k in ('mo', 'tu', 'we', 'th', 'fr', 'sa', 'su')]
    fr_days = [loc_fr.tr(f'common.weekday.short.{k}') for k in ('mo', 'tu', 'we', 'th', 'fr', 'sa', 'su')]
    assert en_days == ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']
    assert fr_days == ['Lu', 'Ma', 'Me', 'Je', 'Ve', 'Sa', 'Di']


def test_reports_coverage_help_renders_live_counts():
    # The Reports & Evidence "Data Coverage" help popup must show the live r/q/k
    # counts. The 'reports.help.monthly.coverage.body_fmt' template carries the
    # format placeholders; the corresponding '...body' key is a static fallback
    # that does NOT contain placeholders and would mask the live numbers if the
    # popup were keyed on it.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    rendered_en = loc_en.tr('reports.help.monthly.coverage.body_fmt', r=12, q=7, k=3)
    rendered_fr = loc_fr.tr('reports.help.monthly.coverage.body_fmt', r=12, q=7, k=3)
    for rendered in (rendered_en, rendered_fr):
        assert '12' in rendered
        assert '7' in rendered
        assert '3' in rendered
        assert '{r}' not in rendered and '{q}' not in rendered and '{k}' not in rendered


def test_calendar_date_picker_dialog_titles_and_days_localized():
    # The calendar date picker used by the Process Form / Process Wizard / ADR
    # editor previously shipped with hardcoded English window titles and
    # weekday abbreviations. Those strings must now go through self.tr() so
    # that French users see French labels.
    loc_en = Localizer(language='en')
    loc_fr = Localizer(language='fr')
    assert loc_en.tr('model.process.calendar.select_effective_date') == 'Select Effective Date'
    assert loc_fr.tr('model.process.calendar.select_effective_date') == 'Sélectionner la date d’effet'
    assert loc_en.tr('model.process.calendar.select_adr_effective_date') == 'Select ADR Effective Date'
    assert loc_fr.tr('model.process.calendar.select_adr_effective_date') == 'Sélectionner la date d’effet de l’ADR'
    en_days = [loc_en.tr(f'model.process.calendar.day_{k}') for k in ('mo', 'tu', 'we', 'th', 'fr', 'sa', 'su')]
    fr_days = [loc_fr.tr(f'model.process.calendar.day_{k}') for k in ('mo', 'tu', 'we', 'th', 'fr', 'sa', 'su')]
    assert en_days == ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']
    assert fr_days == ['Lu', 'Ma', 'Me', 'Je', 'Ve', 'Sa', 'Di']
