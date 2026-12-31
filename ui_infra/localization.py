from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


DEFAULT_LANGUAGE = 'en'
SUPPORTED_LANGUAGES = ('en', 'fr')


TRANSLATIONS: Dict[str, Dict[str, str]] = {
    'en': {
        'app.title': 'ProcessKMS',
        'auth.signin': 'Sign in',
        'auth.password': 'Passwords',
        'auth.logout': 'Sign out',
        'auth.enter': 'Enter the password for {name}.',
        'auth.denied': 'Sign-in failed. After five failed attempts wait one minute. Ask an administrator if this account has no password.',
        'auth.new': 'Set a password for {name} with at least {length} characters.',
        'auth.confirm': 'Enter the password again.',
        'auth.mismatch': 'The two entries do not match.',
        'auth.no_admin': 'No administrator is available. Contact the workstation administrator.',
        'auth.length': 'Use at least {length} characters.',
        'auth.saved': 'Password saved for {name}.',
        'auth.duplicate': 'This name is in use. Select the existing account to edit it.',
        'auth.protect': 'You cannot remove or demote your active administrator account.',
        'access.mask.process': '[Access denied] Process #{id}',
        'access.mask.asset': '[Access denied] Asset #{id}',
        'model.ka.dialog.successor_exists': 'This asset already has a successor. Open that version to continue.',
        'model.ka.dialog.version_conflict': 'This version cannot be published because its predecessor is no longer current.',
        'model.ka.dialog.linked_impact': 'Resolve the linked impact review before deleting this asset.',
        'governance.option.public': 'Public',
        'governance.option.none': 'None',
        'governance.option.asset': 'Asset',
        'governance.reason.status': 'The current status is {status}.',
        'governance.reason.role': 'Your role does not permit this action.',
        'governance.reason.assignment': 'This item requires its assigned reviewer.',
        'governance.reason.metadata': 'Complete the owner, reviewer and effective date before publication.',
        'governance.reason.group': 'Membership of the required access group is needed.',
        'governance.reason.owner': 'This action requires the owning editor or an administrator.',
        'governance.reason.retire': 'Only an administrator can retire this item.',
        'governance.periodic.assigned': 'Assigned periodic reviewer: {name}. {reason}',
        'governance.periodic.entity_not_found': 'Selected item could not be loaded.',
        'governance.periodic.not_visible_to_actor': 'You do not have visibility for this item.',
        'governance.periodic.status_not_published': 'Mark Reviewed requires Published status.',
        'governance.periodic.next_review_date_missing': 'Mark Reviewed requires a next review date.',
        'governance.periodic.assigned_validator_missing': 'Mark Reviewed requires an assigned periodic reviewer.',
        'governance.periodic.viewer_cannot_mark_reviewed': 'Viewer role cannot mark items reviewed.',
        'governance.periodic.admin_override': 'Enabled: Admin override is active.',
        'governance.periodic.assigned_validator_is_different_actor': 'You are not the assigned reviewer for this item.',
        'governance.periodic.role_not_allowed_for_mark_reviewed': 'Your role is not allowed to mark reviewed.',
        'governance.periodic.assigned_validator_match': 'Enabled: you are the assigned periodic reviewer.',
        'governance.option.process': 'Process',
        'governance.option.all': 'All',
        'governance.option.internal': 'Internal',
        'governance.option.confidential': 'Confidential',
        'governance.option.restricted': 'Restricted',
        'governance.option.this_week': 'This week',
        'governance.option.next_30_days': 'Next 30 days',
        'governance.option.this_month': 'This month',
        'governance.option.custom': 'Custom',
        'topbar.acting_as': 'Acting as:',
        'topbar.role': 'Role',
        'topbar.role_only_fmt': 'Role: {role}',
        'topbar.nav_denied': 'This area is not available for the current role.',
        'my_work.page.title': 'My Tasks',
        'my_work.page.subtitle': 'Your personal work queue. See drafts, reviews, bookmarks, and recent activity.',
        'search.page.title': 'Search',
        'search.page.subtitle': 'Find processes and knowledge assets by keyword.',
        'deployment.page.title': 'Deployment',
        'deployment.page.subtitle': 'Track your phased rollout progress and assess organizational maturity.',
        'nav.home': 'Home',
        'nav.framework': 'Framework',
        'nav.user_guide': 'User Guide',
        'nav.knowledge_audit': 'Knowledge Audit',
        'nav.my_work': 'My Work',
        'nav.model': 'Model',
        'nav.visualize': 'Visualizations',
        'nav.insights': 'Insights',
        'nav.strategy': 'Strategy',
        'nav.sharing': 'Sharing & Culture',
        'nav.deployment': 'Deployment',
        'nav.search': 'Search',
        'nav.governance': 'Governance',
        'nav.admin': 'Admin',
        'nav.my_tasks': 'My Tasks',
        'nav.processes': 'Processes',
        'nav.knowledge_assets': 'Knowledge Assets',
        'nav.capture_wizard': 'Capture Wizard',
        'nav.process_wizard': 'Process Wizard',
        'nav.dashboard': 'Dashboard',
        'nav.framework_health': 'Framework Health',
        'nav.reports': 'Reports',
        'nav.review_approve': 'Review & Approve',
        'nav.administration': 'Administration',
        'nav.section.work': 'WORK',
        'nav.section.create': 'CREATE',
        'nav.section.monitor': 'MONITOR',
        'nav.section.govern': 'GOVERN',
        'nav.section.admin': 'ADMIN',
        'admin.tab.audit_log': 'Audit Log',
        'admin.tab.settings': 'Settings',
        'admin.tab.disposal_register': 'Disposal Register',
        'admin.tab.security': 'Security',
        'admin.tab.employees': 'Employees',
        'settings.advanced.language_section': 'Language',
        'settings.advanced.language_label': 'UI Language',
        'settings.advanced.language_help': 'Choose the interface language used for navigation and labels.',
        'settings.language': 'Language',
        'settings.language.help': 'Interface language for labels and navigation.',
        'language.en': 'English',
        'language.fr': 'Français',
        'status.draft': 'Draft',
        'status.under_review': 'Under Review',
        'status.published': 'Published',
        'status.superseded': 'Superseded',
        'status.retired': 'Retired',
        'status.active': 'Active',
        'status.archived': 'Archived',
        'status.pending_review': 'Pending Review',
        'status.accepted_audit_backlog': 'Accepted into Audit Backlog',
        'role.admin': 'Admin',
        'role.editor': 'Editor',
        'role.reviewer': 'Reviewer',
        'role.viewer': 'Viewer',
        'term.preferred_ar': 'Preferred AR',
        'term.preferred_fr': 'Preferred FR',
        'home.section.kpi': 'Performance Indicators (KPIs) Snapshot',
        'home.section.adr': 'Decision Records Snapshot',
        'home.section.ka': 'Knowledge Articles Snapshot',
        'home.section.attention': 'Needs Attention',
        'home.section.quick': 'Quick Actions',
        'home.kpi.processes': 'Processes',
        'home.kpi.actors': 'Actors',
        'home.kpi.tasks': 'Tasks',
        'home.kpi.institutions': 'Institutions',
        'home.kpi.departments': 'Departments',
        'home.adr.total': 'Total Decision Records',
        'home.ka.total': 'Total Knowledge Articles',
        'home.overdue': 'Overdue for review',
        'home.attention.adrs': 'Decision records overdue for review: {count}',
        'home.attention.processes': 'Processes under review: {count}',
        'home.no_issues': 'No issues',
        'home.action.new_process': 'New Process',
        'home.action.new_adr': 'New Decision Record',
        'home.action.refresh': 'Refresh',
        'home.sharing.unavailable': 'Sharing metrics unavailable.',
        'home.sharing.metrics': 'Onboarding: {onboarding_completed}/{onboarding_total} completed | Active routines: {active_routines} | Open feedback: {feedback_open} | Recognitions: {recognition_entries}',
        'framework.title': 'Framework Health',
        'framework.subtitle': 'Track progress across the six steps of the KM lifecycle. Click any stage to go to the relevant page.',
        'framework.stage.audit.name': 'Audit',
        'framework.stage.strategy.name': 'Strategy',
        'framework.stage.capture.name': 'Capture',
        'framework.stage.repository.name': 'Repository',
        'framework.stage.sharing.name': 'Sharing',
        'framework.stage.improvement.name': 'Improvement',
        'framework.status.healthy': 'Healthy',
        'framework.status.attention': 'At Risk',
        'framework.status.action_required': 'Critical',
        'framework.metric.audit_entries': 'audit entries',
        'framework.metric.active_strategy': 'active strategy',
        'framework.metric.draft_strategies': 'draft strategies',
        'framework.metric.no_strategy': 'no strategy yet',
        'framework.metric.published_items': 'published items',
        'framework.metric.draft_items': 'drafts only',
        'framework.metric.nothing_captured': 'nothing captured',
        'framework.metric.search_success': 'search success',
        'framework.metric.no_search_feedback': 'no search feedback',
        'framework.metric.communities_routines': 'communities + routines',
        'framework.metric.kpi_entries': 'Performance Indicator entries',
        'framework.metric.no_kpi': 'no Performance Indicator data',
        'framework.governance.title': 'Governance',
        'framework.governance.subtitle': 'Roles, policies, and the audit trail underpin every stage of the lifecycle.',
        'framework.details.title': 'Stage Details',
        'framework.quick_actions.title': 'Quick Actions',
        'framework.quick_actions.start_audit': 'Start Audit',
        'framework.quick_actions.create_asset': 'Create Asset',
        'framework.quick_actions.review_items': 'Review Items',
        'framework.quick_actions.view_reports': 'View Reports',
        'framework.details.audit.knowledge_map': 'Knowledge map entries: {n}',
        'framework.details.audit.risk_register': 'Risk register entries: {n}',
        'framework.details.audit.questionnaire': 'Questionnaire responses: {n}',
        'framework.details.audit.watch_no_map': 'No knowledge map entries yet',
        'framework.details.audit.rec_start': 'Start by mapping critical knowledge and identifying risks.',
        'framework.details.audit.rec_continue': 'Keep the audit current and add risks as they emerge.',
        'framework.details.strategy.status': 'Status: {s}',
        'framework.details.strategy.objectives': 'Objectives: {n}',
        'framework.details.strategy.roadmap': 'Roadmap items: {n}',
        'framework.details.strategy.status_draft': 'Draft only',
        'framework.details.strategy.status_none': 'None',
        'framework.details.strategy.watch_no_active': 'No active strategy',
        'framework.details.strategy.rec_create': 'Create and activate a KM strategy to anchor priorities.',
        'framework.details.strategy.rec_review': 'Review objectives and roadmap progress regularly.',
        'framework.details.capture.published': 'Published assets: {n}',
        'framework.details.capture.drafts': 'Drafts pending: {n}',
        'framework.details.capture.under_review': 'Under review: {n}',
        'framework.details.capture.watch_stale': '{n} drafts older than 30 days',
        'framework.details.capture.rec_drafts': 'Move stale drafts forward or retire them.',
        'framework.details.capture.rec_capture': 'Capture critical knowledge using the wizard.',
        'framework.details.repository.searches': 'Total searches: {n}',
        'framework.details.repository.success': 'Search success rate: {v}',
        'framework.details.repository.retrieval': 'Avg retrieval time: {v}',
        'framework.details.repository.watch_no_feedback': 'No search feedback recorded yet',
        'framework.details.repository.watch_low_success': 'Low search success rate',
        'framework.details.repository.rec_improve': 'Improve search results and asset findability.',
        'framework.details.repository.rec_maintain': 'Monitor search trends and unhelpful queries.',
        'framework.details.sharing.communities': 'Active communities: {n}',
        'framework.details.sharing.routines': 'Active routines: {n}',
        'framework.details.sharing.onboarding': 'Onboarding completion: {v}',
        'framework.details.sharing.recognition': 'Recognition entries: {n}',
        'framework.details.sharing.watch_no_community': 'No active community',
        'framework.details.sharing.rec_kickstart': 'Launch a community of practice and a sharing routine.',
        'framework.details.sharing.rec_sustain': 'Sustain cadence and recognize active contributors.',
        'framework.details.improvement.kpi': 'KPI readings: {n}',
        'framework.details.improvement.reviews': 'Monthly reviews: {n}',
        'framework.details.improvement.evidence': 'Evidence pack: {v}',
        'framework.details.improvement.watch_no_kpi': 'No KPI data recorded',
        'framework.details.improvement.rec_record': 'Record KPI readings and run a monthly review.',
        'framework.details.improvement.rec_evidence': 'Close remaining evidence pack items for compliance.',
        'framework.details.improvement.rec_sustain': 'Sustain monthly cadence and act on insights.',
        'framework.v2.status.no_data': 'No Data',
        'framework.v2.metric.audit_entries': 'entries in knowledge map',
        'framework.v2.metric.active_strategy': 'active strategy',
        'framework.v2.metric.draft_strategies': 'draft strategies',
        'framework.v2.metric.no_strategy': 'no strategy yet',
        'framework.v2.metric.published_assets': 'published assets',
        'framework.v2.metric.draft_only': 'drafts only',
        'framework.v2.metric.nothing_captured': 'nothing captured',
        'framework.v2.metric.search_success': 'search success',
        'framework.v2.metric.no_search_feedback': 'no search feedback',
        'framework.v2.metric.contribution_routines': 'contribution routines',
        'framework.v2.metric.kpi_readings': 'KPI readings logged',
        'framework.v2.metric.no_kpi': 'no KPI data',
        'framework.v2.gov.decisions.title': 'Active decisions',
        'framework.v2.gov.decisions.subtitle': '{open} open / {closed} closed',
        'framework.v2.gov.meetings.title': 'Recent meetings',
        'framework.v2.gov.meetings.subtitle': '{w} weekly, {m} monthly (last 90 days)',
        'framework.v2.gov.raci.title': 'RACI matrix',
        'framework.v2.gov.raci.complete': 'Complete',
        'framework.v2.gov.raci.empty': 'Empty',
        'framework.v2.gov.raci.subtitle': '{n} activities mapped',
        'framework.v2.gov.audit_log.title': 'Audit log this month',
        'framework.v2.gov.audit_log.subtitle': 'entries this month',
        'framework.v2.trend.up': '+{n}',
        'framework.v2.trend.down': '{n}',
        'framework.v2.trend.no_change': 'no change',
        'framework.v2.advice.all_good': 'All metrics on target. Keep up the good work!',
        'framework.v2.advice.audit.empty': 'No knowledge map entries yet. Start by mapping your most critical knowledge and adding 3+ risk register entries.',
        'framework.v2.advice.audit.q_overdue': 'Last questionnaire was {m} months ago — schedule a new one this month.',
        'framework.v2.advice.audit.q_due_soon': 'Last questionnaire was {m} months ago. Schedule the next one in {n} months.',
        'framework.v2.advice.audit.add_risks': 'Consider adding {n} more risk register entries to improve coverage.',
        'framework.v2.advice.audit.add_map': 'Add {n} more knowledge map entries to reach the recommended baseline of 5.',
        'framework.v2.advice.strategy.empty': 'No active strategy. Create a draft, define 3-5 objectives, and submit for approval.',
        'framework.v2.advice.strategy.overdue': '{n} objective(s) overdue — re-plan or close them out.',
        'framework.v2.advice.strategy.add_obj': 'Add {n} more objectives to reach a sound 3+ baseline.',
        'framework.v2.advice.strategy.add_roadmap': 'Add roadmap items to translate objectives into deliverables.',
        'framework.v2.advice.capture.empty': 'Nothing captured yet. Use the Capture Wizard to document your first asset.',
        'framework.v2.advice.capture.stale': '{n} drafts have been idle for over 30 days — finish them or retire them.',
        'framework.v2.advice.capture.review_backlog': '{n} items waiting in review — assign reviewers to clear the backlog.',
        'framework.v2.advice.capture.publish_more': 'You have {d} drafts vs only {p} published — push the most mature drafts to publication.',
        'framework.v2.advice.repository.no_data': 'No search feedback yet. Encourage users to mark whether searches solved their question.',
        'framework.v2.advice.repository.low': 'Search success at {v}% is below 50%. Review failing queries and improve titles/tags on related assets.',
        'framework.v2.advice.repository.medium': 'Search success at {v}% is improving — target 70%+ by enriching tags on most-searched topics.',
        'framework.v2.advice.repository.low_volume': 'Search volume is low ({n}). Promote the search bar in onboarding and team channels.',
        'framework.v2.advice.sharing.no_community': 'No active community of practice — kick one off to centralize discussion.',
        'framework.v2.advice.sharing.no_routine': 'No active contribution routines — schedule a recurring sharing touchpoint.',
        'framework.v2.advice.sharing.onboarding_low': 'Onboarding completion at {v}% — assign onboarding owners.',
        'framework.v2.advice.sharing.no_recognition': 'Add recognition entries to reinforce contribution culture.',
        'framework.v2.advice.improvement.empty': 'No KPI readings or monthly reviews yet. Start with one KPI and one review this month.',
        'framework.v2.advice.improvement.no_kpi': 'Record your first KPI reading to enable trend analysis.',
        'framework.v2.advice.improvement.no_review': 'Run your first monthly review to surface insights and actions.',
        'framework.v2.advice.improvement.evidence': 'Evidence pack at {v}%. Close the remaining items for compliance readiness.',
        'framework.v2.details.strategy.watch_overdue': '{n} objectives are overdue',
        'framework.v2.tip.audit.title': 'Audit health criteria',
        'framework.v2.tip.audit.body': 'This stage is Healthy when:\n✓ Knowledge map has 5+ entries\n✓ Risk register has 3+ entries\n✓ Latest audit questionnaire was completed within 6 months\n\nAudit becomes \'At Risk\' if any target is missed for 60+ days.\nAudit becomes \'Critical\' if questionnaire is over 12 months old.',
        'framework.v2.tip.strategy.title': 'Strategy health criteria',
        'framework.v2.tip.strategy.body': 'This stage is Healthy when:\n✓ One strategy is active (not draft)\n✓ No objectives are overdue\n✓ Roadmap has at least one item\n\nBecomes \'At Risk\' if a draft exists or objectives slip.\nBecomes \'Critical\' if no strategy is recorded.',
        'framework.v2.tip.capture.title': 'Capture health criteria',
        'framework.v2.tip.capture.body': 'This stage is Healthy when:\n✓ At least one asset is published\n✓ Drafts older than 30 days are below 5\n\n\'At Risk\' when only drafts exist; \'Critical\' when nothing is captured.',
        'framework.v2.tip.repository.title': 'Repository health criteria',
        'framework.v2.tip.repository.body': 'This stage is Healthy when:\n✓ Search success rate above 70%\n✓ Search feedback is being recorded\n\n\'At Risk\' between 40-70%; \'Critical\' under 40% or no feedback at all.',
        'framework.v2.tip.sharing.title': 'Sharing health criteria',
        'framework.v2.tip.sharing.body': 'This stage is Healthy when:\n✓ At least one active community of practice\n✓ At least one active contribution routine\n\n\'At Risk\' if only one of those exists; \'Critical\' if neither.',
        'framework.v2.tip.improvement.title': 'Improvement health criteria',
        'framework.v2.tip.improvement.body': 'This stage is Healthy when:\n✓ KPI readings are being recorded\n✓ Monthly reviews are taking place\n✓ Evidence pack items are being closed\n\n\'At Risk\' if either KPI or review is missing; \'Critical\' if both.',
        'framework.v2.tip.generic.title': 'Health criteria',
        'framework.v2.help.title': 'How Framework Health works',
        'framework.v2.help.body': 'This page tracks the health of your KM lifecycle across six stages.\n\nEach stage represents a major activity in knowledge management:\n\n🔍 Audit — Identifying critical knowledge and gaps\n🎯 Strategy — Setting direction and priorities\n✏️ Capture — Documenting knowledge as assets\n📂 Repository — Organizing and finding knowledge\n🤝 Sharing — Spreading knowledge through teams\n📈 Improvement — Measuring and refining\n\nHealth status reflects how well each stage is operating:\n✓ Healthy — Targets met, on track\n⚠ At Risk — Some targets missed, needs attention\n⛔ Critical — Major issues requiring action\n\nClick any stage to drill down and take action.',
        'framework.v2.help.close': 'Close',
        'framework.v2.quick_actions.title': 'What needs your attention',
        'framework.v2.quick.continue_drafts': '✏️ Continue {n} drafts',
        'framework.v2.quick.review_overdue': '⏰ Review {n} overdue items',
        'framework.v2.quick.new_feedback': '💬 Read {n} new feedback',
        'framework.v2.quick.view_report': "📊 View this month's report",
        'home.intro.title': 'Dashboard',
        'home.intro.subtitle': 'Your knowledge management overview. See what needs attention, track key metrics, and monitor recent activity.',
        'home.section.attention_needed': 'Needs Your Attention',
        'home.section.overview': 'Quick Overview',
        'home.section.recent_activity': 'Recent Activity',
        'home.attention.review_queue': '{count} item(s) awaiting your review.',
        'home.attention.review_queue_action': 'Review now',
        'home.attention.overdue_reviews': '{count} published asset(s) are past their next review date.',
        'home.attention.overdue_reviews_action': 'View overdue',
        'home.attention.returned_drafts': '{count} of your draft(s) have feedback waiting for you.',
        'home.attention.returned_drafts_action': 'View feedback',
        'home.attention.stale_drafts': '{count} draft(s) have not been touched in over 30 days.',
        'home.attention.all_clear': 'All clear — nothing needs your attention right now.',
        'home.metric.published': 'Published assets',
        'home.metric.under_review': 'Under review',
        'home.metric.search_success': 'Search success rate',
        'home.metric.search_success_subtitle': 'Last 30 days',
        'home.metric.freshness': 'Knowledge freshness',
        'home.metric.freshness_subtitle': 'Reviewed on schedule',
        'home.metric.contributors': 'Active contributors',
        'home.metric.contributors_subtitle': 'This month',
        'home.recent.col_time': 'Time',
        'home.recent.col_who': 'Who',
        'home.recent.col_action': 'Action',
        'home.recent.col_item': 'Item',
        'home.recent.empty': 'No activity recorded yet. Start by creating your first process or knowledge asset.',
        'home.recent.empty_action': 'Create your first asset',
        'home.recent.yesterday': 'Yesterday',
        'home.recent.just_now': 'Just now',
        'home.recent.minute_ago': '1 minute ago',
        'home.recent.minutes_ago': '{count} minutes ago',
        'home.recent.hour_ago': '1 hour ago',
        'home.recent.hours_ago': '{count} hours ago',
        'home.recent.day_ago': '1 day ago',
        'home.recent.days_ago': '{count} days ago',
        'home.action.refresh_btn': 'Refresh',
        # ---- dashboard.v2 (refreshed dashboard, EN) ----
        'dashboard.v2.refresh_tooltip': 'Refresh dashboard data',
        'dashboard.v2.refresh.updated_just_now': 'Updated just now',
        'dashboard.v2.greeting.morning': 'Good morning',
        'dashboard.v2.greeting.afternoon': 'Good afternoon',
        'dashboard.v2.greeting.evening': 'Good evening',
        'dashboard.v2.greeting.late': 'Working late?',
        'dashboard.v2.greeting.role_caption.admin': 'Admin overview',
        'dashboard.v2.greeting.role_caption.editor': 'Authoring overview',
        'dashboard.v2.greeting.role_caption.reviewer': 'Reviewer overview',
        'dashboard.v2.greeting.role_caption.viewer': 'Your reading list',
        'dashboard.v2.quick_actions.title': 'Quick actions',
        'dashboard.v2.quick.search': 'Search',
        'dashboard.v2.quick.bookmarks': 'My Bookmarks',
        'dashboard.v2.quick.new_asset': 'New Asset',
        'dashboard.v2.quick.new_process': 'New Process',
        'dashboard.v2.quick.my_drafts': 'My Drafts',
        'dashboard.v2.quick.review_queue': 'Review Queue',
        'dashboard.v2.quick.periodic_reviews': 'Periodic Reviews',
        'dashboard.v2.quick.manage_team': 'Manage Team',
        'dashboard.v2.quick.reports': 'Reports',
        'dashboard.v2.quick.settings': 'Settings',
        'dashboard.v2.attention.all_clear': 'All clear — nothing needs your attention right now. Great job!',
        'dashboard.v2.attention.stale_drafts_action': 'View drafts',
        'dashboard.v2.metric.published_subtitle': 'out of {total} total',
        'dashboard.v2.metric.under_review_subtitle': 'Avg. review time: {days} days',
        'dashboard.v2.metric.search_success_subtitle': 'Last 30 days · target 70%',
        'dashboard.v2.metric.contributors_subtitle': 'Out of {total} staff',
        'dashboard.v2.metric.editor.my_drafts': 'My drafts',
        'dashboard.v2.metric.editor.my_drafts_subtitle': 'In progress',
        'dashboard.v2.metric.editor.pending': 'Pending submissions',
        'dashboard.v2.metric.editor.pending_subtitle': 'Sent for review',
        'dashboard.v2.metric.editor.owned': 'Items I own',
        'dashboard.v2.metric.editor.owned_subtitle': 'Published & responsible',
        'dashboard.v2.metric.editor.revisions': 'Revisions needed',
        'dashboard.v2.metric.editor.revisions_subtitle': 'Returned to me',
        'dashboard.v2.metric.reviewer.awaiting': 'Awaiting my review',
        'dashboard.v2.metric.reviewer.awaiting_subtitle': 'Validation queue',
        'dashboard.v2.metric.reviewer.periodic': 'Periodic reviews due',
        'dashboard.v2.metric.reviewer.periodic_subtitle': 'In the next 30 days',
        'dashboard.v2.metric.reviewer.overdue': 'Overdue reviews',
        'dashboard.v2.metric.reviewer.overdue_subtitle': 'Past their review date',
        'dashboard.v2.metric.reviewer.done_this_month': 'Reviewed this month',
        'dashboard.v2.metric.reviewer.done_this_month_subtitle': 'My recent activity',
        'dashboard.v2.metric.viewer.bookmarks': 'My bookmarks',
        'dashboard.v2.metric.viewer.bookmarks_subtitle': 'Items I’ve saved',
        'dashboard.v2.metric.viewer.recent': 'Recently viewed',
        'dashboard.v2.metric.viewer.recent_subtitle': 'In the last 30 days',
        'dashboard.v2.metric.viewer.new': 'New this week',
        'dashboard.v2.metric.viewer.new_subtitle': 'Recently published items',
        'dashboard.v2.metric.viewer.feedback': 'Feedback given',
        'dashboard.v2.metric.viewer.feedback_subtitle': 'My contributions',
        'dashboard.v2.trend.vs_last_month': 'vs last month',
        'dashboard.v2.activity.filter_label': 'Show:',
        'dashboard.v2.activity.filter.all': 'All actions',
        'dashboard.v2.activity.filter.created': 'Created',
        'dashboard.v2.activity.filter.updated': 'Updated',
        'dashboard.v2.activity.filter.approved': 'Approved',
        'dashboard.v2.activity.filter.disposed': 'Disposed',
        'dashboard.v2.activity.view_all': 'View all →',
        'dashboard.v2.activity.section.today': 'Today',
        'dashboard.v2.activity.section.yesterday': 'Yesterday',
        'dashboard.v2.activity.section.this_week': 'This week',
        'dashboard.v2.activity.section.earlier': 'Earlier',
        'dashboard.v2.activity.action.created': 'Created',
        'dashboard.v2.activity.action.updated': 'Updated',
        'dashboard.v2.activity.action.deleted': 'Deleted',
        'dashboard.v2.activity.action.disposed': 'Disposed',
        'dashboard.v2.activity.action.role_changed': 'Role changed —',
        'dashboard.v2.activity.action.status_changed': 'Status changed —',
        'dashboard.v2.activity.action.approved': 'Approved',
        'dashboard.v2.activity.action.submitted': 'Submitted for review',
        'dashboard.v2.activity.action.access_modified': 'Access modified on',
        'dashboard.v2.activity.action.reviewed': 'Reviewed',
        'dashboard.v2.activity.action.published': 'Published',
        'dashboard.v2.activity.action.rejected': 'Rejected',
        'dashboard.v2.activity.action.returned_for_changes': 'Returned for changes:',
        'dashboard.v2.activity.action.archived': 'Archived',
        'dashboard.v2.entity.knowledge_asset': 'Knowledge Asset',
        'dashboard.v2.entity.process': 'Process',
        'dashboard.v2.entity.task': 'Task',
        'dashboard.v2.entity.actor': 'User',
        'dashboard.v2.entity.strategy': 'Strategy',
        'dashboard.v2.entity.objective': 'Objective',
        'dashboard.v2.entity.strategy_candidate': 'Strategy Candidate',
        'dashboard.v2.entity.strategy_review': 'Strategy Review',
        'dashboard.v2.entity.feedback': 'Feedback',
        'dashboard.v2.entity.feedback_promotion': 'Feedback Promotion',
        'dashboard.v2.entity.improvement_action': 'Improvement Action',
        'dashboard.v2.entity.audit_input': 'Audit Input',
        'dashboard.v2.entity.unknown': 'Item',
        'dashboard.v2.whats_new.title': "What's new this week",
        'dashboard.v2.whats_new.empty': 'No new items published this week.',
        'dashboard.v2.whats_new.view_all': 'View all →',
        'knowledge_audit.intro.title': 'Knowledge Audit',
        'knowledge_audit.intro.subtitle': "Assess your organization's knowledge health. Identify gaps, risks, and areas to improve.",
        'knowledge_audit.empty.audit_inputs': 'No audit signals detected yet. As you capture knowledge assets and run searches, audit signals will appear here automatically.',
        'knowledge_audit.km_map.empty_state': 'No knowledge map entries yet. Map your critical knowledge domains to processes to identify what needs to be captured.',
        'knowledge_audit.risk.empty_state': 'No risks registered yet. Add knowledge risks to track and mitigate them.',
        'knowledge_audit.questionnaire.intro': "Rate your organization's KM maturity on each dimension. Results help prioritize improvement actions.",
        'knowledge_audit.group.coverage_gaps': 'Coverage & Gaps',
        'knowledge_audit.group.search_retrieval': 'Search & Retrieval',
        'knowledge_audit.group.governance_quality': 'Governance & Quality',
        'knowledge_audit.audit.health.label': 'Knowledge Health Score',
        'knowledge_audit.audit.health.healthy': 'Healthy',
        'knowledge_audit.audit.health.attention': 'Needs attention',
        'knowledge_audit.audit.health.critical': 'Action required',
        'knowledge_audit.audit.recommendations.empty': 'No recommended actions for this selection.',
        'model.intro.title': 'Content Workshop',
        'model.intro.subtitle': 'Create and manage processes, knowledge assets, and use guided wizards for structured capture.',
        'model.processes.page_title': 'Processes',
        'model.processes.page_subtitle': 'Create and edit business process definitions with tasks, actors, and governance.',
        'model.knowledge_assets.page_title': 'Knowledge Assets',
        'model.knowledge_assets.page_subtitle': 'Manage decision records, knowledge articles, procedures, FAQs, checklists, and lessons learned.',
        'model.capture_wizard.page_title': 'Capture Wizard',
        'model.capture_wizard.page_subtitle': 'Step-by-step guided creation of a new knowledge asset.',
        'model.process_wizard.page_title': 'Process Wizard',
        'model.process_wizard.page_subtitle': 'Step-by-step guided creation of a new business process with tasks and governance.',
        'visualize.intro.title': 'Visualizations',
        'visualize.intro.subtitle': 'Explore process flows, organizational maps, and detailed read views of your knowledge assets.',
        'visualize.empty.process_flow': '📊  Select a process and click Load to view its flow diagram.',
        'visualize.empty.interactions': '🔗  Select a process to visualize task interactions and handoffs.',
        'insights.intro.title': 'Reports & Evidence',
        'insights.intro.subtitle': 'Track performance, review trends, and prepare audit evidence.',
        'insights.kpi.empty': 'No performance data recorded yet. Use the Record KPI button to start tracking your indicators.',
        'insights.review.empty': 'No monthly reviews completed yet. Start your first review to track progress over time.',
        'insights.evp.intro': 'Track which evidence artefacts are in place for audit readiness. Check items as you complete them and add references.',
        # Reports & Evidence v2: tab introductions
        'reports.v2.tab.reports.intro': 'Identify workflow bottlenecks and high-load actors. Use this to balance team workload and reduce single points of failure.',
        'reports.v2.tab.monthly_review.intro': 'At-a-glance health metrics for the last 30/90 days. Generate evidence packs and snapshots for compliance reviews.',
        'reports.v2.tab.analysis.intro': 'Visualize knowledge handoffs between actors and processes. Identify communication patterns and process complexity.',
        'reports.v2.tab.kpi_dashboard.intro': 'Track KPI performance against targets over time. Record monthly readings to monitor progress.',
        'reports.v2.tab.review_log.intro': 'Log periodic governance reviews. Document decisions, scope, and outcomes for audit traceability.',
        'reports.v2.tab.evidence_pack.intro': 'Track completion of governance requirements. Required for ISO 30401 / ISO 9001 audit readiness.',
        # Reports tab: bottleneck card titles & summaries
        'reports.v2.card.top_in': 'Most In-Demand Person',
        'reports.v2.card.top_out': 'Most Frequent Hand-Off Maker',
        'reports.v2.card.top_central': 'Most Connected Person',
        'reports.v2.summary.many_depend': 'Many tasks route TO this person.',
        'reports.v2.summary.hands_off': 'Frequently passes work TO others.',
        'reports.v2.summary.highly_connected': 'Both receives and gives many handoffs.',
        # Reports tab: bottleneck help dialog
        'reports.v2.bottlenecks.help.title': 'What is a bottleneck?',
        'reports.v2.bottlenecks.help.heading': 'What is a bottleneck?',
        'reports.v2.bottlenecks.help.body': (
            "A bottleneck is a person whose workload could slow down processes "
            "if they're unavailable.\n\n"
            "In = how often they receive tasks (work flowing in)\n"
            "Out = how often they pass work to others\n"
            "Score = combined load indicator\n\n"
            "Use this view to:\n"
            "- Identify single points of failure\n"
            "- Plan backup coverage\n"
            "- Balance workload across the team\n\n"
            "Recommendation actions appear below based on actual data."
        ),
        'reports.v2.bottlenecks.help.tooltip': 'Click for an explanation of bottlenecks, In, Out, and Score.',
        # Monthly Review: KPI card titles and sublabels
        'reports.v2.kpi.success.title': 'Search Success Rate (last 30 days)',
        'reports.v2.kpi.success.sub': 'Target: 70% | Window: last 30 days',
        'reports.v2.kpi.retrieval.title': 'Median Retrieval Time (last 30 days)',
        'reports.v2.kpi.retrieval.sub': 'Target: under 5s | Window: last 30 days',
        'reports.v2.kpi.freshness.title': 'Freshness Rate (last 30 days)',
        'reports.v2.kpi.freshness.sub': 'Target: 90% | Window: last 30 days',
        'reports.v2.kpi.throughput.title': 'Validation Throughput (last 90 days)',
        'reports.v2.kpi.throughput.sub': 'Target: under 7 days | Window: last 90 days',
        'reports.v2.kpi.retrieval_type.title': 'Median Retrieval Time by Type',
        'reports.v2.kpi.retrieval_type.value': 'P {p} · A {a} · K {k}',
        'reports.v2.kpi.retrieval_type.sub': 'Process / ADR (Decision Record) / Knowledge Article',
        'reports.v2.kpi.ka_helpful.title': 'Knowledge Article Helpfulness Rate (last 30 days)',
        'reports.v2.kpi.ka_helpful.sub': 'Target: 80% | Window: last 30 days',
        # Monthly Review: status badges
        'reports.v2.badge.above_target': 'Above target',
        'reports.v2.badge.below_target': 'Below target',
        'reports.v2.badge.meeting_target': 'Meeting target',
        'reports.v2.badge.fast': 'Within target',
        'reports.v2.badge.too_slow': 'Above target — too slow',
        # Monthly Review: retrieval breakdown section
        'reports.v2.retrieval_breakdown.title': 'Median Retrieval Time by Type',
        'reports.v2.retrieval_breakdown.process': 'Process',
        'reports.v2.retrieval_breakdown.adr': 'ADR (Decision Record)',
        'reports.v2.retrieval_breakdown.ka': 'Knowledge Article',
        # Monthly Review: trend chart
        'reports.v2.trend.title': 'Performance Trend (last 6 months)',
        'reports.v2.trend.placeholder': 'Trend will appear once monthly snapshots are available.',
        'reports.v2.trend.error': 'Could not render trend chart: {error}',
        'reports.v2.trend.legend.success': 'Search success',
        'reports.v2.trend.legend.freshness': 'Freshness',
        'reports.v2.trend.legend.ka_helpful': 'KA helpfulness',
        # Monthly Review: export menu
        'reports.v2.export.title': 'Export',
        'reports.v2.export.menu': 'Export ▼',
        'reports.v2.export.gov_csv': 'Export Governance Compliance Snapshot (CSV)',
        # Monthly Review: data coverage tooltip
        'reports.v2.coverage.tooltip': 'Based on {n} data points covering the last 30 days (search responses: {r}, retrieval samples: {q}, KA feedback: {k}).',
        # Analysis tab: complexity column tooltips & help dialog
        'reports.v2.complexity.col.length.tooltip': 'Number of tasks in the process',
        'reports.v2.complexity.col.distinct_actors.tooltip': 'Number of different people involved',
        'reports.v2.complexity.col.handoffs.tooltip': 'Number of times work passes between actors',
        'reports.v2.complexity.help.title': 'How to read process complexity',
        'reports.v2.complexity.help.heading': 'Process Complexity',
        'reports.v2.complexity.help.body': (
            "Process complexity scores help identify processes that may be inefficient or risky:\n\n"
            "- High length + few actors = bottleneck risk\n"
            "- High handoffs + many actors = coordination overhead\n"
            "- Long, complex processes are good candidates for review"
        ),
        'reports.v2.complexity.help.tooltip': 'Click to learn how to read complexity scores.',
        # KPI Dashboard summary cards
        'reports.v2.kpi.summary.best.title': 'Best performing metric',
        'reports.v2.kpi.summary.worst.title': 'Worst performing metric',
        'reports.v2.kpi.summary.improved.title': 'Most improved this period',
        'reports.v2.kpi.summary.no_data': 'No data yet',
        'reports.v2.kpi.summary.value_fmt': 'Current: {actual:.2f}{unit} · Target: {target:.2f}{unit}',
        'reports.v2.kpi.summary.gap_fmt': 'Current: {actual:.2f}{unit} · Target: {target:.2f}{unit} (gap {gap:+.2f})',
        'reports.v2.kpi.summary.improved_fmt': '{prev:.2f} → {curr:.2f}{unit} (+{delta:.2f})',
        'reports.v2.kpi.trend.title': 'KPI Trend (last 6 periods)',
        'reports.v2.kpi.trend.placeholder': 'Trend will appear once at least two periods of data exist.',
        'reports.v2.kpi.trend.error': 'Could not render trend chart: {error}',
        'reports.v2.kpi.trend.x_label': 'Period',
        'reports.v2.kpi.trend.y_label': 'Value',
        # Review Log: filters, view, timeline, summary
        'reports.v2.review.filter.period': 'Period:',
        'reports.v2.review.filter.scope': 'Scope:',
        'reports.v2.review.filter.reviewer': 'Reviewer:',
        'reports.v2.review.filter.reset': 'Reset filters',
        'reports.v2.review.view.table': 'Table',
        'reports.v2.review.view.timeline': 'Timeline',
        'reports.v2.review.col.summary': 'Quick summary',
        'reports.v2.review.timeline.entry_title': '{period} · {reviewer}',
        'reports.v2.review.timeline.created_fmt': 'Created: {created}',
        'reports.v2.review.timeline.scope_label': 'Scope:',
        'reports.v2.review.timeline.view_full': 'View full review',
        'reports.v2.review.section.basics': '1. Period & Scope',
        'reports.v2.review.section.results': '2. Results & Issues',
        'reports.v2.review.section.decisions': '3. Decisions & Actions',
        'reports.v2.review.section.followup': '4. Follow-up',
        # Evidence Pack: groups, status, help
        'reports.v2.evp.group.strategy': 'Strategy & Governance',
        'reports.v2.evp.group.assets': 'Asset Management',
        'reports.v2.evp.group.operations': 'Operations & Reviews',
        'reports.v2.evp.group.compliance': 'Compliance & Quality',
        'reports.v2.evp.status_fmt': 'Evidence Pack Status: {satisfied} / {total} complete',
        'reports.v2.evp.status.complete': '✓ Complete',
        'reports.v2.evp.status.pending': '○ Pending',
        'reports.v2.evp.col.status': 'Status',
        'reports.v2.evp.action.mark_complete': 'Mark complete',
        'reports.v2.evp.help.title': 'Evidence required',
        'reports.v2.evp.help.tooltip': 'What evidence is required?',
        'reports.v2.evp.save_hint': 'Changes are not stored until you save.',
        'reports.v2.evp.help.scope_objectives': 'Documentation showing leadership approval of KM scope, target outcomes, and success criteria. Examples: signed strategy document, approval email, board minutes.',
        'reports.v2.evp.help.governance_raci': 'A RACI/role matrix for KM governance plus minutes from at least one governance review meeting.',
        'reports.v2.evp.help.strategy': 'Active KM strategy document listing measurable objectives, KPIs, owners, and target dates.',
        'reports.v2.evp.help.inventory': 'A current register/map of knowledge assets: type, owner, status, and review cadence.',
        'reports.v2.evp.help.bpmn_sop': 'At least one process documented as BPMN diagram or SOP, with tasks and actors mapped.',
        'reports.v2.evp.help.capture': 'Evidence that capture templates or the capture wizard are being used (e.g. recent drafts).',
        'reports.v2.evp.help.published': 'At least one published asset: Knowledge Article, ADR, SOP, FAQ, AAR, or checklist.',
        'reports.v2.evp.help.validation': 'Records of reviewer assignments, approvals, and validation outcomes for at least one asset.',
        'reports.v2.evp.help.search': 'Search query logs and feedback indicating users are finding and using assets.',
        'reports.v2.evp.help.kpi_actuals': 'Recorded KPI actuals for at least one period, with associated targets.',
        'reports.v2.evp.help.monthly_review': 'A completed monthly review entry with scope, decisions, and actions captured.',
        # Reports & Evidence: detailed help popups (PART 1-6)
        'reports.help.tooltip.click': 'Click for more details',
        # PART 1: Reports tab
        'reports.help.bottlenecks.title': 'What is a bottleneck?',
        'reports.help.bottlenecks.body': (
            "A bottleneck is a person whose workload could slow down processes "
            "if they're unavailable.\n\n"
            "In = how often they receive tasks (work flowing in)\n"
            "Out = how often they pass work to others\n"
            "Score = combined load indicator\n\n"
            "Use this view to:\n"
            "- Identify single points of failure\n"
            "- Plan backup coverage\n"
            "- Balance workload across the team"
        ),
        'reports.help.card.top_in.title': 'Most In-Demand Person',
        'reports.help.card.top_in.body': (
            "This person receives many task handoffs. They might become a workflow "
            "bottleneck if unavailable.\n\n"
            "Consider documenting their work and having backup coverage so the team "
            "can keep moving when they are out."
        ),
        'reports.help.card.top_out.title': 'Most Frequent Hand-Off Maker',
        'reports.help.card.top_out.body': (
            "This person frequently routes work to others. They're often a "
            "coordinator or middle layer.\n\n"
            "Look at whether their handoffs add value or can be automated to reduce "
            "coordination overhead."
        ),
        'reports.help.card.top_central.title': 'Most Connected Person',
        'reports.help.card.top_central.body': (
            "This person is highly connected — both receiving and sending many "
            "handoffs.\n\n"
            "They may be a key knowledge holder or workflow hub. Make sure their "
            "knowledge is captured and shared so it isn't a single point of failure."
        ),
        'reports.help.recommendations.label': 'Recommendations details',
        'reports.help.recommendations.title': 'How recommendations are generated',
        'reports.help.recommendations.body': (
            "Recommendations come from analyzing actor workload patterns:\n\n"
            "- High In count → suggests delegation or backup\n"
            "- High Out count → suggests automation review\n"
            "- Outlier patterns → suggests workflow review\n\n"
            "These are guidelines, not rules. Apply judgment based on your team's context."
        ),
        # PART 2: Monthly Review tab
        'reports.help.monthly.kpi_summary.title': 'About Performance Indicators',
        'reports.help.monthly.kpi_summary.body': (
            "These KPIs measure the health of your knowledge management system "
            "over recent periods.\n\n"
            "Each card shows:\n"
            "- Metric name and the time window (30 days or 90 days)\n"
            "- Current value compared to target\n"
            "- Status: Good (target met), Bad (below target), or Info (no target set)\n\n"
            "Click each metric for trend details."
        ),
        'reports.help.monthly.success.title': 'Search Success Rate',
        'reports.help.monthly.success.body': (
            "Percentage of searches that returned results the user found useful "
            "(clicked or marked helpful).\n\n"
            "Target: 70%+ — Indicates findability is good.\n"
            "Below 70% — Investigate metadata gaps and search terms.\n\n"
            "Source: Search interactions over the last 30 days."
        ),
        'reports.help.monthly.retrieval.title': 'Median Retrieval Time',
        'reports.help.monthly.retrieval.body': (
            "Time between starting a search and opening a result.\n\n"
            "Target: Under 5 seconds — Quick decisions.\n"
            "Above 5s — Search may be slow or results unclear.\n"
            "Above 15s — Investigate UI or content quality."
        ),
        'reports.help.monthly.freshness.title': 'Freshness Rate',
        'reports.help.monthly.freshness.body': (
            "Percentage of published assets reviewed within their scheduled review period.\n\n"
            "Target: 90%+ — Knowledge stays current.\n"
            "Below 90% — Schedule review of outdated items."
        ),
        'reports.help.monthly.throughput.title': 'Validation Throughput',
        'reports.help.monthly.throughput.body': (
            "Average days from draft submission to publication.\n\n"
            "Lower is better — faster review cycles.\n"
            "Above 7 days — investigate review bottlenecks."
        ),
        'reports.help.monthly.retrieval_type.title': 'Median Retrieval by Type',
        'reports.help.monthly.retrieval_type.body': (
            "Compares retrieval time across asset types:\n\n"
            "- Process — usually longer (more content)\n"
            "- Decision Record — should be fast\n"
            "- Knowledge Article — should be fast\n\n"
            "Significant differences indicate metadata or UI issues."
        ),
        'reports.help.monthly.ka_helpful.title': 'Knowledge Article Helpfulness Rate',
        'reports.help.monthly.ka_helpful.body': (
            "Percentage of Knowledge Articles users marked Helpful vs Not helpful.\n\n"
            "Target: 80%+ helpful.\n"
            "Lower indicates content quality or relevance issues."
        ),
        'reports.help.monthly.recommendations.title': 'About recommendations',
        'reports.help.monthly.recommendations.body': (
            "Recommendations are auto-generated based on metric thresholds:\n\n"
            "- Below target metrics trigger improvement suggestions\n"
            "- Pattern anomalies trigger investigation prompts\n"
            "- Compliance gaps trigger evidence pack reminders\n\n"
            "Use these as starting points, not mandates. Click each recommendation "
            "to navigate to the relevant action."
        ),
        'reports.help.monthly.coverage.title': 'Data Coverage',
        'reports.help.monthly.coverage.body': (
            "Metrics are calculated from available data in the system.\n\n"
            "If counts are very low, metrics may not be statistically reliable. "
            "Encourage team usage to improve data quality."
        ),
        'reports.help.monthly.coverage.body_fmt': (
            "Metrics are calculated from available data in the system:\n\n"
            "- Search responses (30d): {r} — search interactions logged\n"
            "- Retrieval samples (30d): {q} — opened items measured\n"
            "- Knowledge Article feedback (30d): {k} — feedback submissions\n\n"
            "If counts are very low, metrics may not be statistically reliable. "
            "Encourage team usage to improve data quality."
        ),
        'reports.help.monthly.coverage.tooltip': 'Click for details on the data backing these metrics.',
        # PART 3: Analysis tab
        'reports.help.analysis.heatmap.title': 'Reading the Heatmap',
        'reports.help.analysis.heatmap.body': (
            "This heatmap shows how often work passes from one person (row) to "
            "another (column).\n\n"
            "How to read it:\n"
            "- Darker color = more handoffs\n"
            "- Diagonal cells = self-loops (same person handling consecutive steps)\n"
            "- Empty cells = no handoffs between those people\n\n"
            "What to look for:\n"
            "- Bright row = person who hands off to many others (coordinator)\n"
            "- Bright column = person who receives many handoffs (potential bottleneck)\n"
            "- Dense diagonals = isolated workflows\n"
            "- Scattered patterns = healthy collaboration"
        ),
        'reports.help.analysis.pairs.title': 'About interaction pairs',
        'reports.help.analysis.pairs.body': (
            "Pairs of people who frequently exchange work in the same processes.\n\n"
            "High counts indicate:\n"
            "- Tight coordination — usually good\n"
            "- Single relationship dependency — risky if one person leaves\n"
            "- Specialized teams — review if handoffs add value\n\n"
            "Click 'Examples' to see which processes generate these handoffs."
        ),
        # PART 4: KPI Dashboard tab
        'reports.help.kpi_dashboard.title': 'About the KPI Dashboard',
        'reports.help.kpi_dashboard.body': (
            "Track Performance Indicators (KPIs) over time. Each row shows one "
            "period's reading for one metric.\n\n"
            "Workflow:\n"
            "1. Define KPIs in the Strategy page (Performance Indicator Targets tab)\n"
            "2. Record actual readings here each review period\n"
            "3. The Gap column shows distance from target — negative means below target\n\n"
            "Color coding:\n"
            "- Red rows: actual is significantly below target\n"
            "- White rows: at or near target\n"
            "- Green rows: exceeding target"
        ),
        'reports.help.kpi_dashboard.filter_period.title': 'Period filter',
        'reports.help.kpi_dashboard.filter_period.body': (
            "Select a specific reporting period to filter the table. "
            "Periods follow YYYY-MM format."
        ),
        'reports.help.kpi_dashboard.filter_metric.title': 'Metric filter',
        'reports.help.kpi_dashboard.filter_metric.body': (
            "Filter to show only readings for a specific metric. Useful for trend analysis."
        ),
        'reports.help.kpi_dashboard.record_button.title': 'Record Performance Indicator',
        'reports.help.kpi_dashboard.record_button.body': (
            "Open a form to record a new KPI reading. You'll need: period, metric, "
            "actual value, and optional notes."
        ),
        # PART 5: Review Log tab
        'reports.help.review_log.title': 'About the Review Log',
        'reports.help.review_log.body': (
            "Documents periodic governance reviews held by the KM team.\n\n"
            "What to log:\n"
            "- Quarterly KM strategy reviews\n"
            "- Monthly KPI reviews\n"
            "- Department-level knowledge audits\n"
            "- Special review meetings\n\n"
            "For each entry, capture: period, scope, reviewer, top findings.\n\n"
            "This log provides traceability for audits and shows governance is active."
        ),
        'reports.help.review_log.new_button.title': 'New Review',
        'reports.help.review_log.new_button.body': (
            "Create a new review log entry. You'll be prompted for period, scope, "
            "top findings, and any actions resulting from the review."
        ),
        # PART 6: Evidence Pack tab — overview
        'reports.help.evp.overview.title': 'About the Evidence Pack',
        'reports.help.evp.overview.body': (
            "This is your audit-readiness checklist for ISO 30401 (KM management) "
            "compliance.\n\n"
            "Each requirement represents a piece of evidence auditors look for. "
            "Check off each item as you complete it, and link to the supporting "
            "documents.\n\n"
            "When all 11 requirements are met, your KM system is audit-ready.\n\n"
            "Save your progress regularly — items are checked individually, not "
            "all at once."
        ),
        # PART 6: Evidence Pack tab — per-requirement detailed help
        'reports.help.evp.scope_objectives.title': 'Approved KM scope and objectives',
        'reports.help.evp.scope_objectives.body': (
            "Required evidence: Documentation showing leadership has formally "
            "approved your KM strategy, scope, and target outcomes.\n\n"
            "Examples of acceptable evidence:\n"
            "- Signed KM strategy document\n"
            "- Board or steering committee minutes approving the strategy\n"
            "- Email approval from senior management\n"
            "- Strategy document with approval signatures\n\n"
            "Where to find this: Strategy page → Strategy Editor tab → Activate strategy."
        ),
        'reports.help.evp.governance_raci.title': 'Governance roles/RACI Responsibility Matrix + meeting minutes',
        'reports.help.evp.governance_raci.body': (
            "Required evidence: A RACI matrix (Responsible, Accountable, Consulted, "
            "Informed) for KM activities plus minutes from at least one recent "
            "governance review meeting.\n\n"
            "Examples of acceptable evidence:\n"
            "- RACI matrix spreadsheet for KM activities\n"
            "- Governance committee meeting minutes\n"
            "- Org chart with KM roles assigned\n"
            "- Documented KM steward / curator responsibilities\n\n"
            "Where to find this: Review & Approve page → Governance Meetings tab."
        ),
        'reports.help.evp.strategy.title': 'KM strategy with measurable objectives and Performance Indicators (KPIs)',
        'reports.help.evp.strategy.body': (
            "Required evidence: An active KM strategy with at least one measurable "
            "objective and KPI per priority area.\n\n"
            "Examples of acceptable evidence:\n"
            "- KM strategy document with SMART objectives\n"
            "- Performance Indicator Targets list (with target values and dates)\n"
            "- Annual KM plan with measurable outcomes\n\n"
            "Where to find this: Strategy page → Performance Indicator Targets tab."
        ),
        'reports.help.evp.inventory.title': 'Knowledge inventory / asset register',
        'reports.help.evp.inventory.body': (
            "Required evidence: A current register or map of knowledge assets "
            "showing type, owner, status, and review cadence.\n\n"
            "Examples of acceptable evidence:\n"
            "- Knowledge inventory spreadsheet or database\n"
            "- Knowledge map / mind map of domains\n"
            "- Asset register with metadata (type, owner, sensitivity, review date)\n\n"
            "Where to find this: Knowledge Audit page or Knowledge Assets list."
        ),
        'reports.help.evp.bpmn_sop.title': 'At least one documented process (BPMN / SOP)',
        'reports.help.evp.bpmn_sop.body': (
            "Required evidence: At least one business process documented as a BPMN "
            "diagram or SOP, with tasks and actors mapped.\n\n"
            "Examples of acceptable evidence:\n"
            "- Process diagram in BPMN format\n"
            "- Standard Operating Procedure document\n"
            "- Step-by-step workflow with assigned roles\n\n"
            "Where to find this: Model page → Process Wizard or Visualizations page."
        ),
        'reports.help.evp.capture.title': 'Knowledge capture in progress',
        'reports.help.evp.capture.body': (
            "Required evidence: Active use of capture templates or the capture "
            "wizard, with at least one recent draft as proof.\n\n"
            "Examples of acceptable evidence:\n"
            "- Drafts created in the Capture Wizard\n"
            "- Knowledge Article templates filled out\n"
            "- After-Action Review templates with content\n\n"
            "Where to find this: Capture Wizard or My Work → Drafts tab."
        ),
        'reports.help.evp.published.title': 'At least one published knowledge asset',
        'reports.help.evp.published.body': (
            "Required evidence: At least one published asset of any type — "
            "Knowledge Article, Architecture Decision Record (ADR), SOP, FAQ, "
            "After-Action Review (AAR), or Checklist.\n\n"
            "Examples of acceptable evidence:\n"
            "- Published Knowledge Article visible in search\n"
            "- Approved ADR in the decisions library\n"
            "- Published checklist in the assets list\n\n"
            "Where to find this: Knowledge Assets list → filter by status 'Published'."
        ),
        'reports.help.evp.validation.title': 'Review and validation workflow evidence',
        'reports.help.evp.validation.body': (
            "Required evidence: Records showing reviewers were assigned, reviews "
            "were completed, and validation outcomes were captured for at least "
            "one asset.\n\n"
            "Examples of acceptable evidence:\n"
            "- Reviewer assignments visible in the validation queue\n"
            "- Approval / rejection decisions on submitted assets\n"
            "- Comments and feedback recorded during review\n\n"
            "Where to find this: Review & Approve page → Validation Queue tab."
        ),
        'reports.help.evp.search.title': 'Search and retrieval evidence',
        'reports.help.evp.search.body': (
            "Required evidence: Logs showing users searched and opened assets, "
            "ideally with helpfulness feedback.\n\n"
            "Examples of acceptable evidence:\n"
            "- Search query log entries\n"
            "- Click-through events from results\n"
            "- Helpfulness feedback (👍 / 👎) on Knowledge Articles\n\n"
            "Where to find this: Search page activity and Reports & Evidence → "
            "Monthly Review (Search Success Rate, Median Retrieval Time)."
        ),
        'reports.help.evp.kpi_actuals.title': 'KPI actuals recorded against targets',
        'reports.help.evp.kpi_actuals.body': (
            "Required evidence: Recorded KPI actuals for at least one period, "
            "with the corresponding targets.\n\n"
            "Examples of acceptable evidence:\n"
            "- KPI actuals table with period, target, and actual values\n"
            "- Periodic readings logged for each strategic metric\n"
            "- Variance / gap analysis between actual and target\n\n"
            "Where to find this: Reports & Evidence page → Performance "
            "Indicators (KPIs) Dashboard tab."
        ),
        'reports.help.evp.monthly_review.title': 'Monthly review completed and on record',
        'reports.help.evp.monthly_review.body': (
            "Required evidence: A completed monthly governance / KM review entry "
            "covering scope, decisions, improvement actions, and risks.\n\n"
            "Examples of acceptable evidence:\n"
            "- Monthly review log entry with scope and findings\n"
            "- Recorded decisions and improvement actions\n"
            "- Documented risks and escalations\n\n"
            "Where to find this: Reports & Evidence page → Review Log tab → "
            "New Review."
        ),
        # Evidence Pack — Disposal traceability (auto-verified)
        'reports.v2.evp.group.retention_disposal': 'Retention & Disposal (Annex E)',
        'reports.v2.evp.disposal.title': 'Disposal traceability',
        'reports.v2.evp.disposal.action.view_register': 'View Disposal Register',
        'reports.v2.evp.disposal.help.tooltip': 'What this requirement covers',
        'reports.v2.evp.disposal.badge.met': '✓ Met',
        'reports.v2.evp.disposal.badge.partial': '△ Partial',
        'reports.v2.evp.disposal.badge.missing': '✗ Missing',
        'reports.v2.evp.disposal.detail.met_recent': '{recent} disposal(s) in the last 12 months · {audit} audit DISPOSE event(s)',
        'reports.v2.evp.disposal.detail.met_audit_only': 'No recent register entries, but {audit} audit DISPOSE event(s) recorded',
        'reports.v2.evp.disposal.detail.partial': '{total} historical disposal(s); none in the last 12 months — active practice has lapsed',
        'reports.v2.evp.disposal.detail.missing': 'No disposal records found in the Disposal Register or audit log',
        'reports.v2.evp.disposal.source_note': 'Auto-verified from the disposal_register table and the audit log (action=DISPOSE).',
        'reports.help.evp.disposal_traceability.title': 'Disposal traceability',
        'reports.help.evp.disposal_traceability.body': (
            "Public-sector record disposal must be auditable per Annex E and "
            "ISO 27001 §A.8.10. The Evidence Pack confirms the Disposal "
            "Register is in active use (entries within the last 12 months) "
            "and that disposals are logged in the audit trail.\n\n"
            "Status logic:\n"
            "- Met — at least one Disposal Register entry in the last 12 months "
            "OR at least one audit log DISPOSE event ever recorded.\n"
            "- Partial — historical disposal entries exist but none in the last "
            "12 months (active disposal practice has lapsed).\n"
            "- Missing — no disposal records anywhere.\n\n"
            "Data sources:\n"
            "- disposal_register table (formal disposal records with approver and reason)\n"
            "- audit_log filtered by action='DISPOSE' (every disposal action emits a "
            "DISPOSE audit entry)\n\n"
            "Where to find this: Administration → Disposal Register tab."
        ),
        'sharing.intro.title': 'Sharing & Culture',
        'sharing.intro.subtitle': 'Build a knowledge-sharing culture. Manage onboarding, contribution routines, communities of practice, feedback, and recognition.',
        'governance.intro.title': 'Review & Approve',
        'governance.intro.subtitle': 'Review submitted items, approve publications, track periodic reviews, and record governance decisions.',
        'governance.validation.empty': 'No items waiting for review. All submissions have been processed.',
        'governance.review.empty': 'No periodic reviews scheduled. Published items with review frequencies will appear here.',
        'governance.decisions.empty': 'No governance decisions recorded yet. Record decisions to maintain an audit trail.',
        'governance.meetings.empty': 'No governance meetings recorded yet.',
        'governance.raci.intro': 'The RACI matrix defines who is Responsible, Accountable, Consulted, and Informed for each KM activity.',
        'admin.intro.title': 'Administration',
        'admin.intro.subtitle': 'Manage team members, review system activity, configure settings, track asset disposal, and monitor security.',
        'admin.audit.empty': 'No activity recorded yet. System actions will appear here as users interact with the application.',
        'admin.disposal.empty': 'No asset disposals recorded. When retired assets are formally disposed, records will appear here.',
        'admin.security.access_log.empty': 'No access events logged yet. Access to confidential and restricted items is logged automatically.',
        'admin.security.legal.empty': 'No legal handling decisions recorded. Publication and communication decisions will appear here.',
        'admin.employees.intro': 'Manage team members, assign roles, and configure access groups.',
        'strategy.intro.title': 'KM Strategy',
        'strategy.intro.subtitle': 'Define objectives, prioritize knowledge domains, plan your roadmap, and track performance targets.',
        'framework.badge.info': 'Info',
        'framework.badge.good': 'Good',
        'framework.badge.warning': 'Warning',
        'framework.badge.action': 'Action needed',
        'framework.needs_attention': 'Needs attention: —',
        'framework.recommendation': 'Recommendation: —',
        'framework.action.open': 'Open',
        'framework.action.secondary': 'Action 2',
        'framework.action.open_relevant': 'Open relevant page',
        'home.link.open_knowledge_assets': 'Open Knowledge Assets',
        'home.link.open_process_form': 'Open Model → Process Form',
        'home.link.open_sharing': 'Open Sharing & Culture',
        'common.action.save': 'Save',
        'common.action.cancel': 'Cancel',
        'common.action.add': 'Add',
        'common.action.update': 'Update',
        'common.action.delete': 'Delete',
        'common.action.refresh': 'Refresh',
        'common.action.close': 'Close',
        'common.yes': 'Yes',
        'common.no': 'No',
        'common.label.resolution': 'Resolution',
        'common.error.admin_only': 'Only administrators can perform this action.',
        'common.dialog.validation_title': 'Validation',
        'common.dialog.input_title': 'Input',
        'common.dialog.confirm_title': 'Confirm',
        'common.dialog.warning_title': 'Warning',
        'common.dialog.info_title': 'Info',
        'common.dialog.error_title': 'Error',
        'common.weekday.short.mo': 'Mo',
        'common.weekday.short.tu': 'Tu',
        'common.weekday.short.we': 'We',
        'common.weekday.short.th': 'Th',
        'common.weekday.short.fr': 'Fr',
        'common.weekday.short.sa': 'Sa',
        'common.weekday.short.su': 'Su',
        'common.msg.request_access_group': 'Contact Admin to add you to access group: {group}',
        'common.field.name': 'Name',
        'common.field.name_colon': 'Name:',
        'common.field.position': 'Position',
        'common.field.position_colon': 'Position:',
        'common.field.role': 'Role',
        'common.field.role_colon': 'Role:',
        'process.field.department_plain': 'Department',
        'process.field.institution_plain': 'Institution',
        'process.field.status': 'Status:',
        'process.field.version': 'Version:',
        'process.field.owner': 'Owner:',
        'process.field.validator': 'Validator:',
        'process.field.effective_date': 'Effective Date (YYYY-MM-DD):',
        'process.field.review_frequency': 'Review Frequency (months):',
        'process.field.next_review_date': 'Next Review Date:',
        'process.field.institution': 'Institution:',
        'process.field.department': 'Department:',
        'process.field.classification': 'Classification:',
        'process.field.access_group': 'Access Group:',
        'employees.title': 'Employees',
        'employees.details': 'Employee Details',
        'employees.access_groups': 'Access Groups (comma-separated):',
        'employees.permission.add': 'Only Admin can add employees.',
        'employees.permission.update': 'Only Admin can update employees.',
        'employees.permission.delete': 'Only Admin can delete employees.',
        'employees.validation.name_required': 'Name required',
        'employees.confirm.delete': 'Delete employee?',
        'task_editor.title.edit': 'Edit Task',
        'task_editor.title.add': 'Add Task',
        'task_editor.field.employee': 'Employee:',
        'task_editor.field.category': 'Category:',
        'task_editor.field.subtype': 'Subtype:',
        'task_editor.field.classification': 'Classification:',
        'task_editor.field.access_group': 'Access Group:',
        'task_editor.field.label': 'Label:',
        'task_editor.validation.label_required': 'Task label is required.',
        'task_editor.validation.access_group_required': 'Access group is required for Confidential/Restricted.',
        'common.msg.action_unavailable': 'This action is currently unavailable.',
        'common.msg.action_unavailable_with_name': '{action} is unavailable. {detail}',
        'common.msg.stale_action': '{action} is no longer available because this item changed. Refresh and try again.',
        'common.msg.item_missing': '{kind} #{entity_id} is no longer available. Refresh and try again.',
        'common.msg.access_denied_detail': 'You do not have access to this item.',
        'common.msg.access_denied': 'Access denied. {detail}',
        'user_guide.title': 'User Guide',
        'user_guide.subtitle': 'A role-aware in-app guide for understanding what this system is, how the lifecycle works, and what to do next.',
        'user_guide.refresh': 'Refresh Guide',
        'user_guide.section1.title': '1) What this application is',
        'user_guide.section1.p1': 'This application is a governed knowledge and process management workspace.',
        'user_guide.section1.p2': 'It connects authoring, governance decisions, consultation, and evidence tracking.',
        'user_guide.section1.p3': 'You are currently acting as {role}, so this guide emphasizes role-relevant actions.',
        'user_guide.section2.title': '2) Your current role',
        'user_guide.section2.current_role': 'Current acting role: {role}',
        'user_guide.section3.title': '3) What you can do (and what you cannot do)',
        'user_guide.section3.can': 'You can',
        'user_guide.section3.cannot': 'You cannot',
        'user_guide.section4.title': '4) Pages available to you and what each page means',
        'user_guide.section4.intro': 'These are the top-level pages available for your acting role.',
        'user_guide.section5.title': '5) How the main workflow works',
        'user_guide.section5.intro': 'Core lifecycle: Draft → Under Review → Published, with loops for Request Changes and New Version.',
        'user_guide.section5.role_emphasis': 'Role-specific workflow emphasis for {role}:',
        'user_guide.section6.title': '6) Important concepts explained',
        'user_guide.section7.title': '7) Practical how-to guidance for your role',
        'user_guide.section7.queues': 'Queues and surfaces to pay close attention to:',
        'user_guide.section7.steps': 'Practical steps:',
        'user_guide.section8.title': '8) Where to go first — recommended next actions',
        'user_guide.section8.intro': 'Use these quick links to jump to role-relevant pages.',
        'user_guide.page.home': 'Operational overview with snapshot metrics, issues, and quick actions.',
        'user_guide.page.framework': 'Lifecycle map across capture, governance, use, review, and improvement.',
        'user_guide.page.user_guide': 'Role-aware in-app guidance and lifecycle explanations.',
        'user_guide.page.knowledge_audit': 'Gap analysis and governance recommendations.',
        'user_guide.page.my_work': 'Role-specific queues and handoffs.',
        'user_guide.page.model': 'Authoring and maintenance space for process and knowledge content.',
        'user_guide.page.visualize': 'Read-oriented views for published process and knowledge content.',
        'user_guide.page.insights': 'Reports and analytics on quality, usage, and governance performance.',
        'user_guide.page.search': 'Discovery surface to find accessible process and knowledge items.',
        'user_guide.page.governance': 'Validation queue and periodic review operations.',
        'user_guide.page.admin': 'Audit evidence and system settings supervision.',
        'user_guide.page.strategy': 'KM strategy planning, priorities, and roadmap governance.',
        'user_guide.page.sharing': 'Onboarding, routines, communities, and recognition practices.',
        'user_guide.page.generic': 'This page supports role-specific lifecycle operations.',
        'user_guide.lifecycle.1.name': 'Draft',
        'user_guide.lifecycle.1.desc': 'Work-in-progress content before formal governance decisions.',
        'user_guide.lifecycle.2.name': 'Under Review',
        'user_guide.lifecycle.2.desc': 'Reviewer validation before publication.',
        'user_guide.lifecycle.3.name': 'Published',
        'user_guide.lifecycle.3.desc': 'Approved baseline content for operational use.',
        'user_guide.lifecycle.4.name': 'Request Changes',
        'user_guide.lifecycle.4.desc': 'Feedback loop to revise and resubmit.',
        'user_guide.lifecycle.5.name': 'New Version / Revision',
        'user_guide.lifecycle.5.desc': 'Controlled improvement from an existing baseline.',
        'user_guide.lifecycle.6.name': 'Periodic Review',
        'user_guide.lifecycle.6.desc': 'Scheduled freshness review for published content.',
        'user_guide.concept.1.name': 'Process', 'user_guide.concept.1.desc': 'Structured operational workflow with governance metadata.',
        'user_guide.concept.2.name': 'Knowledge Asset', 'user_guide.concept.2.desc': 'Reusable supporting knowledge linked to operations.',
        'user_guide.concept.3.name': 'Validation Queue', 'user_guide.concept.3.desc': 'Items awaiting pre-publication decision.',
        'user_guide.concept.4.name': 'Review Calendar', 'user_guide.concept.4.desc': 'Periodic review queue for published items.',
        'user_guide.concept.5.name': 'My Work', 'user_guide.concept.5.desc': 'Role-aware practical action queues.',
        'user_guide.concept.6.name': 'Bookmarks', 'user_guide.concept.6.desc': 'Quick return points for frequently used items.',
        'user_guide.concept.7.name': 'Evidence / Timeline', 'user_guide.concept.7.desc': 'Traceability of lifecycle actions.',
        'user_guide.concept.8.name': 'Access Restrictions', 'user_guide.concept.8.desc': 'Role/visibility controls for pages and actions.',
        'user_guide.concept.9.name': 'Who Acts Next', 'user_guide.concept.9.desc': 'Expected next role or assignee in the lifecycle.',
        'user_guide.concept.10.name': 'Why this is here', 'user_guide.concept.10.desc': 'Keeps decisions explainable and auditable.',
        'user_guide.role.viewer.intro': 'As a Viewer, your mission is to find approved knowledge and use it safely.',
        'user_guide.role.viewer.can_do.1': 'Search and open published content you can access.',
        'user_guide.role.viewer.can_do.2': 'Use Visualize to understand process flow and dependencies.',
        'user_guide.role.viewer.can_do.3': 'Use My Work to revisit bookmarks and recently consulted items.',
        'user_guide.role.viewer.can_do.4': 'Use Insights reports for high-level trends.',
        'user_guide.role.viewer.cannot_do.1': 'Create or edit drafts.',
        'user_guide.role.viewer.cannot_do.2': 'Approve publication or request governance changes.',
        'user_guide.role.viewer.cannot_do.3': 'Access admin settings.',
        'user_guide.role.viewer.workflows.1': 'Consult published baselines and verify they answer operational questions.',
        'user_guide.role.viewer.workflows.2': 'Escalate missing/outdated information to Editors or Reviewers.',
        'user_guide.role.viewer.queues.1': 'Search results and Visualize read surfaces.',
        'user_guide.role.viewer.queues.2': 'My Work bookmarks and recent items.',
        'user_guide.role.viewer.queues.3': 'Insights reports for consultation performance context.',
        'user_guide.role.viewer.how_to.1': 'Start in Search with task-specific terms.',
        'user_guide.role.viewer.how_to.2': 'Open Visualize read views to understand sequence and ownership.',
        'user_guide.role.viewer.how_to.3': 'Bookmark frequently used items for consistency.',
        'user_guide.role.viewer.next_links.1.label': 'Open Search',
        'user_guide.role.viewer.next_links.1.page': 'Search',
        'user_guide.role.viewer.next_links.1.tab': '',
        'user_guide.role.viewer.next_links.2.label': 'Open Visualize',
        'user_guide.role.viewer.next_links.2.page': 'Visualize',
        'user_guide.role.viewer.next_links.2.tab': 'Process Read',
        'user_guide.role.viewer.next_links.3.label': 'Open My Work',
        'user_guide.role.viewer.next_links.3.page': 'My Work',
        'user_guide.role.viewer.next_links.3.tab': '',
        'user_guide.role.editor.intro': 'As an Editor, your mission is to author drafts and bring them to a state ready for review.',
        'user_guide.role.editor.can_do.1': 'Create and edit drafts of Processes, ADRs, and Knowledge Assets.',
        'user_guide.role.editor.can_do.2': 'Submit drafts for review when they meet quality requirements.',
        'user_guide.role.editor.can_do.3': 'Address requested changes returned by Reviewers.',
        'user_guide.role.editor.can_do.4': 'Use Capture and Process Wizards to accelerate drafting.',
        'user_guide.role.editor.cannot_do.1': 'Approve or publish content (Reviewer responsibility).',
        'user_guide.role.editor.cannot_do.2': 'Mark items as periodically reviewed.',
        'user_guide.role.editor.cannot_do.3': 'Access admin settings or deployment controls.',
        'user_guide.role.editor.workflows.1': 'Draft → resolve metadata gaps → submit for review.',
        'user_guide.role.editor.workflows.2': 'Address requested changes promptly to keep flow moving.',
        'user_guide.role.editor.queues.1': 'My drafts and items with requested changes.',
        'user_guide.role.editor.queues.2': 'Capture and Process Wizards for new content.',
        'user_guide.role.editor.queues.3': 'Framework Health to monitor draft quality.',
        'user_guide.role.editor.how_to.1': 'Open My Tasks to see drafts assigned to you.',
        'user_guide.role.editor.how_to.2': 'Use the Process Form to fill metadata, then submit for review.',
        'user_guide.role.editor.how_to.3': 'Resolve requested-changes items first to unblock Reviewers.',
        'user_guide.role.editor.next_links.1.label': 'Open My Tasks',
        'user_guide.role.editor.next_links.1.page': 'My Work',
        'user_guide.role.editor.next_links.1.tab': '',
        'user_guide.role.editor.next_links.2.label': 'Open Process Form',
        'user_guide.role.editor.next_links.2.page': 'Model',
        'user_guide.role.editor.next_links.2.tab': 'Process Form',
        'user_guide.role.editor.next_links.3.label': 'Open Capture Wizard',
        'user_guide.role.editor.next_links.3.page': 'Model',
        'user_guide.role.editor.next_links.3.tab': 'Capture Wizard',
        'user_guide.role.reviewer.intro': 'As a Reviewer, your mission is to validate quality and govern publication of content.',
        'user_guide.role.reviewer.can_do.1': 'Approve or publish drafts that meet quality requirements.',
        'user_guide.role.reviewer.can_do.2': 'Request changes when drafts need rework.',
        'user_guide.role.reviewer.can_do.3': 'Mark published items as periodically reviewed.',
        'user_guide.role.reviewer.can_do.4': 'Inspect evidence and lifecycle timelines for traceability.',
        'user_guide.role.reviewer.cannot_do.1': 'Author drafts from scratch (Editor responsibility).',
        'user_guide.role.reviewer.cannot_do.2': 'Modify role assignments or admin settings.',
        'user_guide.role.reviewer.cannot_do.3': 'Manage deployments.',
        'user_guide.role.reviewer.workflows.1': 'Validate metadata, scope, and content quality before publication.',
        'user_guide.role.reviewer.workflows.2': 'Schedule and complete periodic reviews to keep baselines fresh.',
        'user_guide.role.reviewer.queues.1': 'Validation queue in Review & Approve.',
        'user_guide.role.reviewer.queues.2': 'Periodic review calendar for published items.',
        'user_guide.role.reviewer.queues.3': 'Framework Health for governance signals.',
        'user_guide.role.reviewer.how_to.1': 'Open Review & Approve to triage the validation queue.',
        'user_guide.role.reviewer.how_to.2': 'Approve, request changes, or publish based on quality gates.',
        'user_guide.role.reviewer.how_to.3': 'Use the review calendar to catch up on overdue items.',
        'user_guide.role.reviewer.next_links.1.label': 'Open Review & Approve',
        'user_guide.role.reviewer.next_links.1.page': 'Governance',
        'user_guide.role.reviewer.next_links.1.tab': '',
        'user_guide.role.reviewer.next_links.2.label': 'Open Framework Health',
        'user_guide.role.reviewer.next_links.2.page': 'Framework Health',
        'user_guide.role.reviewer.next_links.2.tab': '',
        'user_guide.role.reviewer.next_links.3.label': 'Open My Tasks',
        'user_guide.role.reviewer.next_links.3.page': 'My Work',
        'user_guide.role.reviewer.next_links.3.tab': '',
        'user_guide.role.admin.intro': 'As an Admin, your mission is to configure the system and keep governance running smoothly.',
        'user_guide.role.admin.can_do.1': 'Manage users, roles, and access policies.',
        'user_guide.role.admin.can_do.2': 'Configure system settings and deployment.',
        'user_guide.role.admin.can_do.3': 'Audit knowledge and view all governance signals.',
        'user_guide.role.admin.can_do.4': 'Override or unblock items when policy permits.',
        'user_guide.role.admin.cannot_do.1': 'Bypass role-based audit trails.',
        'user_guide.role.admin.cannot_do.2': 'Skip lifecycle states for governed entities.',
        'user_guide.role.admin.cannot_do.3': 'Edit content without leaving evidence.',
        'user_guide.role.admin.workflows.1': 'Maintain user/role mappings and access policies.',
        'user_guide.role.admin.workflows.2': 'Monitor framework health and unblock systemic issues.',
        'user_guide.role.admin.queues.1': 'Administration page for user, role, and policy management.',
        'user_guide.role.admin.queues.2': 'Deployment for environment and release controls.',
        'user_guide.role.admin.queues.3': 'Knowledge Audit and Framework Health for system-wide signals.',
        'user_guide.role.admin.how_to.1': 'Open Administration to manage users and roles.',
        'user_guide.role.admin.how_to.2': 'Use Deployment to manage environments and releases.',
        'user_guide.role.admin.how_to.3': 'Run Knowledge Audit periodically to spot blind spots.',
        'user_guide.role.admin.next_links.1.label': 'Open Administration',
        'user_guide.role.admin.next_links.1.page': 'Admin',
        'user_guide.role.admin.next_links.1.tab': '',
        'user_guide.role.admin.next_links.2.label': 'Open Deployment',
        'user_guide.role.admin.next_links.2.page': 'Deployment',
        'user_guide.role.admin.next_links.2.tab': '',
        'user_guide.role.admin.next_links.3.label': 'Open Knowledge Audit',
        'user_guide.role.admin.next_links.3.page': 'Knowledge Audit',
        'user_guide.role.admin.next_links.3.tab': '',
        'user_guide.v2.title': 'User Guide',
        'user_guide.v2.subtitle': 'Everything you need to use ProcessKMS effectively.',
        'user_guide.v2.welcome.title': '\U0001F4D6  Welcome to ProcessKMS',
        'user_guide.v2.welcome.p1': "ProcessKMS helps your organization capture, organize, and share institutional knowledge so it doesn't stay locked in people's heads, scattered emails, or paper archives.",
        'user_guide.v2.welcome.p2': "Whether you're documenting a process, recording a decision, or sharing lessons learned — this app guides you through it step by step.",
        'user_guide.v2.welcome.p3': "You don't need to be a knowledge management expert. The app handles the structure; you focus on the content.",
        'user_guide.v2.lifecycle.title': '\U0001F504  The Knowledge Lifecycle',
        'user_guide.v2.lifecycle.intro': "ProcessKMS follows a six-step cycle. Think of it as the journey your organization's knowledge takes from being identified to being continuously improved.",
        'user_guide.v2.lifecycle.step.1.icon': '\U0001F50E',
        'user_guide.v2.lifecycle.step.1.name': 'Knowledge Audit',
        'user_guide.v2.lifecycle.step.1.desc': "First, you assess what your organization knows — and what it doesn't. The audit identifies critical knowledge, where gaps exist, and what risks come from depending on a few key people.",
        'user_guide.v2.lifecycle.step.2.icon': '\U0001F3AF',
        'user_guide.v2.lifecycle.step.2.name': 'Strategy',
        'user_guide.v2.lifecycle.step.2.desc': "Next, you set direction. What knowledge matters most? Who's accountable? What's the roadmap? The strategy turns audit findings into a plan.",
        'user_guide.v2.lifecycle.step.3.icon': '✏️',
        'user_guide.v2.lifecycle.step.3.name': 'Capture',
        'user_guide.v2.lifecycle.step.3.desc': 'This is where knowledge becomes tangible. You document procedures, write decision records, capture lessons learned. Tacit know-how becomes explicit, reusable assets.',
        'user_guide.v2.lifecycle.step.4.icon': '\U0001F4C2',
        'user_guide.v2.lifecycle.step.4.name': 'Repository',
        'user_guide.v2.lifecycle.step.4.desc': 'Captured knowledge needs to be findable. The repository organizes everything with metadata, classification, and search — so people can locate what they need in seconds, not hours.',
        'user_guide.v2.lifecycle.step.5.icon': '\U0001F91D',
        'user_guide.v2.lifecycle.step.5.name': 'Sharing',
        'user_guide.v2.lifecycle.step.5.desc': 'Knowledge has value only when used. Communities of practice, onboarding routines, and recognition mechanisms make sharing a natural part of daily work.',
        'user_guide.v2.lifecycle.step.6.icon': '\U0001F4C8',
        'user_guide.v2.lifecycle.step.6.name': 'Improvement',
        'user_guide.v2.lifecycle.step.6.desc': "Finally, you measure what's working, identify what's not, and improve continuously. Performance indicators and review cycles keep the system healthy over time.",
        'user_guide.v2.role.title': '\U0001F464  Your Role in the System',
        'user_guide.v2.role.viewer.banner': "You're a Viewer",
        'user_guide.v2.role.viewer.can_title': 'As a Viewer, you can:',
        'user_guide.v2.role.viewer.can.1': '✓ Browse and search published knowledge',
        'user_guide.v2.role.viewer.can.2': '✓ View processes, knowledge articles, decisions, and procedures',
        'user_guide.v2.role.viewer.can.3': '✓ Bookmark items for quick access',
        'user_guide.v2.role.viewer.can.4': '✓ Provide feedback on what’s helpful',
        'user_guide.v2.role.viewer.cannot_title': 'You cannot:',
        'user_guide.v2.role.viewer.cannot.1': '✗ Create or edit content',
        'user_guide.v2.role.viewer.cannot.2': '✗ Approve publications',
        'user_guide.v2.role.viewer.cannot.3': '✗ Access governance or administration features',
        'user_guide.v2.role.viewer.start': "Best place to start: Click 'Search' in the sidebar to find what you need.",
        'user_guide.v2.role.editor.banner': "You're an Editor",
        'user_guide.v2.role.editor.can_title': 'As an Editor, you can:',
        'user_guide.v2.role.editor.can.1': '✓ Create new processes and knowledge assets',
        'user_guide.v2.role.editor.can.2': '✓ Edit your own drafts',
        'user_guide.v2.role.editor.can.3': '✓ Submit your work for review',
        'user_guide.v2.role.editor.can.4': '✓ Use the Capture Wizard and Process Wizard',
        'user_guide.v2.role.editor.can.5': '✓ Browse all published content',
        'user_guide.v2.role.editor.can.6': '✓ See your work in My Tasks',
        'user_guide.v2.role.editor.cannot_title': 'You cannot:',
        'user_guide.v2.role.editor.cannot.1': '✗ Approve publications (only Reviewers/Admins can)',
        'user_guide.v2.role.editor.cannot.2': '✗ Retire or delete published items',
        'user_guide.v2.role.editor.cannot.3': '✗ Manage users or system settings',
        'user_guide.v2.role.editor.start': "Best place to start: Try the 'Capture Wizard' to create your first knowledge article.",
        'user_guide.v2.role.reviewer.banner': "You're a Reviewer",
        'user_guide.v2.role.reviewer.can_title': 'As a Reviewer, you can:',
        'user_guide.v2.role.reviewer.can.1': '✓ Everything an Editor can do',
        'user_guide.v2.role.reviewer.can.2': '✓ Approve or reject submitted items',
        'user_guide.v2.role.reviewer.can.3': '✓ Request changes with comments',
        'user_guide.v2.role.reviewer.can.4': '✓ Conduct periodic reviews of published content',
        'user_guide.v2.role.reviewer.can.5': '✓ Access the Knowledge Audit',
        'user_guide.v2.role.reviewer.can.6': '✓ Record governance decisions and meetings',
        'user_guide.v2.role.reviewer.cannot_title': 'You cannot:',
        'user_guide.v2.role.reviewer.cannot.1': '✗ Manage users or system settings',
        'user_guide.v2.role.reviewer.cannot.2': '✗ Permanently delete records',
        'user_guide.v2.role.reviewer.start': "Best place to start: Click 'Review & Approve' to see items awaiting your decision.",
        'user_guide.v2.role.admin.banner': "You're an Administrator",
        'user_guide.v2.role.admin.can_title': 'As an Administrator, you have full access:',
        'user_guide.v2.role.admin.can.1': '✓ All Editor and Reviewer capabilities',
        'user_guide.v2.role.admin.can.2': '✓ Manage team members and access groups',
        'user_guide.v2.role.admin.can.3': '✓ View system audit logs',
        'user_guide.v2.role.admin.can.4': '✓ Configure application settings',
        'user_guide.v2.role.admin.can.5': '✓ Track asset disposal and security access',
        'user_guide.v2.role.admin.can.6': '✓ Monitor deployment and maturity',
        'user_guide.v2.role.admin.start': "Best place to start: Set up your team in 'Administration → Employees'.",
        'user_guide.v2.quickstart.title': '\U0001F680  Quick Start — Common Tasks',
        'user_guide.v2.quickstart.task.find.title': '\U0001F50D  Find a knowledge article',
        'user_guide.v2.quickstart.task.find.step.1': "1. Click 'Search' in the sidebar",
        'user_guide.v2.quickstart.task.find.step.2': '2. Type a keyword related to what you need',
        'user_guide.v2.quickstart.task.find.step.3': '3. Click any result to open it',
        'user_guide.v2.quickstart.task.find.step.4': '4. Mark it as helpful or not helpful so others benefit',
        'user_guide.v2.quickstart.task.process.title': '⚙️  Create your first process',
        'user_guide.v2.quickstart.task.process.step.1': "1. Click 'Process Wizard' in the sidebar",
        'user_guide.v2.quickstart.task.process.step.2': '2. Step 1 — Basics: enter the name, description, and category',
        'user_guide.v2.quickstart.task.process.step.3': '3. Step 2 — Governance: assign owner, validator, and effective date',
        'user_guide.v2.quickstart.task.process.step.4': '4. Step 3 — Tasks: add each step of the process with the responsible actor',
        'user_guide.v2.quickstart.task.process.step.5': '5. Step 4 — Quality check: review for completeness',
        'user_guide.v2.quickstart.task.process.step.6': "6. Step 5 — Confirm: save as draft, then click 'Save & Submit' when ready",
        'user_guide.v2.quickstart.task.capture.title': '\U0001F4DD  Capture a knowledge asset',
        'user_guide.v2.quickstart.task.capture.step.1': "1. Click 'Capture Wizard'",
        'user_guide.v2.quickstart.task.capture.step.2': '2. Choose the type that fits your content:',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.1': '• Knowledge Article — general information',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.2': '• Decision Record — important choices and rationale',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.3': '• Standard Procedure — step-by-step SOPs',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.4': '• FAQ — common questions and answers',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.5': '• Checklist — verification or compliance lists',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.6': '• Lessons Learned — after-action insights',
        'user_guide.v2.quickstart.task.capture.step.3': '3. Fill in the title and content fields',
        'user_guide.v2.quickstart.task.capture.step.4': '4. Set governance: owner, validator, classification',
        'user_guide.v2.quickstart.task.capture.step.5': '5. Submit when complete',
        'user_guide.v2.quickstart.task.review.title': '✅  Review and approve items',
        'user_guide.v2.quickstart.task.review.step.1': "1. Click 'Review & Approve' in the sidebar",
        'user_guide.v2.quickstart.task.review.step.2': "2. Open the 'Validation Queue' tab",
        'user_guide.v2.quickstart.task.review.step.3': '3. Click an item to see its details',
        'user_guide.v2.quickstart.task.review.step.4': "4. Either click 'Approve Publish' if ready, or 'Request Changes' with comments",
        'user_guide.v2.quickstart.task.track.title': '\U0001F4CA  Track team performance',
        'user_guide.v2.quickstart.task.track.step.1': "1. Click 'Reports' in the sidebar",
        'user_guide.v2.quickstart.task.track.step.2': '2. Check the KPI Dashboard for current numbers',
        'user_guide.v2.quickstart.task.track.step.3': '3. View the Monthly Review for trends and recommendations',
        'user_guide.v2.quickstart.task.track.step.4': '4. Open the Evidence Pack to see audit readiness',
        'user_guide.v2.status.title': '\U0001F4CB  Understanding Status and Lifecycle',
        'user_guide.v2.status.intro': 'Every process and knowledge asset moves through four states. Understanding these states helps you know what you can do at each stage.',
        'user_guide.v2.status.draft.name': 'Draft',
        'user_guide.v2.status.draft.desc': "The author is still working on it. Editors can edit their own drafts. Other users cannot see drafts they don't own.",
        'user_guide.v2.status.under_review.name': 'Under Review',
        'user_guide.v2.status.under_review.desc': 'The author has submitted the item for validation. The assigned Reviewer must approve it or request changes. The author cannot edit it during review.',
        'user_guide.v2.status.published.name': 'Published',
        'user_guide.v2.status.published.desc': 'The item is officially available. Everyone with access can read it. To make changes, create a new version. Periodic review keeps it up to date.',
        'user_guide.v2.status.retired.name': 'Retired',
        'user_guide.v2.status.retired.desc': "The item is archived and read-only. It's kept for audit and traceability but should no longer be used as the active reference.",
        'user_guide.v2.status.banner': 'Why does this matter? The status system ensures that only validated, approved knowledge becomes official. It protects your organization from outdated or incorrect information.',
        'user_guide.v2.glossary.title': '\U0001F4DA  Glossary',
        'user_guide.v2.glossary.intro': "Quick definitions for terms you'll encounter in the app.",
        'user_guide.v2.glossary.cat.asset_types.title': 'Asset Types',
        'user_guide.v2.glossary.cat.roles.title': 'Roles',
        'user_guide.v2.glossary.cat.classification.title': 'Classification',
        'user_guide.v2.glossary.cat.governance.title': 'Governance',
        'user_guide.v2.glossary.term.knowledge_article.name': 'Knowledge Article',
        'user_guide.v2.glossary.term.knowledge_article.def': 'A general informational document covering a topic.',
        'user_guide.v2.glossary.term.decision_record.name': 'Decision Record',
        'user_guide.v2.glossary.term.decision_record.def': 'A formal capture of an important choice and the reasoning behind it.',
        'user_guide.v2.glossary.term.standard_procedure.name': 'Standard Procedure',
        'user_guide.v2.glossary.term.standard_procedure.def': 'Step-by-step instructions for a routine task (also called SOP).',
        'user_guide.v2.glossary.term.faq.name': 'FAQ',
        'user_guide.v2.glossary.term.faq.def': 'Frequently asked questions with their answers.',
        'user_guide.v2.glossary.term.checklist.name': 'Checklist',
        'user_guide.v2.glossary.term.checklist.def': 'A verification or compliance list of items to confirm.',
        'user_guide.v2.glossary.term.lessons_learned.name': 'Lessons Learned',
        'user_guide.v2.glossary.term.lessons_learned.def': 'Insights captured after an event or project (also called After-Action Review).',
        'user_guide.v2.glossary.term.owner.name': 'Owner',
        'user_guide.v2.glossary.term.owner.def': 'The person responsible for keeping a knowledge item accurate and up to date.',
        'user_guide.v2.glossary.term.validator.name': 'Validator',
        'user_guide.v2.glossary.term.validator.def': 'The person who reviews and approves a knowledge item before publication.',
        'user_guide.v2.glossary.term.reviewer.name': 'Reviewer',
        'user_guide.v2.glossary.term.reviewer.def': 'A user role with permission to approve submitted items.',
        'user_guide.v2.glossary.term.editor.name': 'Editor',
        'user_guide.v2.glossary.term.editor.def': 'A user role that can create and edit content drafts.',
        'user_guide.v2.glossary.term.public.name': 'Public',
        'user_guide.v2.glossary.term.public.def': 'Information anyone can see, even outside the organization.',
        'user_guide.v2.glossary.term.internal.name': 'Internal',
        'user_guide.v2.glossary.term.internal.def': 'Information for staff only.',
        'user_guide.v2.glossary.term.confidential.name': 'Confidential',
        'user_guide.v2.glossary.term.confidential.def': 'Sensitive information requiring access group membership.',
        'user_guide.v2.glossary.term.restricted.name': 'Restricted',
        'user_guide.v2.glossary.term.restricted.def': 'Highly sensitive information with strict access control.',
        'user_guide.v2.glossary.term.access_group.name': 'Access Group',
        'user_guide.v2.glossary.term.access_group.def': 'A defined group of users authorized to view confidential or restricted content.',
        'user_guide.v2.glossary.term.raci.name': 'RACI Matrix',
        'user_guide.v2.glossary.term.raci.def': 'A table defining who is Responsible, Accountable, Consulted, and Informed for each KM activity.',
        'user_guide.v2.glossary.term.evidence_pack.name': 'Evidence Pack',
        'user_guide.v2.glossary.term.evidence_pack.def': 'A collection of artifacts proving the KM system is operational and audited.',
        'user_guide.v2.glossary.term.kpi.name': 'KPI',
        'user_guide.v2.glossary.term.kpi.def': 'Key Performance Indicator — a measurable metric used to track progress.',
        'user_guide.v2.glossary.term.maturity_level.name': 'Maturity Level',
        'user_guide.v2.glossary.term.maturity_level.def': 'A score from 0 to 4 (CMM-aligned) indicating how institutionalized the KM practice is. Levels: 0 - Initial / Ad hoc, 1 - Repeatable, 2 - Defined, 3 - Managed, 4 - Optimizing. Assessed periodically on the Deployment page.',
        'user_guide.v2.next.title': '\U0001F3AF  Where to Go Next',
        'user_guide.v2.next.viewer.try': "Try this: Click 'Search' and explore what's already published. If something would help your work, bookmark it from the result.",
        'user_guide.v2.next.editor.try': "Try this: Click 'Capture Wizard' to create your first knowledge article. Pick an FAQ — they're quick and immediately useful for your team.",
        'user_guide.v2.next.reviewer.try': "Try this: Click 'Review & Approve' to see if any items are waiting for your validation. Then check 'Knowledge Audit' to see where your team needs help.",
        'user_guide.v2.next.admin.try': "Try this: Start with 'Administration → Employees' to add your team. Then visit 'Deployment' to track your rollout progress through the phased checklist.",
        'user_guide.v2.next.advice': "As you use the app, the Dashboard will show you what needs attention, and Framework Health will show you how each step of the KM lifecycle is doing. Check them regularly — they're designed to guide you toward what matters next.",
        # User Guide v2 — TOC, search, last updated, page-level help (CHUNK 1)
        'user_guide.v2.toc.heading': 'On this page',
        'user_guide.v2.toc.welcome': 'Welcome',
        'user_guide.v2.toc.lifecycle': 'Knowledge Lifecycle',
        'user_guide.v2.toc.role': 'Your Role',
        'user_guide.v2.toc.quickstart': 'Quick Start',
        'user_guide.v2.toc.status': 'Status & Lifecycle',
        'user_guide.v2.toc.glossary': 'Glossary',
        'user_guide.v2.toc.next': 'Where to Go Next',
        'user_guide.v2.search.placeholder': 'Search the User Guide...',
        'user_guide.v2.search.matches_format': '{count} matches in {sections} sections',
        'user_guide.v2.search.no_matches': 'No matches',
        'user_guide.v2.search.next': 'Next match',
        'user_guide.v2.search.previous': 'Previous match',
        'user_guide.v2.search.clear': 'Clear search',
        'user_guide.v2.last_updated': 'Last updated:',
        'user_guide.v2.last_updated_date': '2026-05-04',
        'user_guide.v2.help.close': 'Close',
        'user_guide.v2.help.page.title': 'About the User Guide',
        'user_guide.v2.help.page.body': (
            "This is the comprehensive reference for ProcessKMS.\n\n"
            "How to use it:\n"
            "- Use the 'On this page' navigation at the top to jump to any section\n"
            "- Use the search box to find specific terms or topics\n"
            "- Most pages also have their own '?' help buttons in the top-right that explain context-specific details\n"
            "- Bookmark this page (or the User Guide sidebar entry) for easy return\n\n"
            "What's covered:\n"
            "- Welcome — what ProcessKMS is and why it exists\n"
            "- Knowledge Lifecycle — the six-step KM cycle the app implements\n"
            "- Your Role — what your role can do in the system\n"
            "- Quick Start — common task walkthroughs\n"
            "- Status & Lifecycle — how items move from Draft to Published to Retired\n"
            "- Glossary — definitions of every key term\n"
            "- Where to Go Next — guidance on what to explore first\n\n"
            "If you can't find what you need, look for the in-page help icons (small '?' buttons) — they often explain page-specific concepts in more detail."
        ),
        # User Guide v2 — new Glossary section headings (CHUNK 1)
        'user_guide.v2.glossary.cat.culture.title': 'Culture & Sharing',
        'user_guide.v2.glossary.cat.audit.title': 'Audit & Quality',
        'user_guide.v2.glossary.cat.deployment.title': 'Deployment',
        # User Guide v2 — new Glossary terms — Roles additions (CHUNK 1)
        'user_guide.v2.glossary.term.sponsor.name': 'Sponsor',
        'user_guide.v2.glossary.term.sponsor.def': 'A senior leader formally accountable for the KM program. Approves strategy, secures resources, and is the final escalation point for governance decisions.',
        'user_guide.v2.glossary.term.km_lead.name': 'KM Lead',
        'user_guide.v2.glossary.term.km_lead.def': 'The operational lead for the KM program. Manages the framework day-to-day, runs governance meetings, and owns the Strategy and Audit cycles.',
        'user_guide.v2.glossary.term.process_owner.name': 'Process Owner',
        'user_guide.v2.glossary.term.process_owner.def': 'The actor responsible for keeping a specific process accurate and up to date. Listed in the Owner field on each Process.',
        'user_guide.v2.glossary.term.repo_admin.name': 'Repo Admin',
        'user_guide.v2.glossary.term.repo_admin.def': 'The actor responsible for repository hygiene: metadata standards, naming conventions, retention rules.',
        # User Guide v2 — new Glossary terms — Governance additions (CHUNK 1)
        'user_guide.v2.glossary.term.validation_queue.name': 'Validation Queue',
        'user_guide.v2.glossary.term.validation_queue.def': 'The list of items submitted for pre-publication review. Reviewers approve, request changes, or flag exceptions.',
        'user_guide.v2.glossary.term.review_calendar.name': 'Review Calendar',
        'user_guide.v2.glossary.term.review_calendar.def': 'Periodic post-publication reviews. Each Published item has a Next Review Date; the calendar surfaces overdue and upcoming reviews.',
        'user_guide.v2.glossary.term.periodic_review.name': 'Periodic Review',
        'user_guide.v2.glossary.term.periodic_review.def': 'A scheduled re-validation of a Published item to ensure it remains current. Distinct from the initial Validation review.',
        'user_guide.v2.glossary.term.decision_governance.name': 'Decision (Governance)',
        'user_guide.v2.glossary.term.decision_governance.def': 'A formal governance decision recorded with summary, owner, due date, and status. Provides the audit trail for steering choices.',
        'user_guide.v2.glossary.term.meeting_governance.name': 'Meeting (Governance)',
        'user_guide.v2.glossary.term.meeting_governance.def': 'A logged governance meeting (Weekly triage / Monthly KPI review / Quarterly maturity assessment). The operational rhythm of the KM Committee.',
        'user_guide.v2.glossary.term.disposal_register.name': 'Disposal Register',
        'user_guide.v2.glossary.term.disposal_register.def': 'The audit trail of formal asset disposals (retired/replaced items) with reason and approver.',
        'user_guide.v2.glossary.term.audit_log.name': 'Audit Log',
        'user_guide.v2.glossary.term.audit_log.def': 'The system-wide event log of every CREATE / STATUS / ITEM_EVENT / DISPOSE / DELETE event, used as ISO 27001 evidence.',
        'user_guide.v2.glossary.term.bookmark.name': 'Bookmark',
        'user_guide.v2.glossary.term.bookmark.def': 'A personal shortcut to a Process or Knowledge Asset for quick access. Visible only to the person who bookmarked it.',
        'user_guide.v2.glossary.term.acting_as.name': 'Acting as',
        'user_guide.v2.glossary.term.acting_as.def': 'The impersonation feature (top of every page) that lets an admin view the app as another user, useful for support and verification.',
        # User Guide v2 — new Glossary terms — Culture & Sharing (CHUNK 1)
        'user_guide.v2.glossary.term.community_of_practice.name': 'Community of Practice (CoP)',
        'user_guide.v2.glossary.term.community_of_practice.def': 'A voluntary peer group around a shared domain (e.g., IT Knowledge Network). Members learn from each other across organizational boundaries.',
        'user_guide.v2.glossary.term.contribution_routine.name': 'Contribution Routine',
        'user_guide.v2.glossary.term.contribution_routine.def': 'A recurring rhythm that institutionalizes sharing (weekly Q&A, monthly capture session, quarterly After-Action Review).',
        'user_guide.v2.glossary.term.onboarding_item.name': 'Onboarding Item',
        'user_guide.v2.glossary.term.onboarding_item.def': 'A role-aware orientation step new staff complete (read User Guide, complete framework intro, etc.).',
        'user_guide.v2.glossary.term.recognition_entry.name': 'Recognition Entry',
        'user_guide.v2.glossary.term.recognition_entry.def': "A logged acknowledgment of a contributor's work, supporting the framework's recognition layer.",
        'user_guide.v2.glossary.term.feedback_entry.name': 'Feedback Entry',
        'user_guide.v2.glossary.term.feedback_entry.def': 'A user-submitted suggestion, bug report, question, or compliment about the KM system itself. Tracked from Open through Resolved or Rejected.',
        'user_guide.v2.glossary.term.feedback_candidate.name': 'Feedback Candidate',
        'user_guide.v2.glossary.term.feedback_candidate.def': 'A feedback entry under audit-level review for incorporation into the next Strategy version.',
        'user_guide.v2.glossary.term.promoted_feedback.name': 'Promoted Feedback',
        'user_guide.v2.glossary.term.promoted_feedback.def': 'A feedback entry promoted from operational to audit-level tracking because it signals a systemic pattern.',
        # User Guide v2 — new Glossary terms — Audit & Quality (CHUNK 1)
        'user_guide.v2.glossary.term.knowledge_audit.name': 'Knowledge Audit',
        'user_guide.v2.glossary.term.knowledge_audit.def': 'The diagnostic engine that assesses the health of the knowledge system across multiple dimensions (Coverage / Reviews / Dependencies / Search / Governance).',
        'user_guide.v2.glossary.term.knowledge_health_score.name': 'Knowledge Health Score',
        'user_guide.v2.glossary.term.knowledge_health_score.def': 'A heuristic score of 0 to 100 points. It deducts 5 per process with a coverage gap, 5 per overdue or unscheduled item and 3 per record with governance findings.',
        'user_guide.v2.glossary.term.coverage_gap.name': 'Coverage Gap',
        'user_guide.v2.glossary.term.coverage_gap.def': 'A process lacking a Knowledge Article or Decision Record. Indicates documentation debt.',
        'user_guide.v2.glossary.term.dependency_risk.name': 'Dependency Risk',
        'user_guide.v2.glossary.term.dependency_risk.def': 'An actor with concentrated process roles or handoffs (single-point-of-failure candidate). Indicates resilience risk.',
        'user_guide.v2.glossary.term.search_supply_gap.name': 'Search-Supply Gap',
        'user_guide.v2.glossary.term.search_supply_gap.def': 'A user search query with low success rate or no matching assets. Indicates retrievability or content gaps.',
        'user_guide.v2.glossary.term.governance_integrity.name': 'Governance Integrity',
        'user_guide.v2.glossary.term.governance_integrity.def': 'Items with metadata, workflow, or naming issues. Indicates quality discipline gaps.',
        'user_guide.v2.glossary.term.knowledge_map.name': 'Knowledge Map',
        'user_guide.v2.glossary.term.knowledge_map.def': 'The canonical inventory of who holds what knowledge, mapped to processes, with criticality and current state.',
        'user_guide.v2.glossary.term.risk_register.name': 'Risk Register',
        'user_guide.v2.glossary.term.risk_register.def': 'Identified knowledge risks (Knowledge Loss / Compliance Gap / Inconsistency / Duplication / Access Failure) with likelihood, impact, status.',
        'user_guide.v2.glossary.term.audit_questionnaire.name': 'Audit Questionnaire',
        'user_guide.v2.glossary.term.audit_questionnaire.def': 'A self-assessment instrument scoring KM maturity dimensions on a 0-5 scale.',
        # User Guide v2 — new Glossary terms — Deployment (CHUNK 1)
        'user_guide.v2.glossary.term.deployment_phase.name': 'Deployment Phase',
        'user_guide.v2.glossary.term.deployment_phase.def': 'One of four phases: Phase 0 Preparation / Phase 1 Pilot / Phase 2 Expansion / Phase 3 Optimization. Each has its own checklist of items.',
        'user_guide.v2.glossary.term.deployment_checklist.name': 'Deployment Checklist',
        'user_guide.v2.glossary.term.deployment_checklist.def': 'The phased operational checklist of rollout items, each with Evidence and Notes for audit traceability.',
        'user_guide.v2.glossary.term.maturity_assessment.name': 'Maturity Assessment',
        'user_guide.v2.glossary.term.maturity_assessment.def': 'A periodic snapshot of organizational KM maturity per Annex G, capturing the level reached, evidence, risks, and next focus.',
        # User Guide v2 — "Why does this matter?" callouts (CHUNK 2)
        'user_guide.v2.why_matter.welcome.title': 'Why does this matter?',
        'user_guide.v2.why_matter.welcome.body': (
            "Knowledge that lives only in people's heads is fragile — when "
            "someone leaves, retires, or just forgets, the organization loses "
            "what they knew. ProcessKMS turns tacit know-how into structured, "
            "governed, retrievable knowledge — protecting institutional memory "
            "and accelerating new staff."
        ),
        'user_guide.v2.why_matter.lifecycle.title': 'Why does this matter?',
        'user_guide.v2.why_matter.lifecycle.body': (
            "These six steps are not optional ceremony — they implement what "
            "ISO 30401 (the international KM standard) requires for a "
            "credible, auditable knowledge management system. Skipping any "
            "step weakens the system: skipping Audit means you don't know "
            "what's missing; skipping Strategy means effort goes to the wrong "
            "things; skipping Repository means knowledge isn't findable; "
            "skipping Sharing means it isn't used; skipping Improvement means "
            "it goes stale."
        ),
        'user_guide.v2.why_matter.quick_start.title': 'Why does this matter?',
        'user_guide.v2.why_matter.quick_start.body': (
            "These workflows are the everyday core of the system. Spending "
            "15 minutes practicing each will make the rest of the app feel "
            "obvious. If you only have time for one, start with 'Find a "
            "knowledge article' — it's how most users will first interact "
            "with the system, and confirming search works builds confidence "
            "in the rest."
        ),
        # User Guide v2 — Your Role section restructure (CHUNK 2)
        'user_guide.v2.role.your_access': 'Your access',
        'user_guide.v2.role.your_responsibilities': 'Your responsibilities',
        'user_guide.v2.role.common_tasks': 'Common tasks',
        # Viewer responsibilities & common tasks
        'user_guide.v2.role.viewer.responsibility.1': '• Use Search to find what you need before asking colleagues',
        'user_guide.v2.role.viewer.responsibility.2': '• Bookmark frequently-used items for quick access',
        'user_guide.v2.role.viewer.responsibility.3': '• Submit feedback when content is unclear or missing',
        'user_guide.v2.role.viewer.task.search': 'Search the repository',
        'user_guide.v2.role.viewer.task.dashboard': 'View Dashboard',
        # Editor responsibilities & common tasks
        'user_guide.v2.role.editor.responsibility.1': '• Capture new processes and knowledge assets in your area',
        'user_guide.v2.role.editor.responsibility.2': '• Keep your drafts moving — submit for review within 2 weeks',
        'user_guide.v2.role.editor.responsibility.3': '• Respond to "Request Changes" feedback promptly',
        'user_guide.v2.role.editor.task.capture': 'Capture a new knowledge asset',
        'user_guide.v2.role.editor.task.process': 'Document a new process',
        'user_guide.v2.role.editor.task.drafts': 'View your drafts',
        # Reviewer responsibilities & common tasks
        'user_guide.v2.role.reviewer.responsibility.1': '• Process your Validation Queue at least weekly',
        'user_guide.v2.role.reviewer.responsibility.2': '• Check Review Calendar weekly for periodic reviews due',
        'user_guide.v2.role.reviewer.responsibility.3': '• Provide constructive feedback when requesting changes',
        'user_guide.v2.role.reviewer.task.queue': 'Process your Validation Queue',
        'user_guide.v2.role.reviewer.task.overdue': 'Check overdue periodic reviews',
        # Admin responsibilities & common tasks
        'user_guide.v2.role.admin.responsibility.1': '• Review Audit Log monthly for unusual activity',
        'user_guide.v2.role.admin.responsibility.2': '• Run Maturity Assessment quarterly',
        'user_guide.v2.role.admin.responsibility.3': '• Update Strategy annually',
        'user_guide.v2.role.admin.responsibility.4': '• Maintain employee access groups as the team changes',
        'user_guide.v2.role.admin.task.team': 'Set up your team',
        'user_guide.v2.role.admin.task.access_groups': 'Configure access groups',
        'user_guide.v2.role.admin.task.audit': 'Review the Audit Log',
        'user_guide.v2.role.admin.task.maturity': 'Run a Maturity Assessment',
        'user_guide.v2.role.admin.task.settings': 'Configure application settings',
        # User Guide v2 — "What's new" section (CHUNK 2)
        'user_guide.v2.whats_new.heading': "What's new",
        'user_guide.v2.whats_new.subtext': 'Recent improvements to ProcessKMS. Updated with each release.',
        'user_guide.v2.whats_new.entry.maturity_unified': 'Maturity Assessment scale unified to 0-4 (CMM-aligned)',
        'user_guide.v2.whats_new.entry.audit_health': 'Knowledge Audit page: Knowledge Health Score, Risk Register, Knowledge Map',
        'user_guide.v2.whats_new.entry.sharing_feedback': 'Sharing & Culture page: Feedback / Improvement tab implemented; metric cards added',
        'user_guide.v2.whats_new.entry.strategy_redesign': 'Strategy page: Overview redesigned with metric cards; actor IDs resolved to names',
        'user_guide.v2.whats_new.entry.visualizations_help': 'Visualizations page: per-tab help popups, diagram legends, PNG export',
        'user_guide.v2.whats_new.entry.reports_help': 'Reports & Evidence: comprehensive help popups across 5 tabs',
        'user_guide.v2.whats_new.entry.framework_health': 'Framework Health: 6 lifecycle stages with status badges and drill-down',
        'user_guide.v2.whats_new.entry.dashboard_role': 'Dashboard: role-aware metrics, greeting, Quick Actions',
        'user_guide.v2.whats_new.entry.fr_localization': 'French localization (~2624 EN/FR keys)',
        'user_guide.v2.whats_new.entry.design_system': 'Custom design system with status badges, metric cards, empty states',
        'user_guide.v2.whats_new.entry.sidebar_groups': 'Sidebar restructured: 5 grouped sections (WORK / CREATE / MONITOR / GOVERN / ADMIN)',
        # User Guide v2 — deep-link "Copy section link" (CHUNK 2)
        'user_guide.v2.copy_link.button': 'Copy section link',
        'user_guide.v2.copy_link.toast': 'Section link copied',
        # User Guide v2 — Print / Export to PDF (CHUNK 2)
        'user_guide.v2.export.button': 'Export PDF',
        'user_guide.v2.export.default_filename': 'ProcessKMS_User_Guide_{date}.pdf',
        'user_guide.v2.export.success_toast': 'Saved to {filepath}',
        'user_guide.v2.export.printed_header': 'ProcessKMS User Guide — printed {date}',
        # User Guide v2 — Glossary cross-references (CHUNK 2)
        'user_guide.v2.glossary.see_also': 'See also:',
        # User Guide v2 — TOC / What's new heading entry (CHUNK 2)
        'user_guide.v2.toc.whats_new': "What's new",
        'framework.capture.counts': 'Draft Processes: {draft_proc}\nDraft ADR: {draft_adr}\nDraft KA: {draft_ka}\nMissing metadata: {missing_meta}\nRequested changes pending: {requested}',
        'framework.capture.flag.stale': '{count} stale drafts need attention',
        'framework.capture.flag.requested': '{count} drafts have requested changes',
        'framework.capture.no_issues': 'No critical issues',
        'framework.capture.recommendation': 'Recommendation: Drive draft completion and metadata quality.',
        'framework.capture.action.primary': 'New Process (Wizard)',
        'framework.capture.action.secondary': 'New Knowledge Asset (Wizard)',
        'framework.capture.action.relevant': 'Open Model → Process Form',
        'framework.strategy.counts': 'Active strategy: {title}\nObjectives completed: {done}/{total}\nObjectives overdue: {overdue}\nPerformance Indicator targets defined: {kpi}\nNext strategy review: {next_review}',
        'framework.strategy.needs.none': 'No active risk flags',
        'framework.strategy.needs.overdue': '{count} objectives overdue',
        'framework.strategy.recommendation': 'Recommendation: Keep roadmap and Performance Indicator targets aligned with governance reviews.',
        'framework.strategy.none': 'No active KM strategy.',
        'framework.strategy.needs.define': 'Needs attention: Define and activate an institutional KM strategy.',
        'framework.strategy.recommendation.create': 'Recommendation: Create draft strategy and submit for review.',
        'framework.strategy.action.primary': 'Open Strategy',
        'framework.strategy.action.secondary': 'Open Insights',
        'framework.strategy.action.relevant': 'Open Strategy page',
        'framework.validate.action.primary': 'Open Validation Queue',
        'framework.validate.action.secondary': 'Approve / Request Changes',
        'framework.validate.action.relevant': 'Open Governance → Validation Queue',
        'framework.validate.counts': 'Processes under review: {proc}\nADR under review: {adr}\nKA under review: {ka}\nAssigned-to-me: {assigned}\nBlocked prerequisites: {blocked}',
        'framework.validate.needs.queue_healthy': 'Queue healthy',
        'framework.validate.needs.oldest_blocked': 'Oldest item waiting {oldest_days} days; blocked={blocked}',
        'framework.validate.recommendation': 'Recommendation: Triage oldest items first and clear publish prerequisites.',
        'framework.validate.recommendation.reviewer': 'Recommendation: Reviewer focus — clear validation queue and aging reviews first.',
        'framework.publish.action.primary': 'Open published items',
        'framework.publish.action.secondary': 'Create New Version',
        'framework.publish.action.relevant': 'Open Search',
        'framework.publish.counts': 'Published Processes: {proc}\nPublished ADR: {adr}\nPublished KA: {ka}\nNewly published this month: {new_month}',
        'framework.publish.needs.none': 'No publication hygiene gaps',
        'framework.publish.needs.gaps': 'Never reviewed={never_reviewed}; missing review schedule={missing_schedule}',
        'framework.publish.recommendation': 'Recommendation: Add review schedules and complete first review cycles.',
        'framework.use.action.primary': 'Open Search',
        'framework.use.action.secondary': 'Open Monthly Review',
        'framework.use.action.relevant': 'Open Search',
        'framework.use.counts': 'Searches in 30d: {searches}\nSearch success rate: {success}\nMedian retrieval time: {retrieval}\nKA helpful rate: {helpful}\nMost opened type: {most_type}',
        'framework.use.flag.low_success': 'Low search success',
        'framework.use.flag.low_helpful': 'Low helpful rate',
        'framework.use.flag.high_retrieval': 'High retrieval time',
        'framework.use.needs.healthy': 'Usage Performance Indicators are healthy',
        'framework.use.recommendation': 'Recommendation: Investigate search intent gaps and asset clarity.',
        'framework.share.action.primary': 'Open Sharing & Culture',
        'framework.share.action.secondary': 'Open Insights',
        'framework.share.action.relevant': 'Open Sharing & Culture page',
        'framework.share.counts': 'Onboarding completed: {onboarding_completed}/{onboarding_total}\nActive routines: {active_routines} (participants: {routine_participants})\nActive communities: {active_communities} (memberships: {community_memberships})\nFeedback open/resolved: {feedback_open}/{feedback_resolved}\nRecognition entries: {recognition_entries}',
        'framework.share.flag.no_onboarding': 'No onboarding completion yet',
        'framework.share.flag.no_routines': 'No active routines',
        'framework.share.flag.feedback_backlog': 'Feedback backlog growing',
        'framework.share.needs.active': 'Sharing cadence active',
        'framework.share.recommendation': 'Recommendation: Use communities and routines to normalize contribution and reuse.',
        'framework.review.action.primary': 'Open Review Calendar',
        'framework.review.action.secondary': 'Mark Reviewed',
        'framework.review.action.relevant': 'Open Governance → Validation Queue',
        'framework.review.counts': 'Overdue reviews: {overdue}\nDue in next 30 days: {due_30}\nReviewed this month: {reviewed_month}\nAssigned-to-me overdue: {assigned_overdue}',
        'framework.review.needs.on_track': 'Review cadence on track',
        'framework.review.needs.overdue': 'Overdue={overdue}; repeated overdue={repeat_overdue}',
        'framework.review.recommendation': 'Recommendation: Prioritize overdue items by validator/owner.',
        'framework.review.recommendation.reviewer': 'Recommendation: Reviewer focus — reduce overdue backlog by owner/validator.',
        'framework.improve.action.primary': 'Open Insights',
        'framework.improve.action.secondary': 'Open Analysis',
        'framework.improve.action.relevant': 'Open Insights → Monthly Review',
        'framework.improve.counts': 'Top bottleneck actor: {top_actor}\nKA most not-helpful: {not_helpful}\nRepeated requested changes: {repeat_changes}\nDrafts cycling too long: {long_drafts}\nRecommendations generated: {recommendations}',
        'framework.improve.flag.low_freshness': 'Low freshness',
        'framework.improve.flag.high_throughput': 'High throughput delays',
        'framework.improve.flag.poor_search': 'Poor search success',
        'framework.improve.flag.repeat_failures': 'Repeated review failures',
        'framework.improve.needs.none': 'No systemic risk flags',
        'framework.improve.recommendation': 'Recommendation: Use reports and analysis to reduce cycle friction.',
        'framework.capture.recommendation.editor': 'Recommendation: Editor focus — close draft loops and resolve requested changes.',
        'framework.stage.capture.title': 'Capture',
        'framework.stage.capture.desc': 'Knowledge is being created or formalized.',
        'framework.stage.strategy.title': 'Strategy',
        'framework.stage.strategy.desc': 'KM strategy objectives, priorities, and roadmap governance.',
        'framework.stage.validate.title': 'Validate',
        'framework.stage.validate.desc': 'Items are under formal review before publication.',
        'framework.stage.publish.title': 'Publish',
        'framework.stage.publish.desc': 'Published knowledge is the approved usable baseline.',
        'framework.stage.use.title': 'Use',
        'framework.stage.use.desc': 'Published knowledge is being found and used.',
        'framework.stage.share.title': 'Share',
        'framework.stage.share.desc': 'Onboarding, routines, communities, and recognition make KM contribution normal.',
        'framework.stage.review.title': 'Review',
        'framework.stage.review.desc': 'Published knowledge is periodically reviewed for freshness.',
        'framework.stage.improve.title': 'Improve',
        'framework.stage.improve.desc': 'Evidence and feedback are used to improve knowledge quality and workflows.',
        'framework.unassigned': 'Unassigned',
        'framework.asset_type.process': 'Process',
        'framework.asset_type.adr': 'Decision Record',
        'framework.asset_type.ka': 'Knowledge Article',
        'admin.settings.title': 'Settings Control Center',
        'admin.settings.categories': 'Categories',
        'admin.settings.category.theme_and_color': 'Theme & Color',
        'admin.settings.category.typography': 'Typography',
        'admin.settings.category.tables': 'Tables',
        'admin.settings.category.layout': 'Layout',
        'admin.settings.category.advanced': 'Advanced',
        'admin.settings.preview.live': 'Live Preview',
        'admin.settings.preview.live_help': 'Changes update immediately in this preview area.',
        'admin.settings.preview.heading': 'Preview Heading Text',
        'admin.settings.preview.heading_with_mode': 'Preview Heading Text ({mode})',
        'admin.settings.preview.body': 'Preview body text with current typography and spacing.',
        'admin.settings.preview.theme_accent': 'Theme: {theme}  •  Accent: {accent}',
        'admin.settings.preview.code': 'Sample code: render_pipeline()',
        'admin.settings.preview.sample_card': 'Sample Card',
        'admin.settings.preview.sample_body': 'Card body preview text.',
        'admin.settings.preview.btn_enabled': 'Enabled',
        'admin.settings.preview.btn_primary': 'Primary',
        'admin.settings.preview.btn_danger': 'Danger',
        'admin.settings.preview.btn_disabled': 'Disabled',
        'admin.settings.preview.grid.on': 'Gridlines: On',
        'admin.settings.preview.grid.off': 'Gridlines: Off',
        'admin.settings.preview.row1': 'Row 1',
        'admin.settings.preview.row2': 'Row 2',
        'admin.settings.preview.row3': 'Row 3',
        'admin.settings.action.apply': 'Apply',
        'admin.settings.action.reset_defaults': 'Reset to defaults',
        'admin.settings.action.revert': 'Revert',
        'admin.settings.status.applied': 'Applied',
        'admin.settings.status.reverted': 'Reverted',
        'admin.settings.field.mode': 'Mode',
        'admin.settings.mode.light': 'Light',
        'admin.settings.mode.dark': 'Dark',
        'admin.settings.field.bootstrap_theme': 'Bootstrap Theme',
        'admin.settings.field.accent': 'Accent',
        'admin.settings.field.high_contrast': 'High contrast',
        'admin.settings.dialog.readability_title': 'Readability guard',
        'admin.settings.dialog.readability_msg': 'Base font size was clamped to minimum readable value.',
        'admin.settings.dialog.reset_title': 'Reset settings',
        'admin.settings.dialog.reset_msg': 'Reset all UI settings to defaults?',
        'model.tab.process_form': 'Process Form',
        'model.tab.knowledge_assets': 'Knowledge Assets',
        'model.tab.capture_wizard': 'Capture Wizard',
        'model.tab.process_wizard': 'Process Wizard',
        'visualize.tab.bpmn': 'Process Flow',
        'visualize.tab.process_flow': 'Process Flow',
        'visualize.tab.interactions': 'Interactions',
        'visualize.tab.institution': 'Institution Map',
        'visualize.tab.departments': 'Department Map',
        'visualize.tab.system_map': 'System Overview',
        'visualize.tab.process_read': 'Process Consultation',
        'visualize.tab.knowledge_asset_read': 'Asset Consultation',
        'insights.tab.reports': 'Reports',
        'insights.tab.monthly_review': 'Monthly Review',
        'insights.tab.analysis': 'Analysis',
        'insights.tab.kpi_dashboard': 'Performance Indicators Dashboard',
        'insights.tab.review_log': 'Review Log',
        'insights.tab.evidence_pack': 'Evidence Pack',
        'insights.dialog.monthly_review_title': 'Monthly Review',
        'insights.dialog.csv_exported_to': 'CSV exported to:\n{path}',
        'insights.dialog.queue_export_title': 'Queue Export',
        'insights.dialog.export_failed': 'Export failed\n{error}',
        'insights.dialog.queue_exported_to': 'Queue report exported to\n{path}',
        'insights.dialog.governance_snapshot_title': 'Governance Snapshot',
        'insights.dialog.governance_snapshot_exported_to': 'Snapshot exported to\n{path}\n\nPublished: {published}\nOverdue: {overdue}\nReturned: {returned}',
        'insights.dialog.unified_snapshot_title': 'Unified Snapshot',
        'insights.dialog.unified_snapshot_exported_to': 'Unified governance snapshot exported to\n{path}',
        'insights.dialog.framework_summary_title': 'Framework Summary',
        'insights.dialog.framework_summary_exported_to': 'Framework implementation summary exported to\n{path}',
        'insights.dialog.top_pair_title': 'Top Interaction Pair',
        'insights.dialog.top_pair_detail': 'From: {src}\nTo: {dst}\nCount: {count}\nExamples: {examples}',
        'visualize.dialog.access_title': 'Access',
        'visualize.dialog.open_title': 'Open',
        'visualize.dialog.restricted_request_access': 'Restricted. Request access from Admin. {reason}',
        'visualize.dialog.process_unavailable': 'Process #{id} is unavailable or outside your access scope.',
        'visualize.dialog.asset_unavailable': 'Asset #{id} is unavailable or outside your access scope.',
        'sharing.dialog.denied_title': 'Denied',
        'sharing.dialog.feedback_title': 'Feedback',
        'sharing.dialog.required_title': 'Required',
        'sharing.dialog.promotion_title': 'Promotion',
        'sharing.dialog.invalid_title': 'Invalid',
        'sharing.dialog.improvement_title': 'Improvement',
        'sharing.dialog.audit_input_title': 'Audit Input',
        'sharing.dialog.export_title': 'Export',
        'sharing.dialog.exported_title': 'Exported',
        'sharing.dialog.select_feedback_first': 'Select a feedback row first.',
        'sharing.dialog.rationale_required': 'Rationale is required for promotion.',
        'sharing.dialog.select_promotion_first': 'Select a promotion row first.',
        'sharing.dialog.decision_invalid': "Decision must be 'approve' or 'reject'.",
        'sharing.dialog.select_improvement_first': 'Select an improvement action first.',
        'sharing.dialog.no_audit_input_linked': 'No executed audit input linked to selected promotion.',
        'sharing.dialog.select_feedback_or_promotion_first': 'Select a feedback row (or linked promotion) first.',
        'sharing.dialog.dossier_exported_to': 'Dossier exported to:\n{path}',
        'sharing.prompt.field.title': 'Title:',
        'sharing.prompt.field.description': 'Description:',
        'sharing.prompt.field.description_title': 'Description',
        'sharing.prompt.field.summary': 'Summary:',
        'sharing.prompt.field.summary_title': 'Summary',
        'sharing.prompt.field.date_ymd': 'Date YYYY-MM-DD:',
        'sharing.prompt.onboarding.title_title': 'Onboarding',
        'sharing.prompt.onboarding.linked_target_title': 'Onboarding',
        'sharing.prompt.onboarding.target_roles_title': 'Onboarding',
        'sharing.prompt.onboarding.display_order_title': 'Onboarding',
        'sharing.prompt.onboarding.linked_target': 'Linked page/feature (e.g., Strategy, Search):',
        'sharing.prompt.onboarding.target_roles': 'Target role(s), comma-separated (blank=all):',
        'sharing.prompt.onboarding.display_order': 'Display order:',
        'sharing.prompt.routine.title_title': 'Routine',
        'sharing.prompt.routine.scope_type_title': 'Routine',
        'sharing.prompt.routine.scope_value_title': 'Routine',
        'sharing.prompt.routine.start_date_title': 'Routine',
        'sharing.prompt.routine.due_date_title': 'Routine',
        'sharing.prompt.routine.scope_type': 'Scope type (All/Role/Domain):',
        'sharing.prompt.routine.scope_value': 'Scope value (role/domain optional):',
        'sharing.prompt.routine.start_date': 'Start date YYYY-MM-DD:',
        'sharing.prompt.routine.due_date': 'Due date YYYY-MM-DD:',
        'sharing.prompt.community.title_title': 'Community',
        'sharing.prompt.community.domain_title': 'Community',
        'sharing.prompt.community.purpose_title': 'Community',
        'sharing.prompt.community.title': 'Community title:',
        'sharing.prompt.community.domain_theme': 'Domain / theme:',
        'sharing.prompt.community.purpose': 'Purpose:',
        'sharing.prompt.highlight.title_title': 'Highlight',
        'sharing.prompt.highlight.summary_title': 'Highlight',
        'sharing.prompt.highlight.date_title': 'Highlight',
        'sharing.prompt.highlight.title': 'Highlight title:',
        'sharing.prompt.feedback.title_title': 'Feedback',
        'sharing.prompt.feedback.category_title': 'Feedback',
        'sharing.prompt.feedback.linked_type_title': 'Feedback',
        'sharing.prompt.feedback.linked_id_title': 'Feedback',
        'sharing.prompt.feedback.title': 'Feedback title:',
        'sharing.prompt.feedback.category': 'Category (findability/content quality/workflow/training/other):',
        'sharing.prompt.feedback.linked_item_type': 'Linked item type (optional):',
        'sharing.prompt.feedback.linked_item_id': 'Linked item ID (optional):',
        'sharing.prompt.resolution.title_title': 'Resolution',
        'sharing.prompt.resolution.notes': 'Resolution notes:',
        'sharing.prompt.promotion_rationale.title_title': 'Promotion rationale',
        'sharing.prompt.promotion_rationale.for_type': 'Rationale for {promotion_type}:',
        'sharing.prompt.assign_reviewer.title_title': 'Assign reviewer',
        'sharing.prompt.assign_reviewer.actor_id': 'Reviewer actor ID (optional):',
        'sharing.prompt.decision.title_title': 'Decision',
        'sharing.prompt.decision.approve_reject': 'Decision (approve/reject):',
        'sharing.prompt.review_notes.title_title': 'Review notes',
        'sharing.prompt.review_notes.decision_notes': 'Decision notes:',
        'sharing.prompt.improvement.title_title': 'Improvement title',
        'sharing.prompt.improvement.action_title': 'Action title:',
        'sharing.prompt.improvement.action_description': 'Action description:',
        'sharing.prompt.owner.title_title': 'Owner',
        'sharing.prompt.owner.actor_id': 'Owner actor ID:',
        'sharing.prompt.owner.actor_id_optional': 'Owner actor ID (optional):',
        'sharing.prompt.due_date.title_title': 'Due date',
        'sharing.prompt.due_date.ymd_optional': 'Due date YYYY-MM-DD (optional):',
        'sharing.prompt.candidate.title_title': 'Candidate title',
        'sharing.prompt.candidate.strategy_candidate_title': 'Strategy candidate title:',
        'sharing.prompt.candidate.summary': 'Candidate summary:',
        'sharing.prompt.strategy_id.title_title': 'Strategy ID',
        'sharing.prompt.strategy_id.existing_optional': 'Existing strategy ID (optional):',
        'sharing.prompt.domain_id.title_title': 'Domain ID',
        'sharing.prompt.domain_id.linked_optional': 'Linked strategy domain ID (optional):',
        'sharing.prompt.objective_id.title_title': 'Objective ID',
        'sharing.prompt.objective_id.linked_optional': 'Linked strategy objective ID (optional):',
        'sharing.prompt.disposition_rationale.title_title': 'Disposition rationale',
        'sharing.prompt.disposition_rationale.optional_initial': 'Optional initial rationale:',
        'sharing.prompt.audit_signal.title_title': 'Audit signal title',
        'sharing.prompt.audit_signal.audit_input_signal_title': 'Audit input signal title:',
        'sharing.prompt.audit_signal.summary_title': 'Audit signal',
        'sharing.prompt.audit_signal.signal_summary': 'Signal summary:',
        'sharing.prompt.closure_notes.title_title': 'Closure notes',
        'sharing.prompt.closure_notes.notes': 'Closure notes:',
        'sharing.prompt.closure_category.title_title': 'Closure category',
        'sharing.prompt.closure_category.values': 'Closure category (resolved/merged/cancelled/deferred):',
        'sharing.prompt.disposition.title_title': 'Disposition',
        'sharing.prompt.disposition.values': 'Disposition:\nPending Review / Accepted into Audit Backlog / Merged with Existing Issue / Rejected / Not Applicable / Closed',
        'sharing.prompt.rationale.title_title': 'Rationale',
        'sharing.prompt.rationale.disposition_comments': 'Disposition rationale/comments:',
        'sharing.prompt.recognition.title_title': 'Recognition',
        'sharing.prompt.recognition.actor_id_to_recognize': 'Actor ID to recognize:',
        'sharing.prompt.recognition.reason': 'Reason:',
        'strategy.dialog.exported_title': 'Exported',
        'strategy.dialog.strategy_exported_to': 'Strategy evidence exported to:\n{path}',
        'strategy.dialog.candidate_disposition_denied': 'Only assigned reviewer/admin can set candidate disposition.',
        'governance.dialog.process_not_in_view': 'Process #{id} is not available in the current process list view.',
        'governance.dialog.asset_not_in_view': 'Asset #{id} is not available in the current assets list view.',
        'governance.dialog.request_changes_min_chars': 'Please enter at least 5 characters.',
        'governance.dialog.evidence_sheet_title': 'Evidence Sheet',
        'governance.dialog.export_evidence_title': 'Export Evidence Sheet',
        'governance.dialog.select_item_first': 'Select a Process/ADR/KA item first.',
        'governance.dialog.evidence_sheet_build_failed': 'Unable to build evidence sheet\n{error}',
        'governance.dialog.export_failed': 'Export failed\n{error}',
        'governance.dialog.evidence_exported_to': 'Evidence exported to\n{path}',
        'model.process.debug.current_user': 'Current user: {name} ({role})',
        'model.process.debug.selected_process': 'Selected process: {name} | version={v} | status={s} | classification={c}',
        'model.process.debug.editable': 'Editable: {value} — {reason}',
        'model.process.debug.publishable': 'Publishable: {value} — {reason}',
        'model.process.dialog.discard_draft_title': 'Discard draft',
        'model.process.dialog.discard_unsaved': 'Discard current unsaved draft?',
        'model.process.dialog.discard_and_open_selected': 'Discard current unsaved draft and open selected process?',
        'model.process.dialog.process_title': 'Process',
        'model.process.dialog.no_process_available': 'No process available. Click New to create one.',
        'model.process.dialog.task_filter_cleared_title': 'Task filter cleared',
        'model.process.dialog.task_filter_cleared_msg': 'Task added/updated, but it did not match the current filter. Filter was cleared to show all tasks.',
        'model.process.dialog.owner_validator_required': 'Owner and validator are required to publish.',
        'model.process.dialog.effective_date_required': 'Effective date is required to publish.',
        'model.process.dialog.selected_process_missing': 'Selected process no longer exists.',
        'model.process.calendar.select_effective_date': 'Select Effective Date',
        'model.process.calendar.select_adr_effective_date': 'Select ADR Effective Date',
        'model.process.calendar.day_mo': 'Mo',
        'model.process.calendar.day_tu': 'Tu',
        'model.process.calendar.day_we': 'We',
        'model.process.calendar.day_th': 'Th',
        'model.process.calendar.day_fr': 'Fr',
        'model.process.calendar.day_sa': 'Sa',
        'model.process.calendar.day_su': 'Su',
        'model.process.dialog.review_title': 'Review',
        'model.process.dialog.review_timestamp_updated': 'Review timestamp updated.',
        'model.process.dialog.workflow_title': 'Workflow',
        'impact.title': 'Procedure impact reviews',
        'impact.inbox': 'Corrections ({count})',
        'impact.owner': 'My requested corrections',
        'impact.owner_hint': 'Open the affected item. Edit its draft or create a new version, correct the content and update the procedure link. Submit for approval. The reviewer will verify the published correction.',
        'impact.waiting': 'Verification requires edited, approved content linked to the replacement procedure.',
        'impact.withdrawn': 'The procedure was retired. Remove its link and publish the corrected content before verification.',
        'impact.correction': 'Approved correction #{id} · {version}',
        'impact.open_correction': 'Open correction',
        'impact.deleted': 'Deleted asset #{id}',
        'impact.request': 'Requested change',
        'impact.legacy': 'Earlier manual decision without a recorded correction ID.',
        'impact.button': 'Impact reviews ({count})',
        'impact.hint': 'Review each asset affected by a procedure revision or retirement. Keep a historical link with a reason, or request a revision and verify it after checking the new content. This decision does not edit or republish the asset.',
        'impact.asset': 'Knowledge asset',
        'impact.source': 'Original procedure',
        'impact.target': 'Replacement',
        'impact.created': 'Opened',
        'impact.state': 'Status',
        'impact.pending': 'Pending',
        'impact.revise': 'Revision required',
        'impact.reviewed': 'Reviewed',
        'impact.keep': 'Keep historical link',
        'impact.done': 'Revision verified',
        'impact.history': 'Include completed reviews',
        'impact.open': 'Open asset',
        'impact.reason': 'Reason or verification evidence (required)',
        'impact.empty': 'No impact reviews available.',
        'impact.required': 'Enter a reason or the evidence you verified.',
        'impact.unavailable': 'This review is no longer available. Check your assignment and refresh.',
        'impact.close': 'Close',
        'process.v2.lifecycle.superseded': 'Superseded',
        'process.v2.filter.option.superseded': 'Superseded only',
        'model.process.dialog.confirm_retire': 'Retire this process? Existing links will be preserved. Active assets linked to the current version will be flagged for review.',
        'model.process.dialog.retire_denied': 'Only an administrator may retire a published or superseded procedure.',
        'model.process.dialog.referenced': 'This draft is still linked to other records. Review those links before deleting the draft.',
        'model.process.dialog.pending': 'Complete or discard the pending revision first.',
        'model.process.dialog.refresh': 'This procedure or your permissions have changed. Refresh and try again.',
        'model.process.dialog.delete_denied': 'Only the owning editor or an administrator may delete this draft.',
        'model.process.dialog.restricted_request_access': 'Restricted. Request access from Admin. {reason}',
        'model.process.dialog.delete_only_draft': 'Only drafts can be deleted. An administrator can retire a published or superseded process.',
        'model.process.dialog.confirm_delete_process': 'Delete process?',
        'model.process.dialog.delete_failed_title': 'Delete failed',
        'model.process.dialog.delete_failed_msg': 'Unable to delete Draft process #{id}: {error}',
        'model.process.dialog.confirm_discard_title': 'Confirm discard',
        'model.process.dialog.confirm_discard_msg': 'Discard this empty untitled draft? This cannot be undone.',
        'model.process.dialog.select_effective_date_title': 'Select Effective Date',
        'model.ka.dialog.select_effective_date_title': 'Select ADR Effective Date',
        'model.process.designer_title': 'Process Designer',
        'model.process.designer_subtitle': 'Create and edit process definitions and task sequence.',
        'model.process.search_label': 'Search:',
        'model.process.filter.include_draft': 'Include Draft',
        'model.process.filter.include_under_review': 'Include Under Review',
        'model.process.selected_id_template': 'Selected process ID: {value}',
        'model.process.field.name': 'Name:',
        'model.process.field.desc': 'Desc:',
        'model.process.filter_tasks_label': 'Filter Tasks:',
        'model.process.debug.current_user_default': 'Current user: —',
        'model.process.debug.selected_process_default': 'Selected process: —',
        'model.process.debug.editable_default': 'Editable: —',
        'model.process.debug.publishable_default': 'Publishable: —',
        'model.process.action_help_hint': "Action help: hover any button to see why it's enabled/disabled.",
        'model.process.no_process_selected': 'No process selected',
        'model.process.section.details': 'Process Details',
        'model.process.section.governance': 'Governance',
        'model.process.section.tasks': 'Tasks',
        'model.process.section.explain': 'Explain',
        'model.process.heading.id': 'ID',
        'model.process.heading.process_name': 'Process Name',
        'model.process.heading.employee': 'Employee',
        'model.process.heading.category': 'Category',
        'model.process.heading.subtype': 'Subtype',
        'model.process.heading.classification': 'Classification',
        'model.process.heading.group': 'Group',
        'model.process.heading.task_label': 'Task Label',
        'model.process.button.new': '🆕 New',
        'model.process.button.bookmark': '☆ Bookmark',
        'model.process.button.view_feedback': 'View feedback',
        'model.process.button.add_task': '➕ Add Task',
        'model.process.button.edit_task': '✏️ Edit Task',
        'model.process.button.delete_task': '🗑️ Delete Task',
        'model.process.button.move_up': '↑ Move Up',
        'model.process.button.move_down': '↓ Move Down',
        'model.process.button.save': '💾 Save',
        'model.process.button.submit_review': 'Submit for Review',
        'model.process.button.approve_publish': 'Approve Publish',
        'model.process.button.create_version': 'Create New Version',
        'model.process.button.retire': 'Retire',
        'model.process.button.mark_reviewed': 'Mark Reviewed',
        'model.process.button.delete': '🗑️ Delete',
        'model.process.button.discard_draft': 'Discard Draft',
        'model.process.button.request_access': 'Request Access',
        'model.process.menu.edit_task': 'Edit Task',
        'model.process.menu.delete_task': 'Delete Task',
        'model.process.tooltip.save': 'Save draft changes',
        'model.process.tooltip.delete': 'Delete an unreferenced draft (owning editor or administrator)',
        'model.process.tooltip.discard': 'Discard empty untitled draft',
        'model.process.tooltip.add_task': 'Add task',
        'model.process.tooltip.edit_task': 'Edit selected task',
        'model.process.tooltip.delete_task': 'Delete selected task',
        'model.process.tooltip.move_up': 'Move selected task up',
        'model.process.tooltip.move_down': 'Move selected task down',
        'model.process.tooltip.submit_review': 'Submit draft for review',
        'model.process.tooltip.approve_publish': 'Approve and publish',
        'model.process.tooltip.create_version': 'Create next minor version from published process',
        'model.process.tooltip.retire': 'Retire process',
        'model.process.tooltip.mark_reviewed': 'Mark review completion for published process',
        'model.process.tooltip.date_picker': 'Pick date from calendar',
        'model.process.tooltip.request_access': 'Contact Admin to request access.',
        'model.process.tooltip.bookmark': 'Save this item to My Work.',
        'model.ka.dialog.admin_editor_required': 'Admin/Editor required to save Decision Record draft.',
        'model.ka.dialog.delete_only_draft_admin': 'Delete allowed only for Draft Decision Record by Admin.',
        'strategy.tab.overview': 'Overview',
        'strategy.tab.editor': 'Strategy Editor',
        'strategy.tab.objectives': 'Objectives',
        'strategy.tab.domains': 'Priority Domains',
        'strategy.tab.roadmap': 'Roadmap',
        'strategy.tab.kpi': 'Performance Indicator Targets',
        'strategy.tab.review': 'Review / Decisions',
        'strategy.tab.candidates': 'Feedback Candidates',
        'strategy.overview.none': 'No active strategy.',
        'strategy.overview.title': 'KM Strategy Overview',
        'strategy.editor.strategy': 'Strategy',
        'sharing.tab.onboarding': 'Onboarding',
        'sharing.tab.routines': 'Contribution Routines',
        'sharing.tab.communities': 'Communities',
        'sharing.tab.feedback': 'Feedback / Improvement',
        'sharing.tab.recognition': 'Recognition',
        'sharing.metrics': 'Onboarding completed: {onboarding_completed}/{onboarding_total} | Active routines: {active_routines} | Communities: {active_communities} | Feedback open/resolved: {feedback_open}/{feedback_resolved} | Promotions: {feedback_promotions_total} | Improvement open/overdue: {improvement_actions_open}/{improvement_actions_overdue} | Recognition entries: {recognition_entries}',
        'search.bookmark.off': '☆ Bookmark',
        'search.bookmark.on': '⭐ Bookmarked',
        'search.ask.label': 'Ask:',
        'search.ask.placeholder': 'Type your question here...',
        'search.ask.button': 'Ask',
        'search.explain': 'Search by process name, description, or task keyword.',
        'search.results.summary': 'Results: 0',
        'search.feedback.solved': 'Solved ✅',
        'search.feedback.not_solved': 'Not solved ❌',
        'search.feedback.helpful': 'Helpful ✅',
        'search.feedback.not_helpful': 'Not helpful ❌',
        'search.hint.run_ask': 'Run Ask first',
        'search.hint.save_to_my_work': 'Save this item to My Work.',
        'search.hint.select_process_first': 'Select a process first.',
        'search.hint.open_saved_asset_first': 'Open a saved asset first.',
        'search.dialog.bookmark_unavailable_title': 'Bookmark unavailable',
        'search.bookmark.unavailable_restricted': 'Bookmark unavailable (restricted)',
        'search.bookmark.remove': 'Remove bookmark',
        'search.bookmark.add': 'Bookmark',
        'search.hint.open_ka_first': 'Open a Knowledge Article result first',
        'search.action.open_selected': 'Open Selected',
        'search.hint.select_result_first': 'Select a result row first',
        'search.hint.open_selected_result': 'Open selected result',
        'search.hint.double_click': 'Tip: double-click a result to open.',
        'search.empty.no_results': 'No matching results were found. Try another keyword or a broader phrase.',
        'search.hint.log_solved': 'Log solved for this query',
        'search.hint.log_not_solved': 'Log not solved for this query',
        'search.feedback.recorded': 'Feedback recorded',
        'search.hint.submit_new_query': 'Submit a new query to provide more feedback',
        'search.dialog.access_restricted_title': 'Access restricted',
        'search.hint.log_ka_helpful': 'Log Knowledge Article helpful feedback',
        'search.hint.log_ka_not_helpful': 'Log Knowledge Article not-helpful feedback',
        'search.feedback.ka_recorded': 'Knowledge Article feedback recorded',
        'search.v2.help.icon': '?',
        'search.v2.help.tooltip': 'How search works',
        'search.v2.help.title': 'How search works',
        'search.v2.help.body': "Search uses keyword matching across:\n\n  • Process names and descriptions\n  • Knowledge asset titles and content\n  • Tags and categories\n\nTips:\n  • Use simple keywords (e.g., 'onboarding' rather than 'how do I onboard')\n  • Try synonyms if you don't find what you need\n  • Use filters to narrow results by type or status\n  • Only items you can view appear in the results.",
        'search.v2.help.close': 'Close',
        'search.v2.search.placeholder': "Try: 'tax calculation', 'onboarding process', 'incident response'",
        'search.v2.search.button': '\U0001f50d  Ask',
        'search.v2.search.icon': '\U0001f50d',
        'search.v2.filter.type.label': 'Type:',
        'search.v2.filter.status.label': 'Status:',
        'search.v2.filter.type.all': 'All types',
        'search.v2.filter.type.processes': 'Processes',
        'search.v2.filter.type.knowledge_articles': 'Knowledge Articles',
        'search.v2.filter.type.decision_records': 'Decision Records',
        'search.v2.filter.type.procedures': 'Procedures',
        'search.v2.filter.type.faqs': 'FAQs',
        'search.v2.filter.type.checklists': 'Checklists',
        'search.v2.filter.type.lessons_learned': 'Lessons Learned',
        'search.v2.filter.status.all': 'All statuses',
        'search.v2.filter.status.published': 'Published',
        'search.v2.filter.status.under_review': 'Under Review',
        'search.v2.filter.status.draft': 'Draft',
        'search.v2.results.count_fmt': 'Results: {count} found',
        'search.v2.results.count_zero': '0 matching items',
        'search.v2.results.count_filtered_fmt': 'Results: {shown} shown ({total} total)',
        'search.v2.empty.initial.title': 'Type your question above to start searching',
        'search.v2.empty.initial.subtitle': 'Search across all processes and knowledge assets you have access to.',
        'search.v2.empty.no_results.title': "No results found for '{query}'",
        'search.v2.empty.no_results.subtitle': 'Try different keywords or check your spelling.',
        'search.v2.preview.empty': 'Select a result to see details',
        'search.v2.preview.summary_label': 'Summary',
        'search.v2.preview.owner_label': 'Owner',
        'search.v2.preview.updated_label': 'Last updated',
        'search.v2.preview.tags_label': 'Tags',
        'search.v2.preview.action.open': 'Open',
        'search.v2.preview.action.bookmark': '☆ Bookmark',
        'search.v2.preview.action.bookmarked': '⭐ Bookmarked',
        'search.v2.preview.restricted_message': "You don't have access to this item's content. Contact the owner to request access.",
        'search.v2.preview.no_excerpt': 'No preview available.',
        'search.v2.preview.unknown_owner': '—',
        'search.v2.preview.unknown_date': '—',
        'search.v2.preview.no_tags': '—',
        'search.v2.feedback.context_label': 'Was this result useful? Tell us:',
        'search.v2.feedback.toast': 'Thanks for your feedback!',
        'search.v2.feedback.help.icon': '?',
        'search.v2.feedback.help.tooltip': 'About feedback',
        'search.v2.feedback.help.title': 'About feedback',
        'search.v2.feedback.help.body': 'Your feedback helps improve the knowledge base.\n\n  • Solved / Not solved — for procedures, FAQs, and articles. Tell us if this resource solved your problem.\n\n  • Helpful / Not helpful — for general usefulness. Tell us if this was a good match for what you needed.\n\nYour feedback is anonymous and helps content owners identify gaps and improve materials.',
        'search.v2.lock.tooltip': "You don't have access to this item's content. Contact the owner to request access.",
        'search.v2.type_badge.process': 'Process',
        'search.v2.type_badge.knowledge_article': 'Knowledge Article',
        'search.v2.type_badge.decision_record': 'Decision Record',
        'search.v2.type_badge.procedure': 'Procedure',
        'search.v2.type_badge.faq': 'FAQ',
        'search.v2.type_badge.checklist': 'Checklist',
        'search.v2.type_badge.lessons_learned': 'Lessons Learned',
        'my_work.title': 'Role-adaptive workbench',
        'my_work.role_summary': 'Acting role: {role}. Tabs reflect allowed actions and capabilities.',
        'my_work.action.refresh': 'Refresh',
        'my_work.action.open': 'Open',
        'my_work.table.type': 'Type',
        'my_work.table.id': 'ID',
        'my_work.table.title': 'Title',
        'my_work.table.status': 'Status',
        'my_work.table.why_here': 'Why this is here',
        'my_work.table.next_actor': 'Who acts next',
        'my_work.table.when': 'Due / Relevant date',
        'my_work.table.action': 'Primary Action',
        'my_work.hint.select_row_open': 'Select a row to open.',
        'my_work.empty.default': 'No items to display.',
        'my_work.hint.select_item': 'Select an item to continue.',
        'my_work.hint.read_only': 'Read-only access: you can open this item, but workflow actions are not available.',
        'my_work.dialog.open_title': 'Open',
        'my_work.dialog.item_not_openable': 'Item is not openable.',
        'my_work.dialog.action_unavailable_title': 'Action unavailable',
        'knowledge_audit.filters.status': 'Status',
        'knowledge_audit.action.open_process': 'Open Process',
        'knowledge_audit.action.create_ka': 'Create Knowledge Article',
        'knowledge_audit.action.create_adr': 'Create Decision Record',
        'knowledge_audit.action.open_item': 'Open Item',
        'knowledge_audit.action.open_review_calendar': 'Open Review Calendar',
        'knowledge_audit.action.open_governance': 'Open Governance',
        'knowledge_audit.action.create_ka_from_query': 'Create Knowledge Article from query',
        'knowledge_audit.action.open_search': 'Open Search',
        'knowledge_audit.action.open_strategy': 'Open Strategy',
        'knowledge_audit.action.open_validation_queue': 'Open Validation Queue',
        'knowledge_audit.action.open_admin': 'Open Admin',
        'knowledge_audit.filters.title': 'Audit Filters',
        'knowledge_audit.filters.scope': 'Scope',
        'knowledge_audit.filters.institution': 'Institution',
        'knowledge_audit.filters.department': 'Department',
        'knowledge_audit.filters.type': 'Type',
        'knowledge_audit.filters.refresh': 'Refresh',
        'knowledge_audit.summary.title': 'Knowledge Audit Summary',
        'governance.validation.title': 'Validation Queue',
        'governance.validation.subtitle': 'Items awaiting pre-publication decision by assigned reviewer.',
        'governance.review.title': 'Review Calendar',
        'governance.review.subtitle': 'Published items assigned to you for periodic review (post-publication).',
        'governance.filter.type': 'Type',
        'governance.filter.status': 'Status',
        'governance.filter.classification': 'Classification',
        'governance.filter.only_mine': 'Only items assigned to me',
        'governance.review.filter.range': 'Range',
        'governance.review.filter.from': 'From',
        'governance.review.filter.to': 'To',
        'governance.review.filter.only_mine': 'Only assigned to me',
        'governance.action.export_queue': 'Export Queue Report',
        'governance.action.export_review_calendar': 'Export Review Calendar',
        'governance.action.export_overdue': 'Export Overdue',
        'governance.action.export_returned': 'Export Returned for Changes',
        'governance.action.export_stuck': 'Export Stuck/Exception',
        'governance.action.refresh': 'Refresh',
        'governance.action.open': 'Open',
        'governance.action.approve_publish': 'Approve Publish',
        'governance.action.request_changes': 'Request Changes',
        'governance.action.mark_reviewed': 'Mark Reviewed',
        'governance.action.mark_reviewed_periodic': 'Mark Reviewed (Periodic)',
        'governance.actions.title': 'Actions',
        'governance.status.ready': 'Ready',
        'governance.review.section.overdue': 'Overdue Reviews',
        'governance.review.section.upcoming': 'Upcoming Reviews',
        'governance.hint.select_validation_item': 'Select an item to continue. Validation actions apply to Under Review items.',
        'governance.hint.select_review_row': 'Select a row to act. Review Calendar supports periodic review actions only.',
        'governance.dialog.select_review_start': 'Select Review Range Start',
        'governance.dialog.select_review_end': 'Select Review Range End',
        'governance.dialog.action_unavailable': 'Action unavailable',
        'governance.dialog.open_title': 'Open',
        'governance.dialog.feedback_title': 'Feedback',
        'governance.dialog.no_feedback': 'No feedback found for this item.',
        'governance.table.type': 'Type',
        'governance.table.title': 'Title',
        'governance.table.status': 'Status',
        'governance.table.classification': 'Classification',
        'governance.table.access_group': 'Access Group',
        'governance.table.owner': 'Owner',
        'governance.table.validator': 'Validator',
        'governance.table.effective_date': 'Effective Date',
        'governance.table.next_review_date': 'Next Review Date',
        'governance.table.age_days': 'Age(days)',
        'governance.table.due_date': 'Due Date',
        'knowledge_audit.card.coverage.title': 'Coverage Gaps',
        'knowledge_audit.card.coverage.subtitle': 'Missing KA/ADR links',
        'knowledge_audit.audit.reco.coverage_one': 'Complete the missing published links for {count} process.',
        'knowledge_audit.audit.reco.overdue_one': 'Review {count} overdue published item and set its next review date.',
        'knowledge_audit.audit.reco.missing_schedule': 'Set the missing review dates for {count} published items.',
        'knowledge_audit.audit.reco.missing_schedule_one': 'Set the missing review date for {count} published item.',
        'knowledge_audit.audit.reco.missing_validator_one': 'Assign a validator to {count} published item.',
        'knowledge_audit.audit.reco.dependency_one': 'Review the workload of {count} actor with concentrated responsibilities.',
        'knowledge_audit.audit.reco.unsolved_one': 'Create an article to address {count} recurring unanswered query.',
        'knowledge_audit.audit.reco.low_help_one': 'Improve {count} article with poor feedback.',
        'knowledge_audit.audit.reco.slow_topics_one': 'Investigate slow retrieval for {count} frequent query.',
        'knowledge_audit.card.review.detail': 'Overdue {overdue} · Missing date {dates} · Missing validator {validators}',
        'knowledge_audit.audit.health.unavailable': 'No score available. The selection contains no published process.',
        'knowledge_audit.audit.health.details': '{day} · H = max(0, 100 − 5C − 5O − 5S − 3G)\nC (coverage gaps) = {c} · O (overdue) = {o} · S (unscheduled) = {s} · G (affected records) = {g}\nHeuristic points. See the help for limits and exclusions.',
        'knowledge_audit.filters.all': 'All',
        'knowledge_audit.filters.global': 'Global',
        'knowledge_audit.column.pid': 'PID',
        'knowledge_audit.column.process': 'Process',
        'knowledge_audit.column.department': 'Department',
        'knowledge_audit.column.has_ka': 'Published article',
        'knowledge_audit.column.has_adr': 'Published decision',
        'knowledge_audit.column.status': 'Status',
        'knowledge_audit.column.type': 'Type',
        'knowledge_audit.column.id': 'ID',
        'knowledge_audit.column.title': 'Title',
        'knowledge_audit.column.owner': 'Owner',
        'knowledge_audit.column.validator': 'Validator',
        'knowledge_audit.column.next_review': 'Next Review Date',
        'knowledge_audit.column.gap': 'Gap Type',
        'knowledge_audit.column.actor': 'Actor',
        'knowledge_audit.column.process_count': 'Process Count',
        'knowledge_audit.column.task_count': 'Task Count',
        'knowledge_audit.column.in': 'Handoffs In',
        'knowledge_audit.column.out': 'Handoffs Out',
        'knowledge_audit.column.risk': 'Risk Note',
        'knowledge_audit.column.query': 'Query',
        'knowledge_audit.column.count': 'Search Count',
        'knowledge_audit.column.success': 'Success Rate',
        'knowledge_audit.column.matches': 'Matching Assets',
        'knowledge_audit.column.signal': 'Gap Signal',
        'knowledge_audit.column.age': 'Age',
        'knowledge_audit.column.assigned': 'Assigned To',
        'knowledge_audit.column.feedback_id': 'Feedback ID',
        'knowledge_audit.column.category': 'Category',
        'knowledge_audit.column.promotion_status': 'Promotion Status',
        'knowledge_audit.column.disposition': 'Audit Disposition',
        'knowledge_audit.column.assigned_to': 'Owner',
        'knowledge_audit.column.rationale': 'Rationale',
        'knowledge_audit.column.created': 'Created',
        'knowledge_audit.column.updated': 'Updated',
        'knowledge_audit.card.review.title': 'Review gaps',
        'knowledge_audit.card.review.subtitle': 'Overdue reviews, missing dates or validators',
        'knowledge_audit.card.dependency.title': 'Dependency Risks',
        'knowledge_audit.card.dependency.subtitle': 'Actor concentration and bottlenecks',
        'knowledge_audit.card.search.title': 'Search-Supply Gaps',
        'knowledge_audit.card.search.subtitle': 'Unserved or unresolved search demand',
        'knowledge_audit.card.governance.title': 'Governance Integrity',
        'knowledge_audit.card.governance.subtitle': 'Metadata/workflow consistency issues',
        'knowledge_audit.section.coverage': 'Coverage Gaps',
        'knowledge_audit.section.review': 'Review Gaps',
        'knowledge_audit.section.dependency': 'Dependency Risk',
        'knowledge_audit.section.search': 'Search Demand vs Knowledge Supply',
        'knowledge_audit.section.governance': 'Governance Gaps',
        'knowledge_audit.section.promoted_feedback': 'Promoted Feedback Inputs',
        'knowledge_audit.section.recommendations': 'Recommendations',
        'search.table.type': 'Type',
        'search.table.name': 'Name',
        'search.table.status': 'Status',
        'search.table.version': 'Version',
        'search.table.classification': 'Classification',
        'search.restricted.process': '[Access denied] process #{id}',
        'search.restricted.asset': '[Access denied] Asset #{id}',
        'search.restricted.status': 'Access denied',
        'search.common.none': '—',
        'strategy.field.title': 'Title',
        'strategy.field.summary': 'Summary',
        'strategy.field.context_problem': 'Context/Problem',
        'strategy.field.scope': 'Scope',
        'strategy.field.version': 'Version',
        'strategy.field.owner_actor_id': 'Owner Actor ID',
        'strategy.field.reviewer_actor_id': 'Reviewer Actor ID',
        'strategy.field.effective_date': 'Effective Date (YYYY-MM-DD)',
        'strategy.field.review_frequency': 'Review Frequency',
        'strategy.field.next_review_date': 'Next Review Date (YYYY-MM-DD)',
        'strategy.field.notes': 'Notes',
        'strategy.action.new_draft': 'New Draft',
        'strategy.action.save': 'Save',
        'strategy.action.submit': 'Submit',
        'strategy.action.request_changes': 'Request Changes',
        'strategy.action.activate': 'Activate',
        'strategy.action.archive': 'Archive',
        'strategy.action.export_evidence': 'Export Evidence',
        'strategy.action.add': 'Add',
        'strategy.action.delete_selected': 'Delete selected',
        'strategy.candidate.action.mark_incorporated': 'Mark Incorporated',
        'strategy.candidate.action.keep_pending': 'Keep Pending',
        'strategy.candidate.action.reject': 'Reject Candidate',
        'strategy.candidate.action.superseded': 'Mark Superseded/Obsolete',
        'strategy.overview.none_yet': 'No active strategy yet.',
        'strategy.dialog.denied_title': 'Denied',
        'strategy.dialog.only_editor_admin': 'Only Editor/Admin can create strategy drafts.',
        'strategy.dialog.request_changes_title': 'Request changes',
        'strategy.dialog.comments_for_editor': 'Comments for the editor:',
        'strategy.dialog.changes_requested': 'Changes requested',
        'strategy.dialog.exported_title': 'Exported',
        'strategy.dialog.exported_body': 'Strategy evidence exported to:\n{path}',
        'strategy.new.default_title': 'New KM Strategy',
        'strategy.event.submitted_for_review': 'Submitted for strategy review',
        'strategy.event.approved_activated': 'Approved and activated',
        'strategy.event.archived_by_admin': 'Archived by admin',
        'sharing.common.yes': 'Yes',
        'sharing.common.no': 'No',
        'sharing.common.none': '—',
        'sharing.common.all': 'All',
        'sharing.common.apply': 'Apply',
        'sharing.community.unassigned': 'Unassigned',
        'sharing.status.active': 'Active',
        'sharing.status.inactive': 'Inactive',
        'sharing.status.overdue_fmt': '{status} (Overdue)',
        'sharing.feedback.fallback_title': 'Feedback #{id}',
        'sharing.feedback.heading': 'Feedback / Improvement',
        'sharing.routines.heading': 'Contribution routines',
        'sharing.communities.heading': 'Communities of practice',
        'sharing.recognition.heading': 'Recognition log',
        'sharing.onboarding.title': 'Role-aware onboarding checklist',
        'sharing.onboarding.action.mark_completed': 'Mark selected completed',
        'sharing.onboarding.action.add_item': 'Add onboarding item',
        'sharing.routine.action.create': 'Create routine',
        'sharing.community.action.create': 'Create community',
        'sharing.community.action.join_selected': 'Join selected',
        'sharing.community.action.add_highlight': 'Add highlight',
        'sharing.community.highlights': 'Community highlights',
        'sharing.feedback.filter.category': 'Category',
        'sharing.feedback.filter.status': 'Status',
        'sharing.feedback.action.submit': 'Submit feedback',
        'sharing.feedback.action.resolve_selected': 'Resolve selected',
        'sharing.feedback.action.promote_audit': 'Promote → Audit Input',
        'sharing.feedback.action.promote_strategy': 'Promote → Strategy Candidate',
        'sharing.feedback.action.promote_improvement': 'Promote → Improvement Action',
        'sharing.feedback.action.review_promotion': 'Review selected promotion',
        'sharing.feedback.action.set_audit_disposition': 'Set Audit Input Disposition',
        'sharing.feedback.action.export_dossier': 'Export Feedback Dossier',
        'sharing.feedback.linked_promotions': 'Linked promotions',
        'sharing.improvement.title': 'Improvement Actions',
        'sharing.improvement.action.set_in_progress': 'Set In Progress',
        'sharing.improvement.action.set_closed': 'Set Closed',
        'sharing.recognition.action.issue': 'Issue recognition',
        'my_work.action.view_feedback': 'View Feedback',
        'my_work.action.submit_for_review': 'Submit for Review',
        'my_work.action.open_for_revision': 'Open for Revision',
        'my_work.action.review': 'Review',
        'my_work.action.approve_publish': 'Approve Publish',
        'my_work.action.request_changes': 'Request Changes',
        'my_work.action.mark_reviewed': 'Mark Reviewed',
        'my_work.action.fix': 'Fix',
        'my_work.tab.recent_items.title': 'Recent Items',
        'my_work.tab.recent_items.subtitle': 'Recently consulted knowledge.',
        'my_work.tab.saved_items.title': 'Saved Items',
        'my_work.tab.saved_items.subtitle': 'Saved for quick access.',
        'my_work.tab.accessible_published.title': 'Accessible Published Items',
        'my_work.tab.accessible_published.subtitle': 'Knowledge currently available to you.',
        'my_work.tab.my_drafts.title': 'My Drafts',
        'my_work.tab.my_drafts.subtitle': 'Draft items you are responsible for completing.',
        'my_work.tab.returned_changes.title': 'Returned for Changes',
        'my_work.tab.returned_changes.subtitle': 'Items sent back to you with reviewer feedback.',
        'my_work.tab.submission_fixes.title': 'Awaiting Submission Fixes',
        'my_work.tab.submission_fixes.subtitle': 'Drafts that cannot yet be submitted for validation.',
        'my_work.tab.submitted_waiting.title': 'Awaiting Reviewer',
        'my_work.tab.submitted_waiting.subtitle': 'Items you submitted that are awaiting reviewer validation.',
        'my_work.tab.published_due_revision.title': 'Published Items Needing Content Revision',
        'my_work.tab.published_due_revision.subtitle': 'Published items you own that may need content updates (separate from reviewer periodic Mark Reviewed actions).',
        'my_work.tab.validation_assigned.title': 'Validation Queue Assigned to Me',
        'my_work.tab.validation_assigned.subtitle': 'Items awaiting your validation decision (pre-publication).',
        'my_work.tab.periodic_assigned.title': 'Periodic Reviews Assigned to Me',
        'my_work.tab.periodic_assigned.subtitle': 'Published items assigned to you for periodic review (post-publication).',
        'my_work.tab.overdue_assigned.title': 'Overdue Reviews Assigned to Me',
        'my_work.tab.overdue_assigned.subtitle': 'Published items assigned to you that are overdue for periodic review.',
        'my_work.tab.recently_reviewed.title': 'Recently Reviewed by Me',
        'my_work.tab.recently_reviewed.subtitle': 'Your recent periodic review activity (informational).',
        'my_work.tab.returned_sent_back.title': 'Returned Decisions / Sent Back',
        'my_work.tab.returned_sent_back.subtitle': 'Items you returned with requested changes.',
        'my_work.tab.stuck_items.title': 'Stuck Items',
        'my_work.tab.stuck_items.subtitle': 'Items stuck in workflow and needing intervention.',
        'my_work.tab.broken_governance.title': 'Orphaned / Broken Governance',
        'my_work.tab.broken_governance.subtitle': 'Items with governance integrity problems.',
        'my_work.tab.overdue_issues.title': 'Overdue Governance Issues',
        'my_work.tab.overdue_issues.subtitle': 'Published items with missed review deadlines.',
        'my_work.tab.exception_queue.title': 'Exception Queue',
        'my_work.tab.exception_queue.subtitle': 'Exceptional cases requiring supervision.',
        'my_work.tab.global_snapshot.title': 'Global Snapshot',
        'my_work.tab.global_snapshot.subtitle': 'High-level governance workload.',
        'my_work.empty.my_drafts': 'You have no draft items assigned right now.',
        'my_work.empty.returned_changes': 'Nothing is currently waiting on your requested updates.',
        'my_work.empty.validation_assigned': 'No items are currently waiting for your validation decision.',
        'my_work.empty.periodic_assigned': 'No published items are currently assigned to you for periodic review.',
        'my_work.empty.overdue_assigned': 'Great news—no assigned periodic reviews are overdue right now.',
        'my_work.empty.accessible_published': 'No published items are currently available in your access scope.',
        'my_work.empty.exception_queue': 'No governance exceptions need intervention right now.',
        # My Tasks – role-aware banner, short tab labels, help popups, empty states
        'my_tasks.banner.admin': "You're viewing system-wide governance issues. These are problems that need administrator attention to keep the knowledge base healthy.",
        'my_tasks.banner.editor': "These are your draft items, reviewer feedback to act on, and published items you own that may need updates.",
        'my_tasks.banner.reviewer': "These are items waiting for your validation decisions and periodic reviews you're assigned to.",
        'my_tasks.banner.viewer': "Track your bookmarks, recently viewed items, and items you've subscribed to.",
        'my_tasks.tab.stuck_items': 'Stuck Items',
        'my_tasks.tab.broken_governance': 'Orphaned Items',
        'my_tasks.tab.overdue_issues': 'Overdue',
        'my_tasks.tab.exception_queue': 'Exceptions',
        'my_tasks.tab.global_snapshot': 'Snapshot',
        'my_tasks.tab.my_drafts': 'My Drafts',
        'my_tasks.tab.returned_changes': 'Returned to Me',
        'my_tasks.tab.submission_fixes': 'Need Fixes',
        'my_tasks.tab.submitted_waiting': 'With Reviewer',
        'my_tasks.tab.published_due_revision': 'Needs Revision',
        'my_tasks.tab.validation_assigned': 'Validation Queue',
        'my_tasks.tab.periodic_assigned': 'Periodic Reviews',
        'my_tasks.tab.overdue_assigned': 'Overdue',
        'my_tasks.tab.recently_reviewed': 'Recently Reviewed',
        'my_tasks.tab.returned_sent_back': 'Sent Back',
        'my_tasks.tab.recent_items': 'Recent Items',
        'my_tasks.tab.saved_items': 'Saved Items',
        'my_tasks.tab.accessible_published': 'Accessible Items',
        'my_tasks.subtitle.stuck_items': 'Items frozen in the workflow that need your intervention.',
        'my_tasks.subtitle.broken_governance': 'Items missing critical governance metadata.',
        'my_tasks.subtitle.overdue_issues': 'Published items with missed review deadlines.',
        'my_tasks.subtitle.exception_queue': 'Exceptional cases requiring administrator supervision.',
        'my_tasks.subtitle.global_snapshot': 'A high-level view of the governance workload.',
        'my_tasks.subtitle.my_drafts': 'Items you are working on but have not yet submitted for review.',
        'my_tasks.subtitle.returned_changes': 'Items reviewers sent back to you with feedback.',
        'my_tasks.subtitle.submission_fixes': 'Drafts that cannot yet be submitted because something is missing.',
        'my_tasks.subtitle.submitted_waiting': 'Items you have submitted that are now under review.',
        'my_tasks.subtitle.published_due_revision': 'Published items you own that may need content updates.',
        'my_tasks.subtitle.validation_assigned': 'Items awaiting your initial validation decision.',
        'my_tasks.subtitle.periodic_assigned': 'Published items you are assigned to review periodically.',
        'my_tasks.subtitle.overdue_assigned': 'Periodic reviews you are assigned to that are overdue.',
        'my_tasks.subtitle.recently_reviewed': 'Your recent periodic review activity.',
        'my_tasks.subtitle.returned_sent_back': 'Items you sent back to editors with requested changes.',
        'my_tasks.subtitle.recent_items': 'Items you have recently viewed.',
        'my_tasks.subtitle.saved_items': 'Items you have bookmarked for quick access.',
        'my_tasks.subtitle.accessible_published': 'Published items currently available in your access scope.',
        'my_tasks.help.title_fmt': 'About: {title}',
        'my_tasks.help.description_label': 'Description',
        'my_tasks.help.action_label': 'What to do',
        'my_tasks.help.close': 'Close',
        'my_tasks.help_icon.tooltip': 'What is this tab?',
        'my_tasks.help.stuck_items.description': 'These are items frozen in workflow that need administrator intervention. They might be stuck because the assigned reviewer is unavailable or the workflow encountered an error.',
        'my_tasks.help.stuck_items.action': 'Open the item to investigate, then unblock or reassign as needed.',
        'my_tasks.help.broken_governance.description': 'Items missing critical governance metadata like a validator or review schedule. These cannot proceed through their lifecycle until the missing information is added.',
        'my_tasks.help.broken_governance.action': 'Open the item and assign the missing fields.',
        'my_tasks.help.overdue_issues.description': 'Published items whose periodic review deadline has passed without being reviewed.',
        'my_tasks.help.overdue_issues.action': 'Open each item and either trigger a review or reassign it to an active reviewer.',
        'my_tasks.help.exception_queue.description': 'Exceptional cases that fall outside normal workflow rules and need administrator judgement.',
        'my_tasks.help.exception_queue.action': 'Investigate the exception, then resolve, dismiss, or escalate.',
        'my_tasks.help.global_snapshot.description': 'A high-level view of governance workload across the knowledge base.',
        'my_tasks.help.global_snapshot.action': 'Use this snapshot to spot bottlenecks and reassign workload.',
        'my_tasks.help.my_drafts.description': "Items you're currently working on but haven't yet submitted for review. You can edit, save, or submit these at any time.",
        'my_tasks.help.my_drafts.action': 'Click an item to continue editing or submit it for review.',
        'my_tasks.help.returned_changes.description': 'Items a reviewer sent back to you with feedback. You need to address the feedback before resubmitting.',
        'my_tasks.help.returned_changes.action': 'Open the item, read the feedback, make the requested changes, then submit again.',
        'my_tasks.help.submission_fixes.description': "Drafts that fail submission requirements (missing required fields, no validator assigned, etc.). The system has identified what's preventing submission.",
        'my_tasks.help.submission_fixes.action': 'Open the item to see what needs fixing, complete the requirements, then submit for review.',
        'my_tasks.help.submitted_waiting.description': "Items you've submitted that are now being reviewed. You cannot edit them while under review.",
        'my_tasks.help.submitted_waiting.action': "Wait for the reviewer's decision. If approved, the item becomes Published. If sent back, it will appear in 'Returned to Me'.",
        'my_tasks.help.published_due_revision.description': 'Published items you own that may benefit from a content refresh based on age or events.',
        'my_tasks.help.published_due_revision.action': 'Open the item to update its content, then resubmit through the normal flow.',
        'my_tasks.help.validation_assigned.description': 'Items waiting for your initial validation before they can be published. You should review the content and either approve, request changes, or reject.',
        'my_tasks.help.validation_assigned.action': 'Click an item, review it carefully, then choose: Approve Publish, Request Changes, or Reject.',
        'my_tasks.help.periodic_assigned.description': 'Published items you are assigned to review periodically to ensure they remain accurate and current. The review schedule is set per item.',
        'my_tasks.help.periodic_assigned.action': "Open each item, verify it's still accurate, then click 'Mark Reviewed' to confirm or 'Request Changes' if updates are needed.",
        'my_tasks.help.overdue_assigned.description': 'Periodic reviews assigned to you whose due date has passed.',
        'my_tasks.help.overdue_assigned.action': 'Open each item and complete the review as soon as possible.',
        'my_tasks.help.recently_reviewed.description': 'Your recent periodic review activity. This view is informational and helps you track your work.',
        'my_tasks.help.recently_reviewed.action': 'No action required — open an item to view its current state.',
        'my_tasks.help.returned_sent_back.description': 'Items you returned to editors with requested changes. They are waiting on the editor to address your feedback.',
        'my_tasks.help.returned_sent_back.action': 'No action required — these are waiting on editors.',
        'my_tasks.help.recent_items.description': 'Items you have recently viewed.',
        'my_tasks.help.recent_items.action': 'Click an item to reopen it.',
        'my_tasks.help.saved_items.description': 'Items you have bookmarked for quick access.',
        'my_tasks.help.saved_items.action': 'Click an item to open it. Remove the bookmark if you no longer need it here.',
        'my_tasks.help.accessible_published.description': 'Published items currently available in your access scope.',
        'my_tasks.help.accessible_published.action': 'Click an item to open and read it.',
        'my_tasks.empty.message.all_clear': "Nothing here. You're all caught up!",
        'my_tasks.empty.message.my_drafts': 'No drafts yet. Create one to get started.',
        'my_tasks.empty.message.recent_items': 'No recent activity yet.',
        'my_tasks.empty.message.saved_items': 'No bookmarks yet.',
        'my_tasks.empty.message.accessible_published': 'No published items are available in your access scope.',
        'my_tasks.empty.action.new_asset': 'Open Capture Wizard',
        'my_tasks.empty.action.new_process': 'Open Process Wizard',
        'my_tasks.tab_label_fmt': '{title} ({count})',
        'my_tasks.table.due_date': 'Due Date',
        'my_tasks.table.action': 'Action',
        'my_tasks.table.next_step': 'Next Step',
        # Governance – decisions / meetings / RACI
        'governance.dialog.access_denied': 'Access Denied',
        'governance.dialog.error_title': 'Error',
        'governance.decisions.title': 'Decisions',
        'governance.decisions.action.new': 'New Decision',
        'governance.decisions.col.id': 'ID',
        'governance.decisions.col.date': 'Date',
        'governance.decisions.col.summary': 'Summary',
        'governance.decisions.col.owner': 'Owner',
        'governance.decisions.col.status': 'Status',
        'governance.decisions.col.due_date': 'Due Date',
        'governance.decisions.dialog.new_title': 'New Decision',
        'governance.decisions.dialog.edit_title': 'Edit Decision',
        'governance.decisions.dialog.view_title': 'Decision #{id}',
        'governance.decisions.error.close_not_owner': 'Only the decision owner, Reviewers, or Admins can close this decision.',
        'governance.decisions.status.selected': 'Selected decision #{id}',
        'governance.decisions.field.date': 'Date',
        'governance.decisions.field.summary': 'Summary',
        'governance.decisions.field.rationale': 'Rationale',
        'governance.decisions.field.owner_actor_id': 'Owner',
        'governance.decisions.field.status': 'Status',
        'governance.decisions.field.due_date': 'Due Date',
        'governance.decisions.error.only_reviewer_admin': 'Only Reviewers and Admins can record decisions.',
        'governance.decisions.validation.summary_required': 'Summary is required.',
        'governance.meetings.title': 'Meetings',
        'governance.meetings.action.record': 'Record Meeting',
        'governance.meetings.col.id': 'ID',
        'governance.meetings.col.type': 'Type',
        'governance.meetings.col.scheduled': 'Scheduled',
        'governance.meetings.col.actual': 'Held',
        'governance.meetings.col.summary': 'Summary',
        'governance.meetings.dialog.record_title': 'Record Meeting',
        'governance.meetings.dialog.view_title': 'Meeting #{id}',
        'governance.meetings.dialog.edit_title': 'Edit Meeting #{id}',
        'governance.meetings.status.selected': 'Selected meeting #{id}',
        'governance.meetings.field.type': 'Type',
        'governance.meetings.field.scheduled': 'Scheduled Date',
        'governance.meetings.field.actual': 'Actual Date',
        'governance.meetings.field.attendees': 'Attendees',
        'governance.meetings.field.summary': 'Summary',
        'governance.meetings.field.decision_ids': 'Linked Decision IDs',
        'governance.meetings.error.only_reviewer_admin': 'Only Reviewers and Admins can record meetings.',
        'governance.meetings.validation.type_required': 'Meeting type is required.',
        'governance.raci.title': 'RACI Responsibility Matrix',
        'governance.raci.subtitle': 'Roles and responsibilities across KM activities.',
        'governance.raci.action.add_activity': 'Add Activity',
        'governance.raci.col.activity': 'Activity',
        'governance.raci.dialog.add_activity_title': 'Add Activity',
        'governance.raci.dialog.edit_activity_title': 'Edit Activity',
        'governance.raci.dialog.activity_name_prompt': 'Activity name',
        'governance.raci.dialog.remove_title': 'Remove Activity',
        'governance.raci.dialog.remove_confirm': 'Remove activity "{name}"? This cannot be undone.',
        'governance.raci.error.only_admin': 'Only Admins can edit the RACI Responsibility Matrix.',
        'governance.raci.legend.responsible': 'R — Responsible',
        'governance.raci.legend.accountable': 'A — Accountable',
        'governance.raci.legend.consulted': 'C — Consulted',
        'governance.raci.legend.informed': 'I — Informed',
        'governance.raci.validation.activity_required': 'Activity name is required.',
        'governance.raci.role.sponsor': 'Sponsor',
        'governance.raci.role.gov_committee': 'Gov Committee',
        'governance.raci.role.km_lead': 'KM Lead',
        'governance.raci.role.process_owner': 'Process Owner',
        'governance.raci.role.knowledge_owner': 'Knowledge Owner',
        'governance.raci.role.validator': 'Validator',
        'governance.raci.role.repo_admin': 'Repo Admin',
        'governance.raci.role.security': 'Security',
        'governance.raci.role.quality': 'Quality',
        'governance.tab.validation_queue': 'Validation Queue',
        'governance.tab.review_calendar': 'Review Calendar',
        'governance.tab.decisions': 'Decisions',
        'governance.tab.meetings': 'Meetings',
        'governance.tab.raci_matrix': 'RACI Responsibility Matrix',
        'governance.status.select_row': 'Select a row to act.',
        'governance.status.selected_row': 'Selected {type} #{id} | Periodic review: {reason}',
        'governance.status.items_count': '{count} items',
        'governance.badge.set_custom_dates': 'Set custom From/To dates',
        'governance.badge.overdue_upcoming': 'Overdue: {overdue} | Upcoming: {upcoming}',
        'governance.hint.no_assigned_reviews': 'No published items are currently assigned to you for periodic review.',
        'governance.hint.no_reviews_in_range': 'No published items are due for periodic review in the selected date range.',
        'governance.asset.readonly_title': 'Read-only Asset #{id}',
        'governance.asset.meta.type': 'Type: {value}',
        'governance.asset.meta.title': 'Title: {value}',
        'governance.asset.meta.status': 'Status: {value}',
        'governance.asset.meta.classification': 'Classification: {value}',
        'governance.asset.meta.process_id': 'Process ID: {value}',
        'governance.asset.meta.untitled': 'Untitled',
        'governance.asset.no_details': 'No additional read-only details available for this asset.',
        'governance.asset.field.asset_type': 'Asset Type',
        'governance.asset.field.title': 'Title',
        'governance.asset.field.status': 'Status',
        'governance.asset.field.classification': 'Classification',
        'governance.asset.field.process_id': 'Process ID',
        'governance.asset.field.owner_actor_id': 'Owner',
        'governance.asset.field.validator_actor_id': 'Validator',
        'governance.asset.field.effective_date': 'Effective Date',
        'governance.asset.field.review_frequency_months': 'Review Frequency (Months)',
        'governance.asset.field.next_review_date': 'Next Review Date',
        'governance.asset.field.tags': 'Tags',
        'governance.asset.field.version': 'Version',
        'governance.dialog.request_changes_prompt': 'Write the changes requested (will be shown to the owner/editor).',
        'governance.feedback.none': 'No feedback',
        'governance.feedback.open_requested': 'Open requested changes',
        'governance.feedback.banner': 'Changes requested by {who} on {when}.',
        'governance.feedback.actor_placeholder': 'Actor #{id}',
        'governance.feedback.reviewer_fallback': 'Reviewer',
        'governance.feedback.popup_title': 'Requested changes',
        'governance.timeline.panel_title': 'Governance History',
        'governance.timeline.no_selection': 'No item selected. Choose a Process, Decision Record, or Knowledge Article to view governance history.',
        'governance.timeline.stats': 'Timeline',
        'governance.timeline.empty_initial': 'No timeline events to show yet.',
        'governance.timeline.empty_filtered': 'No timeline events match this filter yet.',
        'governance.timeline.stats_count': 'Timeline • {count} events',
        'governance.timeline.system': 'System',
        'governance.timeline.view_label': 'View',
        'governance.timeline.sort_label': 'Sort',
        'governance.timeline.snapshot': 'Status: {status} | Version: {version} | Owner: {owner} | Validator: {validator} | Effective: {effective} | Next review: {next_review} | Latest action: {latest} | Last updated: {updated}',
        'governance.evidence.open_button': 'Evidence Sheet',
        'governance.evidence.export_button': 'Export Evidence Sheet',
        'governance.evidence.dialog_title': 'Evidence Sheet — {kind} #{id}',
        'governance.evidence.section.snapshot': 'Current Governance Snapshot',
        'governance.evidence.section.identity': 'Identity',
        'governance.evidence.section.ownership': 'Governance Ownership',
        'governance.evidence.section.dates': 'Governance Dates',
        'governance.evidence.section.timeline': 'Timeline / History',
        'governance.evidence.section.feedback': 'Review / Feedback Evidence',
        'governance.evidence.section.version_lineage': 'Version Lineage',
        'governance.evidence.helpful': 'Helpful',
        'governance.evidence.not_helpful': 'Not Helpful',
        'governance.evidence.unknown_actor': 'Unknown',
        'governance.evidence.notes_prefix': 'Notes: {value}',
        'governance.evidence.filetype.markdown': 'Markdown',
        'governance.evidence.filetype.html': 'HTML',
        'governance.evidence.field.status': 'Status',
        'governance.evidence.field.version': 'Version',
        'governance.evidence.field.owner': 'Owner',
        'governance.evidence.field.validator': 'Validator',
        'governance.evidence.field.effective_date': 'Effective Date',
        'governance.evidence.field.next_review_date': 'Next Review Date',
        'governance.evidence.field.review_frequency_months': 'Review Frequency (Months)',
        'governance.evidence.field.last_reviewed_at': 'Last Reviewed At',
        'governance.evidence.field.approved_at': 'Approved At',
        'governance.evidence.field.created_at': 'Created At',
        'governance.evidence.field.updated_at': 'Updated At',
        'governance.evidence.field.supersedes_process_id': 'Supersedes Process ID',
        'governance.evidence.field.latest_action': 'Latest Action',
        'governance.evidence.field.latest_actor': 'Latest Actor',
        'governance.evidence.field.latest_ts': 'Latest Timestamp',
        'governance.evidence.field.id': 'ID',
        'governance.evidence.field.asset_type': 'Asset Type',
        'governance.evidence.field.title': 'Title',
        'governance.evidence.field.classification': 'Classification',
        'governance.evidence.field.access_group_id': 'Access Group ID',
        'governance.evidence.field.institution': 'Institution',
        'governance.evidence.field.department': 'Department',
        'governance.decisions.status.all': 'All',
        'governance.decisions.status.open': 'Open',
        'governance.decisions.status.in_progress': 'In Progress',
        'governance.decisions.status.closed': 'Closed',
        'governance.meetings.type.all': 'All',
        'governance.meetings.type.weekly': 'Weekly',
        'governance.meetings.type.monthly': 'Monthly',
        'governance.meetings.type.quarterly': 'Quarterly',
        # Knowledge Audit – Knowledge Map, Risk Register, Questionnaire
        'knowledge_audit.dialog.access_denied': 'Access Denied',
        'knowledge_audit.km_map.action.new_entry': 'New Entry',
        'knowledge_audit.km_map.col.id': 'ID',
        'knowledge_audit.km_map.col.domain': 'Domain',
        'knowledge_audit.km_map.col.process': 'Process',
        'knowledge_audit.km_map.col.holder': 'Holder',
        'knowledge_audit.km_map.col.criticality': 'Criticality',
        'knowledge_audit.km_map.col.state': 'Current State',
        'knowledge_audit.km_map.col.priority': 'Capture Priority',
        'knowledge_audit.km_map.dialog.new_title': 'New Knowledge Map Entry',
        'knowledge_audit.km_map.error.no_permission': 'You do not have permission to add knowledge map entries.',
        'knowledge_audit.km_map.field.capture_priority': 'Capture Priority',
        'knowledge_audit.km_map.field.criticality': 'Criticality',
        'knowledge_audit.km_map.field.current_state': 'Current State',
        'knowledge_audit.km_map.field.domain_required': 'Domain',
        'knowledge_audit.km_map.field.gap_description': 'Gap Description',
        'knowledge_audit.km_map.field.holder': 'Holder',
        'knowledge_audit.km_map.field.notes': 'Notes',
        'knowledge_audit.km_map.field.process': 'Process',
        'knowledge_audit.km_map.filter.criticality': 'Criticality:',
        'knowledge_audit.km_map.validation.domain_required': 'Domain is required.',
        'knowledge_audit.questionnaire.title': 'Audit Questionnaire',
        'knowledge_audit.questionnaire.subtitle': 'Rate each statement from 0 (not applicable) to 5 (fully in place).',
        'knowledge_audit.questionnaire.action.submit': 'Submit Responses',
        'knowledge_audit.questionnaire.col.audit_date': 'Audit Date',
        'knowledge_audit.questionnaire.col.avg_score': 'Average',
        'knowledge_audit.questionnaire.col.respondent': 'Respondent',
        'knowledge_audit.questionnaire.col.responses': 'Responses',
        'knowledge_audit.questionnaire.col.total_score': 'Total Score',
        'knowledge_audit.questionnaire.error.no_permission': 'You do not have permission to submit responses.',
        'knowledge_audit.questionnaire.notes_label': 'Notes',
        'knowledge_audit.questionnaire.past_submissions': 'Past Submissions',
        'knowledge_audit.questionnaire.score_label': 'Score',
        'knowledge_audit.questionnaire.submitted_title': 'Responses Submitted',
        'knowledge_audit.questionnaire.submitted_message': 'All {count} responses saved for {date}.',
        'knowledge_audit.questionnaire.km_q01': 'Does your organization have documented processes for knowledge capture?',
        'knowledge_audit.questionnaire.km_q02': 'Are lessons learned systematically recorded after projects or activities?',
        'knowledge_audit.questionnaire.km_q03': 'Is critical knowledge mapped to key personnel and roles?',
        'knowledge_audit.questionnaire.km_q04': 'Are knowledge holders cross-trained to reduce single-point-of-failure risk?',
        'knowledge_audit.questionnaire.km_q05': 'Does your organization have a formal knowledge retention policy?',
        'knowledge_audit.questionnaire.km_q06': 'Are knowledge assets regularly reviewed and kept up to date?',
        'knowledge_audit.questionnaire.km_q07': 'Is there a searchable, accessible repository of organizational knowledge?',
        'knowledge_audit.questionnaire.km_q08': 'Are new employees provided structured access to organizational knowledge?',
        'knowledge_audit.questionnaire.km_q09': 'Does leadership actively promote and incentivize knowledge sharing?',
        'knowledge_audit.questionnaire.km_q10': 'Is there a systematic process to identify and address knowledge gaps?',
        'knowledge_audit.risk.action.new': 'New Risk',
        'knowledge_audit.risk.col.id': 'ID',
        'knowledge_audit.risk.col.domain': 'Domain',
        'knowledge_audit.risk.col.description': 'Description',
        'knowledge_audit.risk.col.type': 'Type',
        'knowledge_audit.risk.col.likelihood': 'Likelihood',
        'knowledge_audit.risk.col.impact': 'Impact',
        'knowledge_audit.risk.col.status': 'Status',
        'knowledge_audit.risk.dialog.new_title': 'New Risk',
        'knowledge_audit.risk.error.no_permission': 'You do not have permission to add risks.',
        'knowledge_audit.risk.field.description_required': 'Description',
        'knowledge_audit.risk.field.domain_required': 'Domain',
        'knowledge_audit.risk.field.impact': 'Impact',
        'knowledge_audit.risk.field.likelihood': 'Likelihood',
        'knowledge_audit.risk.field.linked_process': 'Linked Process',
        'knowledge_audit.risk.field.mitigation': 'Mitigation',
        'knowledge_audit.risk.field.owner': 'Owner',
        'knowledge_audit.risk.field.status': 'Status',
        'knowledge_audit.risk.field.type': 'Type',
        'knowledge_audit.risk.filter.status': 'Status:',
        'knowledge_audit.risk.validation.domain_and_description_required': 'Domain and description are required.',
        # Insights – KPI, Review, Evidence Pack
        'insights.dialog.not_allowed_title': 'Not Allowed',
        'insights.kpi.title': 'Performance Indicators (KPIs) Dashboard',
        'insights.kpi.subtitle': 'Track governance and operational Performance Indicators (KPIs) across review periods.',
        'insights.kpi.action.record': 'Record Performance Indicator',
        'insights.kpi.action.reset_filters': 'Reset Filters',
        'insights.kpi.col.metric': 'Metric',
        'insights.kpi.col.period': 'Period',
        'insights.kpi.col.target': 'Target',
        'insights.kpi.col.actual': 'Actual',
        'insights.kpi.col.unit': 'Unit',
        'insights.kpi.col.gap': 'Gap',
        'insights.kpi.col.notes': 'Notes',
        'insights.kpi.col.recorded_by': 'Recorded By',
        'insights.kpi.filter.metric': 'Metric:',
        'insights.kpi.filter.period': 'Period:',
        'insights.kpi.dialog.record_title': 'Record Performance Indicator',
        'insights.kpi.field.metric_name': 'Metric Name',
        'insights.kpi.field.period': 'Period',
        'insights.kpi.field.target_value': 'Target Value',
        'insights.kpi.field.actual_value': 'Actual Value',
        'insights.kpi.field.unit': 'Unit',
        'insights.kpi.field.notes': 'Notes',
        'insights.kpi.error.only_reviewer_admin': 'Only Reviewers and Admins can record Performance Indicator values.',
        'insights.kpi.validation.period_metric_required': 'Period and metric name are required.',
        'insights.kpi.validation.numeric_values': 'Target and actual values must be numeric.',
        'insights.review.title': 'Review Log',
        'insights.review.subtitle': 'Summaries of periodic governance reviews.',
        'insights.review.action.new': 'New Review',
        'insights.review.action.close': 'Close',
        'insights.review.col.period': 'Period',
        'insights.review.col.scope': 'Scope',
        'insights.review.col.reviewer': 'Reviewer',
        'insights.review.col.created_at': 'Created',
        'insights.review.dialog.new_title': 'New Review',
        'insights.review.dialog.detail_title': 'Review — {period}',
        'insights.review.detail.period': 'Period',
        'insights.review.detail.created_at': 'Created',
        'insights.review.detail.reviewed_by': 'Reviewer',
        'insights.review.error.only_reviewer_admin': 'Only Reviewers and Admins can record reviews.',
        'insights.review.field.period': 'Period',
        'insights.review.field.scope_covered': 'Scope Covered',
        'insights.review.field.top_kpi_results': 'Top Performance Indicator Results',
        'insights.review.field.issues_observed': 'Issues Observed',
        'insights.review.field.decisions_taken': 'Decisions Taken',
        'insights.review.field.risks_escalations': 'Risks / Escalations',
        'insights.review.field.assets_changes': 'Asset Changes',
        'insights.review.field.improvement_actions': 'Improvement Actions',
        'insights.review.validation.period_required': 'Period is required.',
        'insights.evp.title': 'Evidence Pack',
        'insights.evp.subtitle': 'Track supporting evidence for governance commitments.',
        'insights.evp.action.save': 'Save Evidence Pack',
        'insights.evp.col.check_item': 'Requirement',
        'insights.evp.col.evidence_reference': 'Evidence Reference',
        'insights.evp.col.notes': 'Notes',
        'insights.evp.dialog.title': 'Evidence Pack',
        'insights.evp.fraction': '{satisfied} / {total} satisfied',
        'insights.evp.message.saved': 'Evidence pack saved successfully.',
        # Insights — Reports tab
        'insights.reports.bottlenecks.title': 'Bottlenecks',
        'insights.reports.bottlenecks.tooltip': 'Meaning of In/Out and how bottlenecks are computed.',
        'insights.reports.help_button': 'What this means',
        'insights.reports.help_panel.title': 'What this means',
        'insights.reports.help_panel.body': (
            '• In = how many times other actors hand work to this actor (incoming handoffs).\n'
            '• Out = how many times this actor hands work to others (outgoing handoffs).\n'
            '• High In suggests a potential bottleneck: many steps depend on this actor.\n'
            '• High Out suggests a coordinator/dispatcher role.\n'
            '• Balance matters: In >> Out = likely queueing; Out >> In = likely routing.\n'
            '• Score = In - Out. Positive values imply more incoming load than outgoing handoffs.\n'
            '• Computed from task sequence handoffs (adjacent tasks in each process).'
        ),
        'insights.reports.card.top_in': 'Top Bottleneck (In)',
        'insights.reports.card.top_out': 'Top Coordinator (Out)',
        'insights.reports.card.top_central': 'Most Central (In+Out)',
        'insights.reports.recommendations.title': 'Recommendations',
        'insights.reports.recommendations.default': 'Recommendations will appear based on current bottleneck patterns.',
        'insights.reports.strategy.default': 'Strategy: no active KM strategy.',
        'insights.reports.strategy.link_fmt': 'Strategy link: {title} | Objectives {done}/{total} complete | Overdue {overdue} | Next review {next_review}',
        'insights.reports.strategy.no_active': 'Strategy link: no active KM strategy defined yet.',
        'insights.reports.filters.title': 'Filters',
        'insights.reports.filter.institution': 'Institution',
        'insights.reports.filter.department': 'Department',
        'insights.reports.filter.employee': 'Employee',
        'insights.reports.filter.apply': 'Apply',
        'insights.reports.filter.reset': 'Reset',
        'insights.reports.all_institutions': 'All Institutions',
        'insights.reports.all_departments': 'All Departments',
        'insights.reports.all_employees': 'All Employees',
        'insights.reports.col.actor': 'Actor',
        'insights.reports.col.in': 'In',
        'insights.reports.col.out': 'Out',
        'insights.reports.col.score': 'Score',
        'insights.reports.task_listing': 'Task listing',
        'insights.reports.col.pid': 'PID',
        'insights.reports.col.process': 'Process',
        'insights.reports.col.employee': 'Employee',
        'insights.reports.col.category': 'Category',
        'insights.reports.col.subtype': 'Subtype',
        'insights.reports.col.label': 'Label',
        'insights.reports.why_bottleneck': 'Why this actor is a bottleneck',
        'insights.reports.select_actor': 'Select an actor in the Bottlenecks table.',
        'insights.reports.col.handoff': 'Handoff',
        'insights.reports.col.count': 'Count',
        'insights.reports.btn.open_incoming': 'Open selected incoming process',
        'insights.reports.btn.open_outgoing': 'Open selected outgoing process',
        'insights.reports.summary.no_interactions_value': 'No interactions yet',
        'insights.reports.summary.no_interactions_hint': 'Add processes with multi-actor tasks.',
        'insights.reports.summary.no_interactions': 'No interactions yet. Add processes with multi-actor tasks.',
        'insights.reports.summary.top_in_fmt': '{actor} · In {count}',
        'insights.reports.summary.many_depend': 'Many steps depend on this actor.',
        'insights.reports.summary.top_out_fmt': '{actor} · Out {count}',
        'insights.reports.summary.hands_off': 'Hands off work frequently to others.',
        'insights.reports.summary.top_central_fmt': '{actor} · Total {count}',
        'insights.reports.summary.highly_connected': 'Highly connected in workflows.',
        'insights.reports.reco.delegate': '• Consider delegating tasks or adding a backup for {actor}.',
        'insights.reports.reco.standardize': '• {actor} appears across many processes. Standardize templates / Knowledge Articles for repeated work.',
        'insights.reports.reco.routing_load': '• {actor} has high routing load. Check if routing decisions can be automated or clarified.',
        'insights.reports.reco.balanced': '• Current handoff load looks balanced. Keep monitoring In and Score trends.',
        'insights.reports.why_actor_fmt': 'Why {actor}: top incoming and outgoing handoff contributors (Top 5).',
        'insights.reports.top_actors_title': 'Top Actors by Tasks',
        'insights.reports.col.actor': 'Actor',
        'insights.reports.col.task_count': 'Tasks',
        # Insights — Monthly Review tab
        'insights.monthly.title': 'Monthly Review Dashboard',
        'insights.monthly.subtitle': 'At-a-glance quality, freshness, and workflow health for the last 30/90 days.',
        'insights.monthly.generated.default': 'Generated: —',
        'insights.monthly.generated.fmt': 'Generated: {timestamp}',
        'insights.monthly.success.default': 'Search success (30d): N/A',
        'insights.monthly.success.fmt': 'Search success (30d): {pct} [{count} responses]',
        'insights.monthly.section.kpi_cards': 'Performance Indicators Summary Cards',
        'insights.monthly.kpi.success.title': 'Search success (30d)',
        'insights.monthly.kpi.retrieval.title': 'Median retrieval (30d)',
        'insights.monthly.kpi.freshness.title': 'Freshness rate (30d)',
        'insights.monthly.kpi.throughput.title': 'Validation throughput (90d)',
        'insights.monthly.kpi.retrieval_type.title': 'Median retrieval by type (P / A / K)',
        'insights.monthly.kpi.ka_helpful.title': 'Knowledge article helpfulness rate (30d)',
        'insights.monthly.kpi.default_value': 'N/A',
        'insights.monthly.kpi.default_sub': 'No data yet',
        'insights.monthly.kpi.throughput_sub': 'Average draft→publish in last 90 days',
        'insights.monthly.kpi.retrieval_type_sub': 'Process / Decision Record / Knowledge Article',
        'insights.monthly.kpi.responses_fmt': '{count} responses',
        'insights.monthly.kpi.retrieval_samples_fmt': '{count} retrieval samples',
        'insights.monthly.kpi.fresh_fmt': '{fresh}/{total} fresh',
        'insights.monthly.badge.info': 'Info',
        'insights.monthly.badge.good': 'Good',
        'insights.monthly.badge.warning': 'Warning',
        'insights.monthly.badge.bad': 'Bad',
        'insights.monthly.section.performance': 'Performance Signals',
        'insights.monthly.progress.success.title': 'Search success',
        'insights.monthly.progress.freshness.title': 'Freshness rate',
        'insights.monthly.progress.ka_helpful.title': 'Knowledge article helpfulness rate',
        'insights.monthly.progress.success.default': 'No data yet – run searches and collect feedback.',
        'insights.monthly.progress.freshness.default': 'No published process data yet.',
        'insights.monthly.progress.ka_helpful.default': 'No data yet – run searches and give feedback.',
        'insights.monthly.progress.success.no_data': 'Not enough search feedback yet. Run searches and collect feedback.',
        'insights.monthly.progress.freshness.no_data': 'No published process data is available yet.',
        'insights.monthly.progress.ka_helpful.no_data': 'Not enough Knowledge Article feedback yet. Open Knowledge Article results and capture feedback.',
        'insights.monthly.section.status': "This month's status distribution",
        'insights.monthly.col.status': 'Status',
        'insights.monthly.col.current': 'Current',
        'insights.monthly.col.delta': 'Delta',
        'insights.monthly.counts.default': 'Counts — Published: 0 | Draft: 0 | Under Review: 0 | Retired: 0',
        'insights.monthly.counts.fmt': 'Counts — Published: {published} | Draft: {draft} | Under Review: {under_review} | Retired: {retired}',
        'insights.monthly.section.recommendations': 'Action Recommendations',
        'insights.monthly.section.evidence': 'Evidence & Export',
        'insights.monthly.btn.refresh': 'Refresh Performance Indicators',
        'insights.monthly.btn.export_csv': 'Export Monthly Review (CSV)',
        'insights.monthly.btn.export_gov': 'Export Governance Compliance Snapshot',
        'insights.monthly.btn.export_unified': 'Export Unified Governance Snapshot (JSON)',
        'insights.monthly.btn.export_framework': 'Export Framework Implementation Summary (JSON)',
        'insights.monthly.data_coverage': 'Data coverage',
        'insights.monthly.tooltip.freshness': 'Freshness rule: an item is fresh when next_review_date is empty or today is before/on the review date.',
        'insights.monthly.coverage.default': 'Data coverage: Search responses (30d): 0 | Retrieval samples (30d): 0 | Knowledge Article feedback (30d): 0',
        'insights.monthly.coverage.fmt': 'Data coverage: Search responses (30d): {responses} | Retrieval samples (30d): {retrieval} | Knowledge Article feedback (30d): {ka}',
        'insights.monthly.info.not_enough': 'Not enough activity data yet. Run searches and capture feedback to populate this view.',
        'insights.monthly.reco.healthy': '✅ Metrics look healthy. Keep the current cadence and monitoring.',
        'insights.monthly.reco.findability.text': 'Improve findability: add tags/synonyms to top 5 assets with low search success.',
        'insights.monthly.reco.findability.btn': 'Open Search',
        'insights.monthly.reco.overdue.text': 'Review overdue assets: {count} items are past next_review_date.',
        'insights.monthly.reco.overdue.btn': 'Open Knowledge Assets',
        'insights.monthly.reco.retrieval.text': 'Optimize search ranking or add Knowledge Articles for repeated slow-to-open queries.',
        'insights.monthly.reco.retrieval.btn': 'Open Model → Process Form',
        'insights.monthly.reco.throughput.text': 'Reduce review bottleneck: assign additional reviewers and monitor approvals.',
        'insights.monthly.reco.throughput.btn': 'Open Admin → Audit Log',
        'insights.monthly.export.title': 'Export Monthly Review',
        # Insights — file dialogs and export titles
        'insights.export.queue.title': 'Export Queue Report',
        'insights.export.gov_snapshot.title': 'Export Governance Compliance Snapshot',
        'insights.export.unified.title': 'Export Unified Governance Snapshot',
        'insights.export.framework.title': 'Export Framework Implementation Summary',
        'insights.filetype.csv': 'CSV files',
        'insights.filetype.all': 'All files',
        'insights.filetype.markdown': 'Markdown',
        'insights.filetype.json': 'JSON',
        # Insights — Analysis tab
        'insights.analysis.legend.default': 'Heatmap shows handoffs from row actor → column actor.',
        'insights.analysis.filter.scope': 'Scope:',
        'insights.analysis.filter.institution': 'Institution:',
        'insights.analysis.filter.department': 'Department:',
        'insights.analysis.filter.process': 'Process:',
        'insights.analysis.filter.min_count': 'Min count:',
        'insights.analysis.btn.refresh': 'Refresh',
        'insights.analysis.scope.global': 'Global',
        'insights.analysis.scope.by_institution': 'By Institution',
        'insights.analysis.scope.by_department': 'By Department',
        'insights.analysis.scope.by_process': 'By Process',
        'insights.analysis.heatmap.title': 'Analysis Heatmap',
        'insights.analysis.legend.notes': 'Legend & Notes',
        'insights.analysis.top_pairs': 'Top Interaction Pairs',
        'insights.analysis.col.rank': 'Rank',
        'insights.analysis.col.from': 'From',
        'insights.analysis.col.to': 'To',
        'insights.analysis.col.count': 'Count',
        'insights.analysis.col.examples': 'Examples',
        'insights.analysis.complexity': 'Process Complexity',
        'insights.analysis.col.pid': 'PID',
        'insights.analysis.col.process_name': 'Process Name',
        'insights.analysis.col.status': 'Status',
        'insights.analysis.col.length': 'Length',
        'insights.analysis.col.distinct_actors': 'Distinct Actors',
        'insights.analysis.col.handoffs': 'Handoffs',
        'insights.analysis.col.classification': 'Classification',
        'insights.analysis.btn.open_selected': 'Open Selected Process',
        'insights.analysis.btn.fit': 'Fit',
        'insights.analysis.btn.reset': 'Reset',
        'insights.analysis.legend.darker': 'Darker = more frequent.',
        'insights.analysis.legend.diagonal': 'Diagonal = self (same actor consecutive steps).',
        'insights.analysis.legend.total_fmt': 'Total interactions counted in this scope: {total}',
        'insights.analysis.no_interactions': 'No interactions for this scope/threshold.',
        'insights.analysis.loading': 'Computing heatmap…',
        'insights.analysis.heatmap_error': 'Heatmap Error',
        # Insights — Evidence Pack checklist items (Annex F)
        'insights.evp.item.scope_objectives': 'Approved KM scope and objectives',
        'insights.evp.item.governance_raci': 'Governance roles/RACI Responsibility Matrix + meeting minutes',
        'insights.evp.item.strategy': 'KM strategy with measurable objectives and Performance Indicators (KPIs)',
        'insights.evp.item.inventory': 'Knowledge inventory / asset register (knowledge map)',
        'insights.evp.item.bpmn_sop': 'At least one documented process (Process Flow / Standard Procedure)',
        'insights.evp.item.capture': 'Knowledge capture in progress (templates, wizards used)',
        'insights.evp.item.published': 'At least one published knowledge asset (Knowledge Article / Decision Record / Standard Procedure / FAQ / Lessons Learned / Checklist)',
        'insights.evp.item.validation': 'Review and validation workflow evidence',
        'insights.evp.item.search': 'Search and retrieval evidence (query logs, feedback)',
        'insights.evp.item.kpi_actuals': 'Performance Indicator actuals recorded against targets',
        'insights.evp.item.monthly_review': 'Monthly review completed and on record',
        # Admin – Disposal Register, Security (Access Log, Legal Handling)
        'admin.disposal.title': 'Disposal Register',
        'admin.disposal.btn.refresh': 'Refresh',
        'admin.disposal.col.id': 'ID',
        'admin.disposal.col.asset_title': 'Asset Title',
        'admin.disposal.col.version': 'Version',
        'admin.disposal.col.reason': 'Reason',
        'admin.disposal.col.date': 'Date',
        'admin.disposal.col.approver': 'Approver',
        'admin.disposal.col.notes': 'Notes',
        'admin.security.access_log.title': 'Access Log',
        'admin.security.access_log.col.timestamp': 'Timestamp',
        'admin.security.access_log.col.actor': 'Actor',
        'admin.security.access_log.col.asset_type': 'Asset Type',
        'admin.security.access_log.col.asset_id': 'Asset ID',
        'admin.security.access_log.col.classification': 'Classification',
        'admin.security.access_log.col.action': 'Action',
        'admin.security.btn.refresh': 'Refresh',
        'admin.security.filter.actor': 'Actor:',
        'admin.security.filter.classification': 'Classification:',
        'admin.security.filter.apply': 'Apply',
        'admin.security.legal.title': 'Legal Handling Log',
        'admin.security.legal.col.id': 'ID',
        'admin.security.legal.col.asset': 'Asset',
        'admin.security.legal.col.version': 'Version',
        'admin.security.legal.col.decision': 'Decision',
        'admin.security.legal.col.legal_basis': 'Legal Basis',
        'admin.security.legal.col.redacted': 'Redacted',
        'admin.security.legal.col.decided_by': 'Decided By',
        'admin.security.legal.col.date': 'Date',
        'admin.security.legal.redacted.yes': 'Yes',
        'admin.security.legal.redacted.no': 'No',
        'admin.security.legal.btn.new': 'New Entry',
        'admin.security.legal.btn.refresh': 'Refresh',
        'admin.security.legal.btn.save': 'Save',
        'admin.security.legal.btn.cancel': 'Cancel',
        'admin.security.legal.dialog.title': 'New Legal Handling Entry',
        'admin.security.legal.dialog.access_denied_title': 'Access Denied',
        'admin.security.legal.dialog.access_denied_msg': 'Only Admins may add legal handling entries.',
        'admin.security.legal.field.asset_id': 'Asset ID',
        'admin.security.legal.field.asset_title': 'Asset Title',
        'admin.security.legal.field.version': 'Version',
        'admin.security.legal.field.legal_basis': 'Legal Basis',
        'admin.security.legal.field.notes': 'Notes',
        'admin.security.legal.field.decision': 'Decision',
        'admin.security.legal.field.redaction_applied': 'Redaction Applied',
        'admin.security.filter.all': 'All',
        'admin.security.classification.confidential': 'Confidential',
        'admin.security.classification.restricted': 'Restricted',
        'admin.security.legal.decision.full': 'Full Disclosure',
        'admin.security.legal.decision.partial': 'Partial Disclosure',
        'admin.security.legal.decision.refusal': 'Refusal',
        'admin.audit.filter.entity': 'Entity:',
        'admin.audit.filter.actor': 'Actor:',
        'admin.audit.filter.range': 'Range:',
        'admin.audit.filter.search': 'Search:',
        'admin.audit.filter.all': 'All',
        'admin.audit.btn.apply': 'Apply',
        'admin.audit.btn.view_details': 'View Details',
        'admin.audit.col.ts': 'Timestamp',
        'admin.audit.col.actor': 'Actor',
        'admin.audit.col.action': 'Action',
        'admin.audit.col.entity_type': 'Entity Type',
        'admin.audit.col.entity_id': 'Entity ID',
        'admin.audit.col.notes': 'Notes',
        'admin.audit.entity.task': 'Task',
        'admin.audit.entity.actor': 'Actor',
        'admin.audit.entity.access_group': 'Access Group',
        'admin.audit.entity.actor_access': 'Actor Access',
        'admin.audit.range.7': 'Last 7 days',
        'admin.audit.range.30': 'Last 30 days',
        'admin.audit.range.all': 'All',
        'admin.audit.details.title': 'Audit Details #{id}',
        'admin.audit.details.before': 'Before',
        'admin.audit.details.after': 'After',
        'admin.audit.details.null': 'null',
        'admin.settings.field.font_family': 'Font family',
        'admin.settings.field.base_font_size': 'Base font size',
        'admin.settings.field.heading_scale': 'Heading scale',
        'admin.settings.field.monospace_font': 'Monospace font',
        'admin.settings.field.table_font_size': 'Table font size',
        'admin.settings.field.header_font_size': 'Header font size',
        'admin.settings.field.row_height': 'Row height',
        'admin.settings.field.alternate_rows': 'Alternate row shading',
        'admin.settings.field.gridlines': 'Gridlines',
        'admin.settings.field.sidebar_width': 'Sidebar width',
        'admin.settings.field.compact_sidebar': 'Compact sidebar',
        'admin.settings.field.restore_last_page': 'Restore last page on startup',
        'admin.settings.field.restore_window': 'Restore last window size/position',
        'admin.settings.field.density': 'Density',
        'admin.settings.field.icon_scale': 'Icon scale',
        # Deployment – Checklist, Maturity
        'deployment.tab.checklist': 'Deployment Checklist',
        'deployment.tab.maturity': 'Maturity Assessment',
        'deployment.checklist.filter.phase': 'Filter by phase:',
        'deployment.checklist.overall': 'Overall:',
        'deployment.checklist.progress': 'Progress:',
        'deployment.checklist.btn.save': 'Save Changes',
        'deployment.checklist.item.evidence': 'Evidence:',
        'deployment.checklist.item.notes': 'Notes:',
        'deployment.checklist.dialog.access_denied_title': 'Access Denied',
        'deployment.checklist.dialog.access_denied_msg': 'Only Reviewers and Admins can save checklist changes.',
        'deployment.checklist.dialog.saved_title': 'Saved',
        'deployment.checklist.dialog.saved_msg': 'Deployment checklist saved successfully.',
        'deployment.maturity.current_level': 'Current Maturity Level:',
        'deployment.maturity.current_fmt': 'Level {level} — {label}',
        'deployment.maturity.no_assessments': 'No assessments yet',
        'deployment.maturity.btn.new': 'New Assessment',
        'deployment.maturity.btn.save': 'Save',
        'deployment.maturity.btn.cancel': 'Cancel',
        'deployment.maturity.col.date': 'Date',
        'deployment.maturity.col.level': 'Level',
        'deployment.maturity.col.label': 'Label',
        'deployment.maturity.col.assessed_by': 'Assessed By',
        'deployment.maturity.dialog.title': 'New Maturity Assessment',
        'deployment.maturity.dialog.access_denied_title': 'Access Denied',
        'deployment.maturity.dialog.access_denied_msg': 'Only Admins can record maturity assessments.',
        'deployment.maturity.field.assessment_date': 'Assessment Date:',
        'deployment.maturity.field.level': 'Maturity Level:',
        'deployment.maturity.field.evidence_summary': 'Evidence Summary:',
        'deployment.maturity.field.risks_identified': 'Risks Identified:',
        'deployment.maturity.field.next_focus': 'Next Focus:',
        'deployment.checklist.filter.all_phases': 'All phases',
        'deployment.phase.0': 'Phase 0 - Preparation',
        'deployment.phase.1': 'Phase 1 - Pilot',
        'deployment.phase.2': 'Phase 2 - Expansion',
        'deployment.phase.3': 'Phase 3 - Institutionalization',
        'deployment.maturity.level.0': 'Level 0 - Ad hoc',
        'deployment.maturity.level.1': 'Level 1 - Controlled basics',
        'deployment.maturity.level.2': 'Level 2 - Operational',
        'deployment.maturity.level.3': 'Level 3 - Managed and improving',
        'deployment.checklist.item.sponsor_km_lead_nominated': 'Sponsor and KM Lead formally nominated',
        'deployment.checklist.item.governance_committee': 'Governance committee established',
        'deployment.checklist.item.pilot_scope_defined': 'Pilot scope defined',
        'deployment.checklist.item.templates_approved': 'Templates approved',
        'deployment.checklist.item.metadata_dictionary': 'Metadata dictionary and naming rules approved',
        'deployment.checklist.item.classification_access': 'Classification scheme and access model approved',
        'deployment.checklist.item.repository_configured': 'Repository configured',
        'deployment.checklist.item.baseline_measurement': 'Baseline measurement method agreed',
        'deployment.checklist.item.knowledge_audit_pilot': 'Knowledge audit completed for pilot scope',
        'deployment.checklist.item.prioritized_backlog': 'Prioritized backlog created and owners assigned',
        'deployment.checklist.item.first_wave_assets': 'First wave of assets captured validated and published',
        'deployment.checklist.item.training_pilot_users': 'Training and onboarding delivered for pilot users',
        'deployment.checklist.item.feedback_loop_active': 'Feedback loop active',
        'deployment.checklist.item.monthly_kpi_dashboard': 'Monthly Performance Indicators dashboard produced and reviewed',
        'deployment.checklist.item.adjustments_applied': 'Adjustments applied to templates taxonomy access model',
        'deployment.checklist.item.scope_expanded': 'Scope expanded to new domains based on Performance Indicator evidence',
        'deployment.checklist.item.communities_practice': 'Communities of practice launched',
        'deployment.checklist.item.standard_review_cadence': 'Standard review cadence enforced for critical assets',
        'deployment.checklist.item.search_findability': 'Search and findability enhancements implemented',
        'deployment.checklist.item.quality_security_sampling': 'Quality and security sampling reviews executed quarterly',
        'deployment.checklist.item.institution_reporting': 'Institution-wide reporting initiated',
        'deployment.checklist.item.km_integrated_reviews': 'KM integrated into routine management reviews',
        'deployment.checklist.item.ownership_succession': 'Ownership succession plan defined for critical domains',
        'deployment.checklist.item.continuous_improvement': 'Continuous improvement backlog managed systematically',
        'deployment.checklist.item.audit_evidence_pack': 'Audit evidence pack maintained continuously',
        'deployment.checklist.item.maturity_assessments_done': 'Maturity assessments performed and roadmap updated',
        'deployment.checklist.item.scaling_tool_decisions': 'Scaling and tool integration decisions validated through governance',
        # Deployment v2 — page/tab help popups, unified maturity scale (0-4 CMM-aligned),
        # phase context banner, collapsible phase sections.
        'deployment.v2.help.close': 'Close',
        'deployment.v2.help.page.title': 'About Deployment',
        'deployment.v2.help.page.body': (
            'The Deployment page tracks how the KM framework is being rolled out across the '
            'organization, in two complementary views:\n\n'
            '- Deployment Checklist — A phased operational checklist (Phase 0 Preparation → '
            'Phase 1 Pilot → Phase 2 Expansion → Phase 3 Optimization) with specific items to '
            'complete in each phase. Each item carries Evidence (what proves it was done) and '
            'Notes (context). Track progress phase-by-phase or overall.\n\n'
            '- Maturity Assessment — Periodic snapshots of where the organization sits on the KM '
            'maturity ladder. Each assessment captures the Maturity Level reached, supporting '
            'Evidence, Risks identified, and Next Focus. Together, the assessment history shows '
            'maturity evolution over time.\n\n'
            'How they relate:\n'
            '- The Deployment Checklist is operational — concrete tasks to complete\n'
            '- The Maturity Assessment is strategic — what level of capability the organization '
            'has reached as a result of those tasks\n\n'
            'Maturity levels (CMM-aligned, Annex G):\n'
            '- 0 - Initial / Ad hoc — no consistent approach\n'
            '- 1 - Repeatable — basic patterns in some areas\n'
            '- 2 - Defined — documented and applied across most areas\n'
            '- 3 - Managed — measured with KPIs, systematically improved\n'
            '- 4 - Optimizing — embedded in culture, continuously refined\n\n'
            'Framework alignment: ISO 30401 §10 (Improvement); Annex G (Deployment & Maturity '
            'Assessment). The Maturity Assessment results feed the Reports & Evidence pack and '
            'inform the next Strategy revision.'
        ),
        'deployment.v2.help.checklist.title': 'About the Deployment Checklist',
        'deployment.v2.help.checklist.body': (
            'The Deployment Checklist breaks the KM framework rollout into four phases, each '
            'with concrete items to complete:\n\n'
            '- Phase 0 - Preparation — Foundation work before pilot. Sponsor and KM Lead '
            'nominated, governance committee established, pilot scope defined, templates and '
            'metadata standards approved, classification scheme set.\n\n'
            '- Phase 1 - Pilot — Roll out to a single department or process domain. Capture '
            'critical processes, populate the repository with the first 20+ assets, run the first '
            'review cycles, gather initial feedback.\n\n'
            '- Phase 2 - Expansion — Roll out to all priority domains. Onboard staff broadly, '
            'formalize routines (weekly Q&A, monthly capture, quarterly review), establish KPI '
            'dashboards.\n\n'
            '- Phase 3 - Optimization — Mature operation. Continuous improvement loops are '
            'working, KPIs hit targets, audit results are healthy, communities of practice are '
            'self-sustaining.\n\n'
            'For each item:\n'
            '- Check the box when completed. The system stamps your name and the date '
            'automatically.\n'
            "- Add Evidence — a reference to the artifact or pack proving completion (e.g., "
            "'2026-01 readiness pack').\n"
            "- Add Notes — additional context (e.g., 'Completed in Phase 0 readiness sprint').\n\n"
            'Filtering:\n'
            "Use the 'Filter by phase' dropdown to focus on one phase at a time, or select 'All "
            "phases' to see everything.\n\n"
            'Progress bars:\n'
            "The 'Overall' bar at the top shows the total count completed across all phases. "
            'Each phase has its own progress bar showing items completed within that phase.\n\n'
            'Save Changes:\n'
            "Click 'Save Changes' to persist all checkbox toggles, Evidence updates, and Notes "
            'updates. The button enables only when there are unsaved changes.'
        ),
        'deployment.v2.help.maturity.title': 'About the Maturity Assessment',
        'deployment.v2.help.maturity.body': (
            'The Maturity Assessment is the organization’s periodic self-evaluation of where '
            'it sits on the KM capability ladder. Run a new assessment quarterly or annually to '
            'track maturity over time.\n\n'
            'Maturity levels (Annex G, CMM-aligned):\n'
            '- 0 - Initial / Ad hoc — KM is done occasionally with no consistent approach\n'
            '- 1 - Repeatable — Basic patterns in place in some areas\n'
            '- 2 - Defined — Documented, communicated, applied across most areas\n'
            '- 3 - Managed — Measured with KPIs, systematically improved\n'
            '- 4 - Optimizing — Embedded in the culture, continuously refined\n\n'
            'Each assessment captures:\n'
            '- Date — When the assessment was conducted\n'
            '- Maturity Level — The level reached at this snapshot\n'
            '- Label — Auto-derived from the level\n'
            '- Assessed By — Who conducted the assessment\n'
            '- Evidence Summary — What evidence supports this level (audit results, KPI trends, '
            'completed milestones)\n'
            '- Risks Identified — What risks could regress maturity (key person dependencies, '
            'governance gaps)\n'
            '- Next Focus — What to work on to advance to the next level\n\n'
            'Why run periodic assessments:\n'
            'Maturity is not a destination — it can regress if attention drifts. Quarterly or '
            'annual assessments make maturity visible and accountable. Auditors look for evidence '
            'that the organization actively monitors its own KM maturity.\n\n'
            'How this relates to the Audit Questionnaire:\n'
            'The Audit Questionnaire (Knowledge Audit page) scores individual statements 0–5 '
            'across multiple dimensions. The Maturity Assessment is the rolled-up snapshot the '
            'leadership team commits to, drawing on the questionnaire results plus other evidence.'
        ),
        'deployment.v2.maturity.level0': 'Level 0 - Initial (Ad hoc)',
        'deployment.v2.maturity.level1': 'Level 1 - Repeatable (Controlled basics)',
        'deployment.v2.maturity.level2': 'Level 2 - Defined (Operational)',
        'deployment.v2.maturity.level3': 'Level 3 - Managed (Managed and improving)',
        'deployment.v2.maturity.level4': 'Level 4 - Optimizing',
        'deployment.v2.phase.0': 'Phase 0 - Preparation',
        'deployment.v2.phase.1': 'Phase 1 - Pilot',
        'deployment.v2.phase.2': 'Phase 2 - Expansion',
        'deployment.v2.phase.3': 'Phase 3 - Optimization',
        'deployment.v2.phase.all': 'All phases',
        'deployment.v2.phase_banner.format': 'Currently in: {phase} • {done} of {total} items completed across all phases',
        # Deployment v2 — chunk 2: dirty-state save feedback, maturity actions,
        # placeholder text, empty states, section headings, framework footers.
        'deployment.v2.checklist.heading': 'Phased Deployment Checklist',
        'deployment.v2.checklist.subtext': 'Track operational rollout phase by phase. Each item carries Evidence and Notes for audit traceability.',
        'deployment.v2.checklist.all_saved': 'All changes saved',
        'deployment.v2.checklist.unsaved_changes': 'Unsaved changes',
        'deployment.v2.checklist.saved_at': 'Saved at {time}',
        'deployment.v2.checklist.edit_details_title': 'Edit details',
        'deployment.v2.checklist.field.evidence': 'Evidence',
        'deployment.v2.checklist.field.notes': 'Notes',
        'deployment.v2.checklist.btn.ok': 'OK',
        'deployment.v2.checklist.btn.cancel': 'Cancel',
        'deployment.v2.maturity.heading': 'KM Maturity Assessment',
        'deployment.v2.maturity.subtext': 'Periodic snapshots of organizational maturity per Annex G. Quarterly or annual cadence recommended.',
        'deployment.v2.maturity.btn.open': 'Open Assessment',
        'deployment.v2.maturity.btn.edit': 'Edit Assessment',
        'deployment.v2.maturity.btn.delete': 'Delete Assessment',
        'deployment.v2.maturity.confirm.edit': 'Editing a past assessment changes the maturity history record. Continue?',
        'deployment.v2.maturity.confirm.delete': 'Delete this assessment record? This cannot be undone.',
        'deployment.v2.maturity.hint.select': 'Select an assessment to act.',
        'deployment.v2.maturity.dialog.open_title': 'Assessment Details',
        'deployment.v2.maturity.dialog.edit_title': 'Edit Maturity Assessment',
        'deployment.v2.dialog.placeholder.evidence': 'What evidence supports this maturity level? E.g., audit results, KPI trends, completed milestones...',
        'deployment.v2.dialog.placeholder.risks': 'What risks could regress maturity? E.g., key person dependencies, governance gaps, low engagement...',
        'deployment.v2.dialog.placeholder.next_focus': 'What is the next focus to advance maturity? E.g., expand to all departments, formalize KPIs, build community of practice...',
        'deployment.v2.empty.checklist.title': 'No deployment checklist items yet',
        'deployment.v2.empty.checklist.body': 'The deployment checklist guides phased rollout. Run scripts/seed_demo_data_full.py --reset to seed the standard 27-item checklist.',
        'deployment.v2.empty.maturity.title': 'No assessments yet',
        'deployment.v2.empty.maturity.body': "Run a maturity assessment quarterly or annually to track KM capability evolution. Click 'New Assessment' to record your first one.",
        'deployment.v2.framework_note.checklist': 'Framework alignment: Annex G §2 (Phased Deployment); ISO 30401 §10 (Improvement) — phased rollout with documented evidence is required for ISO conformance audits.',
        'deployment.v2.framework_note.maturity': 'Framework alignment: Annex G §3 (Maturity Assessment); CMM-aligned 5-level scale (0-4). Latest assessment feeds the Reports & Evidence pack and informs the next Strategy revision.',
        # Knowledge Assets – new asset types, retention, sensitive data check, disposal
        'model.ka.btn.sensitive_check': 'Sensitive Data Check',
        'model.ka.btn.record_disposal': 'Record Disposal',
        'model.ka.field.retention_category': 'Retention Category',
        'model.ka.field.retention_period': 'Retention Period (years)',
        'model.ka.field.references': 'References',
        'model.ka.content.default': 'Asset Content',
        'model.ka.content.sop': 'Standard Procedure Content',
        'model.ka.content.faq': 'FAQ Content',
        'model.ka.content.checklist': 'Checklist Content',
        'model.ka.content.aar': 'Lessons Learned Content',
        'model.ka.field.sop.purpose': 'Purpose',
        'model.ka.field.sop.scope': 'Scope',
        'model.ka.field.sop.responsibilities': 'Responsibilities',
        'model.ka.field.sop.procedure_steps': 'Procedure Steps',
        'model.ka.field.faq.question': 'Question',
        'model.ka.field.faq.answer': 'Answer',
        'model.ka.field.faq.category': 'Category',
        'model.ka.field.faq.related_assets': 'Related assets',
        'model.ka.field.checklist.title': 'Title',
        'model.ka.field.checklist.items': 'Checklist items (one per line or JSON array)',
        'model.ka.field.checklist.context': 'Context',
        'model.ka.field.aar.event_description': 'Event description',
        'model.ka.field.aar.what_was_planned': 'What was planned',
        'model.ka.field.aar.what_happened': 'What happened',
        'model.ka.field.aar.lessons_learned': 'Lessons learned',
        'model.ka.field.aar.recommendations': 'Recommendations',
        'model.ka.guidance.draft.ka': 'Next: write resolution steps, then Submit for Review.',
        'model.ka.guidance.draft.sop': 'Next: fill in procedure steps, then Submit for Review.',
        'model.ka.guidance.draft.faq': 'Next: fill in question and answer, then Submit for Review.',
        'model.ka.guidance.draft.checklist': 'Next: fill in checklist items, then Submit for Review.',
        'model.ka.guidance.draft.aar': 'Next: fill in what happened and lessons learned, then Submit for Review.',
        'model.ka.sensitive.dialog.title': 'Sensitive Data Check',
        'model.ka.sensitive.dialog.access_denied_title': 'Access Denied',
        'model.ka.sensitive.dialog.access_denied_msg': 'Reviewer or Admin role required.',
        'model.ka.sensitive.field.contains_personal_data': 'Contains Personal Data',
        'model.ka.sensitive.field.contains_security_details': 'Contains Security Details',
        'model.ka.sensitive.field.contains_procurement_sensitive': 'Contains Procurement-Sensitive Information',
        'model.ka.sensitive.field.classification_correct': 'Classification is Correct',
        'model.ka.sensitive.field.access_group_correct': 'Access Group is Correct',
        'model.ka.sensitive.field.audit_trail_enabled': 'Audit Trail Enabled',
        'model.ka.sensitive.field.notes': 'Notes',
        'model.ka.sensitive.btn.save': 'Save',
        'model.ka.sensitive.btn.cancel': 'Cancel',
        'model.ka.disposal.admin_only': 'Record Disposal is restricted to Admin role.',
        'model.ka.disposal.retired_only': 'Disposal can only be recorded for Retired assets.',
        'model.ka.disposal.dialog.title': 'Record Disposal',
        'model.ka.disposal.prompt.reason': 'Enter disposal reason:',
        'model.ka.disposal.prompt.evidence': 'Evidence notes (optional):',
        'model.ka.disposal.recorded_title': 'Disposal Recorded',
        'model.ka.disposal.recorded_msg': "Disposal recorded for '{title}' on {date}.",
        # Knowledge Assets – filters, labels, buttons, tooltips, badges, guidance
        'model.ka.filter.search': 'Search:',
        'model.ka.filter.type': 'Type',
        'model.ka.filter.status': 'Status',
        'model.ka.filter.class': 'Class',
        'model.ka.filter.linked_process': 'Linked Process',
        'model.ka.filter.all': 'All',
        'model.ka.col.type': 'Type',
        'model.ka.col.id': 'ID',
        'model.ka.col.title': 'Title',
        'model.ka.section.asset_details': 'Asset Details',
        'model.ka.section.governance': 'Governance',
        'model.ka.field.asset_type': 'Asset Type',
        'model.ka.field.title': 'Title',
        'model.ka.field.linked_process': 'Linked Process',
        'model.ka.field.tags': 'Tags',
        'model.ka.field.acronyms': 'Acronyms',
        'model.ka.field.synonyms': 'Synonyms',
        'model.ka.field.owner': 'Owner',
        'model.ka.field.validator': 'Validator',
        'model.ka.field.effective_date': 'Effective Date',
        'model.ka.field.review_frequency': 'Review Frequency (months)',
        'model.ka.field.next_review_date': 'Next Review Date',
        'model.ka.field.classification': 'Classification',
        'model.ka.field.access_group': 'Access Group',
        'model.ka.btn.bookmark': '☆ Bookmark',
        'model.ka.btn.view_feedback': 'View feedback',
        'model.ka.btn.helpful': 'Helpful ✅',
        'model.ka.btn.not_helpful': 'Not helpful ❌',
        'model.ka.btn.new_asset': 'New Asset',
        'model.ka.btn.new_wizard': 'New (Wizard)',
        'model.ka.btn.save': 'Save',
        'model.ka.btn.submit_review': 'Submit for Review',
        'model.ka.btn.approve_publish': 'Approve Publish',
        'model.ka.btn.new_version': 'Create New Version',
        'model.ka.btn.retire': 'Retire',
        'model.ka.btn.mark_reviewed': 'Mark Reviewed',
        'model.ka.btn.delete': '🗑️ Delete',
        'model.ka.btn.discard_draft': 'Discard Draft',
        'model.ka.btn.request_access': 'Request Access',
        'model.ka.indicator.missing': 'missing',
        'model.ka.content.ka': 'Knowledge Article Content',
        'model.ka.content.adr': 'Decision Record Content',
        'model.ka.field.ka.problem': 'Problem',
        'model.ka.field.ka.symptoms': 'Symptoms',
        'model.ka.field.ka.environment': 'Environment',
        'model.ka.field.ka.root_cause': 'Root Cause',
        'model.ka.field.ka.resolution_steps': 'Resolution Steps',
        'model.ka.field.ka.workarounds': 'Workarounds',
        'model.ka.field.ka.verification': 'Verification',
        'model.ka.field.adr.context': 'Context',
        'model.ka.field.adr.decision': 'Decision',
        'model.ka.field.adr.rationale': 'Rationale',
        'model.ka.field.adr.options_considered': 'Options considered',
        'model.ka.field.adr.consequences': 'Consequences',
        'model.ka.tooltip.new': 'Start unsaved Decision Record draft',
        'model.ka.tooltip.new_wizard': 'Open guided capture wizard',
        'model.ka.tooltip.save': 'Save Decision Record draft',
        'model.ka.tooltip.submit': 'Submit Decision Record for review',
        'model.ka.tooltip.publish': 'Approve and publish Decision Record',
        'model.ka.tooltip.version': 'Create Decision Record new version',
        'model.ka.tooltip.retire': 'Retire Decision Record',
        'model.ka.tooltip.dispose': 'Record disposal (Admin, Retired assets only)',
        'model.ka.tooltip.reviewed': 'Mark Decision Record reviewed',
        'model.ka.tooltip.delete': 'Delete Decision Record draft (Admin only)',
        'model.ka.tooltip.discard': 'Discard unsaved Decision Record draft',
        'model.ka.tooltip.date_picker': 'Pick Decision Record effective date',
        'model.ka.tooltip.request_access': 'Request access for restricted Decision Record',
        'model.ka.tooltip.bookmark': 'Save this item to My Work.',
        'model.ka.badge.initial': 'DRAFT — editable',
        'model.ka.badge.format': '{status} — {mode}',
        'model.ka.badge.editable': 'editable',
        'model.ka.badge.readonly': 'read-only',
        'model.ka.badge.no_assets': 'No assets. Click New Decision Record',
        'model.ka.guidance.initial': 'Click New Decision Record to start a draft session.',
        'model.ka.guidance.under_review': 'Next: Approve Publish (Owner/Validator/Effective Date required).',
        'model.ka.guidance.published': 'Read-only. Create New Version to propose changes.',
        'model.ka.publish.missing': 'Missing for publish: {list}',
        'model.ka.publish.ready': 'Publish prerequisites met.',
        'model.ka.publish.prereqs_ready': 'Publish prerequisites: ready',
        'model.ka.publish.prereqs_missing': 'Publish prerequisites: missing {list}',
        'model.ka.feedback.initial': 'Knowledge Article feedback: —',
        'model.ka.feedback.na': 'Knowledge Article feedback: N/A for this asset type',
        'model.ka.feedback.summary': 'Knowledge Article feedback: Helpful {helpful} | Not helpful {not_helpful}',
        'model.ka.untitled': 'Untitled {type}',
        'model.ka.reason.draft_enabled': 'Enabled in unsaved Decision Record draft session.',
        'model.ka.reason.draft_disabled': 'Disabled: Admin/Editor required.',
        'model.ka.reason.retire_enabled': 'An administrator can retire this asset.',
        'model.ka.reason.retire_disabled': 'Only an administrator can retire a published or superseded asset.',
        'model.ka.reason.dispose_enabled': 'Record disposal (Admin + Retired required).',
        'model.ka.reason.dispose_disabled': 'Disabled: Admin + Retired asset required.',
        'model.ka.reason.delete_enabled': 'Enabled: delete draft asset.',
        'model.ka.reason.delete_disabled': 'Disabled: Admin + Draft required.',
        'model.ka.reason.discard_enabled': 'Enabled for unsaved draft.',
        'model.ka.reason.discard_disabled': 'Disabled: only unsaved draft.',
        'model.ka.type.ADR': 'Decision Record',
        'model.ka.type.KA': 'Knowledge Article',
        'model.ka.type.SOP': 'Standard Procedure',
        'model.ka.type.FAQ': 'FAQ',
        'model.ka.type.CHECKLIST': 'Checklist',
        'model.ka.type.AAR': 'Lessons Learned',
        'model.ka.retention.empty': '',
        'model.ka.retention.operational': 'Operational',
        'model.ka.retention.decision_record': 'Decision Record',
        'model.ka.retention.audit_evidence': 'Audit Evidence',
        'model.ka.retention.access_log': 'Access Log',
        'model.ka.retention.personal_data': 'Personal Data',
        'model.ka.retention.superseded_version': 'Superseded Version',
        # Capture Wizard
        'model.capture_wizard.title': 'Capture Wizard',
        'model.capture_wizard.step.1': '1) Choose type',
        'model.capture_wizard.step.2': '2) Title + classification',
        'model.capture_wizard.step.3': '3) Link context',
        'model.capture_wizard.step.4': '4) Content template',
        'model.capture_wizard.step.5': '5) Governance assignment',
        'model.capture_wizard.step.6': '6) Review & confirm',
        'model.capture_wizard.heading.1': 'Select asset type',
        'model.capture_wizard.heading.2': 'Title + classification',
        'model.capture_wizard.heading.3': 'Link context',
        'model.capture_wizard.heading.4': 'Content template',
        'model.capture_wizard.heading.5': 'Governance assignment',
        'model.capture_wizard.heading.6': 'Review & confirm',
        'model.process_wizard.heading.1': 'Basics',
        'model.process_wizard.heading.2': 'Governance',
        'model.process_wizard.heading.3': 'Tasks',
        'model.process_wizard.heading.4': 'Quality checks',
        'model.process_wizard.heading.5': 'Review & confirm',
        'model.capture_wizard.btn.back': 'Back',
        'model.capture_wizard.btn.next': 'Next',
        'model.capture_wizard.btn.save_draft': 'Save Draft',
        'model.capture_wizard.btn.save_submit': 'Save & Submit',
        'model.capture_wizard.btn.cancel': 'Cancel',
        'model.capture_wizard.type.KA': 'Knowledge Article',
        'model.capture_wizard.type.ADR': 'Decision Record',
        'model.capture_wizard.type.SOP': 'Standard Procedure',
        'model.capture_wizard.type.FAQ': 'FAQ — Frequently Asked Question',
        'model.capture_wizard.type.CHECKLIST': 'Checklist / Procedure List',
        'model.capture_wizard.type.AAR': 'Lessons Learned',
        'model.capture_wizard.field.title_required': 'Title *',
        'model.capture_wizard.field.classification': 'Classification',
        'model.capture_wizard.field.access_group': 'Access Group',
        'model.capture_wizard.field.tags': 'Tags',
        'model.capture_wizard.field.acronyms': 'Acronyms',
        'model.capture_wizard.field.synonyms': 'Synonyms',
        'model.capture_wizard.btn.suggest_tags': 'Suggest tags',
        'model.capture_wizard.field.link_process': 'Link to Process (optional)',
        'model.capture_wizard.field.owner': 'Owner',
        'model.capture_wizard.field.validator': 'Validator',
        'model.capture_wizard.field.effective_date': 'Effective Date',
        'model.capture_wizard.field.review_frequency': 'Review Frequency (months)',
        'model.capture_wizard.field.next_review_date': 'Next Review Date',
        'model.capture_wizard.btn.autonumber': 'Auto-number steps',
        'model.capture_wizard.field.ka.problem': 'Problem',
        'model.capture_wizard.field.ka.symptoms': 'Symptoms',
        'model.capture_wizard.field.ka.environment': 'Environment',
        'model.capture_wizard.field.ka.root_cause': 'Root cause',
        'model.capture_wizard.field.ka.resolution_steps': 'Resolution',
        'model.capture_wizard.field.ka.workarounds': 'Workaround',
        'model.capture_wizard.field.ka.verification': 'Verification',
        'model.capture_wizard.field.references': 'References',
        'model.capture_wizard.field.sop.purpose': 'Purpose',
        'model.capture_wizard.field.sop.scope': 'Scope',
        'model.capture_wizard.field.sop.responsibilities': 'Responsibilities',
        'model.capture_wizard.field.sop.procedure_steps': 'Procedure steps',
        'model.capture_wizard.field.faq.question': 'Question',
        'model.capture_wizard.field.faq.answer': 'Answer',
        'model.capture_wizard.field.faq.category': 'Category',
        'model.capture_wizard.field.faq.related_assets': 'Related assets',
        'model.capture_wizard.field.checklist.title': 'Title',
        'model.capture_wizard.field.checklist.items': 'Checklist items (one per line or JSON array)',
        'model.capture_wizard.field.checklist.context': 'Context',
        'model.capture_wizard.field.aar.event_description': 'Event description',
        'model.capture_wizard.field.aar.what_was_planned': 'What was planned',
        'model.capture_wizard.field.aar.what_happened': 'What happened',
        'model.capture_wizard.field.aar.lessons_learned': 'Lessons learned',
        'model.capture_wizard.field.aar.recommendations': 'Recommendations',
        'model.capture_wizard.field.adr.context': 'Context',
        'model.capture_wizard.field.adr.decision': 'Decision',
        'model.capture_wizard.field.adr.rationale': 'Rationale',
        'model.capture_wizard.field.adr.options': 'Options',
        'model.capture_wizard.field.adr.consequences': 'Consequences',
        'model.capture_wizard.review.type': 'Type: {value}',
        'model.capture_wizard.review.title': 'Title: {value}',
        'model.capture_wizard.review.classification': 'Classification: {value}',
        'model.capture_wizard.review.access_group': 'Access group: {value}',
        'model.capture_wizard.review.linked_process': 'Linked process: {value}',
        'model.capture_wizard.review.missing': 'Missing prerequisites: {value}',
        'model.capture_wizard.review.submit_eligibility': 'You can submit for review: {eligible} ({reason})',
        'model.capture_wizard.review.none': 'None',
        'model.capture_wizard.review.em_dash': '—',
        'model.capture_wizard.review.yes': 'Yes',
        'model.capture_wizard.review.no': 'No',
        'model.capture_wizard.error.view_only': 'View-only. Ask Admin for edit.',
        'model.capture_wizard.error.title_required': 'Title is required.',
        'model.capture_wizard.error.access_group_required': 'Access group is required for Confidential/Restricted.',
        'model.capture_wizard.error.ka_resolution': 'Knowledge Article requires Resolution content.',
        'model.capture_wizard.error.adr_decision_rationale': 'Decision Record requires Decision and Rationale.',
        'model.capture_wizard.error.sop_procedure': 'Standard Procedure requires Procedure steps.',
        'model.capture_wizard.error.faq_question_answer': 'FAQ requires Question and Answer.',
        'model.capture_wizard.error.checklist_items': 'Checklist requires items.',
        'model.capture_wizard.error.aar_content': 'Lessons Learned requires What happened and Lessons learned.',
        'model.capture_wizard.canceled': 'Wizard canceled. No data saved.',
        'knowledge_audit.tab.audit_inputs': 'Audit Inputs',
        'knowledge_audit.tab.knowledge_map': 'Knowledge Map',
        'knowledge_audit.tab.risk_register': 'Risk Register',
        'knowledge_audit.tab.audit_questionnaire': 'Audit Questionnaire',
        'knowledge_audit.common.filter.all': 'All',
        'knowledge_audit.common.scope.global': 'Global',
        'knowledge_audit.common.scope.institution': 'Institution',
        'knowledge_audit.common.scope.department': 'Department',
        'knowledge_audit.audit.viewer.read_only': 'Read-only',
        'knowledge_audit.audit.viewer.message': 'Knowledge Audit is restricted for Viewer role',
        'knowledge_audit.audit.coverage_status.good': 'Good',
        'knowledge_audit.audit.coverage_status.partial': 'Partial',
        'knowledge_audit.audit.coverage_status.missing': 'Missing',
        'knowledge_audit.audit.yes': 'Yes',
        'knowledge_audit.audit.no': 'No',
        'knowledge_audit.audit.review_gap.overdue_review': 'Overdue review',
        'knowledge_audit.audit.review_gap.missing_schedule': 'Missing review schedule',
        'knowledge_audit.audit.review_gap.due_soon': 'Due in next 30 days',
        'knowledge_audit.audit.review_gap.missing_validator': 'Missing validator',
        'knowledge_audit.audit.dependency.single_point': 'Single-point candidate',
        'knowledge_audit.audit.dependency.monitor_load': 'Monitor load',
        'knowledge_audit.audit.search_signal.unserved': 'Unserved topic',
        'knowledge_audit.audit.search_signal.repeated_unsolved': 'Repeated unsolved',
        'knowledge_audit.audit.search_signal.low_helpfulness_risk': 'Low helpfulness risk',
        'knowledge_audit.audit.search_signal.monitor': 'Monitor',
        'knowledge_audit.audit.search_signal.low_helpfulness_asset': 'Low helpfulness asset',
        'knowledge_audit.audit.search_signal.slow_retrieval': 'Slow retrieval ({avg_sec} avg)',
        'knowledge_audit.audit.governance_gap.stale_draft': 'Stale draft (>30d)',
        'knowledge_audit.audit.governance_gap.stuck_review': 'Stuck under review (>14d)',
        'knowledge_audit.audit.governance_gap.missing_effective_date': 'Published missing effective date',
        'knowledge_audit.audit.governance_gap.orphan_metadata': 'Owner or validator missing or unknown',
        'knowledge_audit.audit.governance_gap.invalid_link': 'Invalid linked process reference',
        'knowledge_audit.audit.governance_gap.repeat_changes': 'Repeated request-changes cycle ({cnt}x)',
        'knowledge_audit.audit.item_type.process': 'Process',
        'knowledge_audit.audit.item_type.ka_adr': 'Knowledge Article/Decision Record',
        'knowledge_audit.audit.item_type.asset': 'Asset',
        'knowledge_audit.audit.item_label': 'Item #{item_id}',
        'knowledge_audit.audit.age_days': '{days}d',
        'knowledge_audit.audit.unknown_topic': '(unknown topic)',
        'knowledge_audit.audit.actor_fallback': 'Actor #{id}',
        'knowledge_audit.audit.feedback_fallback': 'Feedback #{id}',
        'knowledge_audit.audit.ka_from_search': 'Knowledge Article from search: {query}',
        'knowledge_audit.audit.ka_with_title': 'Knowledge Article #{aid}: {title}',
        'knowledge_audit.audit.untitled_ka': 'Untitled Knowledge Article',
        'knowledge_audit.audit.disposition.pending_review': 'Pending Review',
        'knowledge_audit.audit.priority.high': 'High',
        'knowledge_audit.audit.priority.medium': 'Medium',
        'knowledge_audit.audit.priority.low': 'Low',
        'knowledge_audit.audit.reco.coverage': 'Create Knowledge Article/Decision Record links for {count} published processes with partial/missing coverage.',
        'knowledge_audit.audit.reco.overdue': 'Review {count} overdue published items and update their next review dates.',
        'knowledge_audit.audit.reco.missing_validator': 'Assign validators to {count} items missing review ownership.',
        'knowledge_audit.audit.reco.dependency': 'Review the workload of {count} actors with concentrated responsibilities.',
        'knowledge_audit.audit.reco.unsolved': 'Create Knowledge Article for {count} repeated unsolved/unserved search topics.',
        'knowledge_audit.audit.reco.low_help': 'Improve or refactor {count} low-helpfulness Knowledge Articles based on feedback.',
        'knowledge_audit.audit.reco.slow_topics': 'Investigate slow retrieval for {count} frequent queries.',
        'knowledge_audit.audit.reco.governance': 'Check governance. Stale drafts ({stale}), stalled reviews ({stuck}), other gaps ({meta}).',
        'knowledge_audit.audit.reco_action.process_form': 'Open Model → Process Form',
        'knowledge_audit.audit.reco_action.review_calendar': 'Open Governance → Review Calendar',
        'knowledge_audit.audit.reco_action.validation_queue': 'Open Governance → Validation Queue',
        'knowledge_audit.audit.reco_action.insights': 'Open Insights → Analysis',
        'knowledge_audit.audit.reco_action.search': 'Open Search',
        'knowledge_audit.audit.reco_action.knowledge_assets': 'Open Model → Knowledge Assets',
        'knowledge_audit.audit.reco_action.admin_governance': 'Open Admin / Governance',
        'knowledge_audit.km_map.criticality.critical': 'Critical',
        'knowledge_audit.km_map.criticality.important': 'Important',
        'knowledge_audit.km_map.criticality.low': 'Low',
        'knowledge_audit.km_map.state.documented': 'Documented',
        'knowledge_audit.km_map.state.partially_documented': 'Partially Documented',
        'knowledge_audit.km_map.state.tacit_only': 'Tacit Only',
        'knowledge_audit.km_map.priority.high': 'High',
        'knowledge_audit.km_map.priority.medium': 'Medium',
        'knowledge_audit.km_map.priority.low': 'Low',
        'knowledge_audit.risk.type.knowledge_loss': 'Knowledge Loss',
        'knowledge_audit.risk.type.duplication': 'Duplication',
        'knowledge_audit.risk.type.inconsistency': 'Inconsistency',
        'knowledge_audit.risk.type.compliance_gap': 'Compliance Gap',
        'knowledge_audit.risk.type.access_failure': 'Access Failure',
        'knowledge_audit.risk.level.high': 'High',
        'knowledge_audit.risk.level.medium': 'Medium',
        'knowledge_audit.risk.level.low': 'Low',
        'knowledge_audit.risk.status.open': 'Open',
        'knowledge_audit.risk.status.mitigated': 'Mitigated',
        'knowledge_audit.risk.status.accepted': 'Accepted',
        'knowledge_audit.risk.status.closed': 'Closed',
        # Knowledge Audit v2 — page-level help, per-tab help, per-section help.
        'knowledge_audit.v2.help.close': 'Close',
        'knowledge_audit.v2.help.page.title': 'About Knowledge Audit',
        'knowledge_audit.v2.help.page.body': (
            'The Knowledge Audit page is the diagnostic engine of the KM framework. '
            "It assesses the health of your organization's knowledge system across multiple dimensions "
            'and produces actionable recommendations.\n\n'
            'Four tabs work together:\n\n'
            '- Audit Inputs — The main analytical view. Computes the Knowledge Health Score, surfaces gaps and risks across '
            'Coverage / Reviews / Dependencies / Search / Governance, and recommends concrete next actions.\n\n'
            '- Knowledge Map — A process-by-process inventory of who holds what knowledge, how critical it is, and how well-documented it currently is. '
            'This is the canonical knowledge mapping artifact required by Annex B.\n\n'
            '- Risk Register — Identified knowledge risks (knowledge loss, compliance gaps, inconsistency, duplication, access failure) with likelihood, impact, '
            'and status tracking. Required for ISO 30401 risk-based thinking.\n\n'
            '- Audit Questionnaire — A self-assessment instrument scoring KM maturity dimensions on a 0–5 scale. '
            'Used as input to the Maturity Assessment in the Deployment page.\n\n'
            'How to use this page:\n'
            'Run an audit periodically (typically quarterly or annually). Apply the Audit Filters to scope the assessment '
            '(Global / Institution / Department / Type). Review each section\'s findings, drill into the gaps, take the recommended actions, '
            'and re-run the audit at the next cadence to measure improvement. Audit results feed the Reports & Evidence pack and inform Strategy revisions.\n\n'
            'Framework alignment: ISO 30401 §6.1.2 (knowledge needs), §9.1 (monitoring, measurement, analysis, evaluation); '
            'EFQM Results criterion; Annex B (Knowledge Audit Toolkit) of the framework.'
        ),
        'knowledge_audit.v2.help.audit_inputs.title': 'About Audit Inputs',
        'knowledge_audit.v2.help.audit_inputs.body': (
            'The Audit Inputs tab is the main analytical workspace of the Knowledge Audit. '
            "Everything below is computed from the data already in the system; you don't enter audit data directly here — you analyze it.\n\n"
            'What the tab contains:\n'
            '- Knowledge Health Score — A heuristic score using coverage gaps, overdue items and governance findings.\n'
            '- Audit Filters — Scope the analysis to Global / a specific Institution / Department / Type / Status.\n'
            '- Knowledge Audit Summary — Five metric cards, one per audit dimension, showing the count of issues found.\n'
            '- Coverage & Gaps — Lists processes that lack a Knowledge Article or Decision Record.\n'
            '- Dependency Risk — Identifies actors who concentrate too many process roles or handoffs (single-point-of-failure candidates).\n'
            '- Search & Retrieval — Pairs user queries with their success rate and the number of matching assets, surfacing gap signals.\n'
            '- Governance & Quality — Lists Review Gaps (overdue items, missing dates or validators) and Governance Gaps (items with metadata or workflow issues).\n'
            '- Promoted Feedback Inputs — Feedback items that have been promoted to audit-level disposition, with rationale.\n'
            '- Recommendations — Algorithmically-generated next-action banners with severity tags and direct navigation links.\n\n'
            'How to read this tab:\n'
            'Top-down. Start with the Health Score, drill into the worst-performing summary card, take the recommended actions, and re-run.'
        ),
        'knowledge_audit.v2.help.knowledge_map.title': 'About the Knowledge Map',
        'knowledge_audit.v2.help.knowledge_map.body': (
            'The Knowledge Map is the canonical inventory of who holds what knowledge in the organization, mapped to processes.\n\n'
            'Each entry has:\n'
            '- Process — The business process the knowledge supports\n'
            '- Domain — The knowledge domain (e.g., Tax law, HR policies, IT architecture)\n'
            '- Holder — The actor who currently holds this knowledge\n'
            '- Criticality — How important the knowledge is (Critical / Important / Low)\n'
            '- Current State — How well-documented it is (Tacit Only / Partially Documented / Documented)\n'
            '- Capture Priority — How urgently capture work is needed (High / Medium / Low)\n\n'
            'Use this tab to:\n'
            '- Identify Tacit Only + Critical entries — these are the highest-priority capture targets\n'
            '- Identify single-holder entries on Critical processes — these are dependency risks\n'
            '- Track progress over time as items move from Tacit Only to Partially Documented to Documented\n\n'
            "Framework alignment: Annex B §3 (Process-Knowledge Mapping). The Knowledge Map is the input to the Capture Wizard backlog and the Strategy's Priority Domains."
        ),
        'knowledge_audit.v2.help.risk_register.title': 'About the Risk Register',
        'knowledge_audit.v2.help.risk_register.body': (
            'The Risk Register tracks identified knowledge-related risks with their likelihood, impact, and current status.\n\n'
            'Each risk has:\n'
            '- Domain — The area of risk (Tax Expertise, SOPs, Templates, Search, Access, etc.)\n'
            '- Description — The specific risk statement\n'
            '- Type — Knowledge Loss / Compliance Gap / Inconsistency / Duplication / Access Failure\n'
            '- Likelihood — Low / Medium / High\n'
            '- Impact — Low / Medium / High\n'
            '- Status — Open / Accepted / Mitigated / Closed\n\n'
            'Risk types explained:\n'
            '- Knowledge Loss — A holder may leave or become unavailable, taking critical tacit knowledge with them\n'
            '- Compliance Gap — Outdated or missing knowledge causes regulatory non-conformance\n'
            '- Inconsistency — Naming, structure, or content varies across the repository, hurting findability\n'
            '- Duplication — Multiple sources of truth for the same knowledge create maintenance burden and confusion\n'
            '- Access Failure — Restricted access blocks legitimate users from getting work done\n\n'
            'Risk lifecycle:\n'
            'Open → Accepted (consciously tolerated, with rationale) OR Mitigated (action taken to reduce) OR Closed (no longer applicable).\n\n'
            'Framework alignment: ISO 30401 §6.1.1 (risks and opportunities), ISO 9001 §6.1 (risk-based thinking), Annex B §4 (Risk Register).'
        ),
        'knowledge_audit.v2.help.questionnaire.title': 'About the Audit Questionnaire',
        'knowledge_audit.v2.help.questionnaire.body': (
            "The Audit Questionnaire is a self-assessment instrument that scores your organization's KM maturity across multiple dimensions.\n\n"
            'Scale:\n'
            '- 0 — Not applicable / not yet considered\n'
            '- 1 — Initial / ad hoc — done occasionally, no consistent approach\n'
            '- 2 — Repeatable — done in some areas, basic patterns in place\n'
            '- 3 — Defined — documented, communicated, applied across most areas\n'
            '- 4 — Managed — measured with KPIs, systematically improved\n'
            '- 5 — Optimizing — embedded in culture, continuously refined\n\n'
            'How to use:\n'
            '1. Score each statement honestly — over-scoring defeats the purpose\n'
            '2. Add Notes for context (especially when scoring 0 or 5)\n'
            '3. Save the assessment to capture a maturity snapshot\n'
            '4. Compare to past assessments to track maturity evolution\n'
            "5. Feed the highest-impact low scores into the Strategy's improvement priorities\n\n"
            'Cadence:\n'
            'Run a full questionnaire annually. Run targeted dimension reassessments quarterly when an improvement initiative is underway.\n\n'
            'Framework alignment: Annex B §5 (Audit Questionnaire), Annex G (Maturity Assessment) — questionnaire results feed the Maturity Level computed on the Deployment page.'
        ),
        'knowledge_audit.v2.help.health_score.title': 'About the Knowledge Health Score',
        'knowledge_audit.v2.help.health_score.body': (
            'H = max(0, 100 − 5C − 5O − 5S − 3G) points.\n'
            'C counts published processes missing a published article or decision record. Each process counts once.\n'
            'O counts published items whose next review date is before the reference day.\n'
            'S counts published items without a valid review date. G counts each record with governance findings once. All findings remain listed. Drafts use the last update (over 30 days). Reviews use the last submission (over 14 days). Unknown dates are never guessed.\n'
            '\n'
            'Five points give immediate coverage and overdue issues greater priority than other governance findings (three points). These fixed weights are uncalibrated. Counts depend on the number of records and the filters. Avoid comparisons across organisations or claims of maturity.\n'
            '\n'
            'A missing validator contributes to G. Upcoming reviews are advisory. Overdue and unscheduled items carry the same penalty so that deleting a date cannot improve the score.\n'
            '\n'
            'Green starts at 80 points and amber at 60. Below 60 is red. Without a published process the score is unavailable.'
        ),
        'knowledge_audit.v2.help.filters.title': 'About Audit Filters',
        'knowledge_audit.v2.help.filters.body': (
            'Choose Global, Institution or Department and then narrow the selection by type or status.\n'
            '\n'
            'An asset belongs to a department or institution through its linked process. Unlinked assets appear in the global scope. Process-only coverage checks still inspect supporting published items. Asset-only views show individual findings without a process score.\n'
            '\n'
            'Only records visible to the active actor are included. Search and feedback data without an attributable record appear only for an administrator in the unfiltered global view.'
        ),
        'knowledge_audit.v2.help.summary_cards.title': 'About the Audit Summary Cards',
        'knowledge_audit.v2.help.summary_cards.body': (
            "The five summary cards each surface one audit dimension's issue count.\n\n"
            '- Coverage Gaps — Processes missing a Knowledge Article or Decision Record. Indicates documentation debt.\n'
            '- Review gaps — Overdue items, missing dates and missing validators. Due soon is advisory.\n'
            '- Dependency Risks — Actors with too many process roles or handoffs (single-point-of-failure candidates). Indicates resilience risk.\n'
            '- Search-Supply Gaps — User search queries with low success rate or no matching assets. Indicates retrievability or content gaps.\n'
            '- Governance Integrity — Items with metadata, workflow, or naming issues. Indicates quality discipline gaps.\n\n'
            'Click into the corresponding section below to see the specific items flagged, then take the recommended action.'
        ),
        'knowledge_audit.v2.help.coverage_gaps.title': 'About Coverage & Gaps',
        'knowledge_audit.v2.help.coverage_gaps.body': (
            'This section drills into Coverage Gaps — processes that lack proper documentation.\n\n'
            'Each row is a process, with:\n'
            '- PID — Process ID\n'
            '- Process — Process name\n'
            '- Department — Owning department\n'
            '- Has Knowledge Article — Whether the process has at least one published KA\n'
            '- Has Decision Record — Whether the process has at least one published ADR\n'
            '- Coverage Status — Computed status based on the above\n\n'
            'Action buttons:\n'
            '- Open Process — Navigate to the Processes page with this process pre-selected\n'
            '- Create Knowledge Article — Open the Capture Wizard with KA type pre-selected and process linked\n'
            '- Create Decision Record — Open the Capture Wizard with ADR type pre-selected'
        ),
        'knowledge_audit.v2.help.dependency_risk.title': 'About Dependency Risk',
        'knowledge_audit.v2.help.dependency_risk.body': (
            'This section identifies actors with concentrated knowledge ownership — single-point-of-failure candidates.\n\n'
            'Each row shows:\n'
            '- Actor — The person being analyzed\n'
            '- Process Count — Number of distinct processes they own a role on\n'
            '- Task Count — Number of process tasks assigned to them\n'
            '- Handoffs In/Out — Number of handoffs they receive/originate\n'
            '- Risk Note — Computed signal:\n'
            "  - 'Single-point candidate' — High concentration; they should be cross-trained or redundancy planned\n"
            "  - 'Monitor load' — Above-average concentration; watch for change\n"
            '  - blank — Within normal range\n\n'
            'Recommended actions for Single-point candidates:\n'
            '1. Schedule a knowledge capture session (Capture Wizard)\n'
            "2. Identify a backup actor and assign them as RACI 'Responsible' alongside\n"
            '3. Document tacit knowledge into formal SOPs and AARs'
        ),
        'knowledge_audit.v2.help.search_retrieval.title': 'About Search & Retrieval',
        'knowledge_audit.v2.help.search_retrieval.body': (
            'This section pairs actual user search queries with their success rate, surfacing where the repository fails users.\n\n'
            'Each row shows:\n'
            '- Query — The search term users entered\n'
            '- Search Count — Number of times this query was issued\n'
            '- Success Rate — Percentage of those searches that the user clicked into a result\n'
            '- Matching Assets — Number of assets currently matching this query\n'
            '- Gap Signal — Computed signal:\n'
            "  - 'Critical' — Low success rate AND high search count (users repeatedly fail)\n"
            "  - 'Monitor' — Mixed signals; watch\n"
            "  - 'OK' — Healthy retrieval\n\n"
            'Recommended actions for Critical signals:\n'
            '1. Check whether matching assets exist but are misclassified or poorly titled\n'
            '2. If no asset exists, this is a content gap — add to Capture backlog\n'
            '3. If assets exist but search misses them, improve metadata, tags, or synonyms'
        ),
        'knowledge_audit.v2.help.governance_quality.title': 'About Governance & Quality',
        'knowledge_audit.v2.help.governance_quality.body': (
            'This section surfaces governance debt across two tables:\n\n'
            'Review Gaps — Items past their Next Review Date. Each row shows Type / ID / Title / Owner / Validator / Next Review Date / Gap Type. '
            'Acting on these items keeps the repository trustworthy.\n\n'
            'Governance Gaps — Items with metadata, workflow, or naming issues. Each row shows Type / ID / Title / Status / Gap Type / Age / Assigned To. '
            'Common gap types:\n'
            "- 'Orphaned owner/validator' — The assigned actor no longer exists or has no permission\n"
            "- 'Stale draft' — Draft has not progressed for >90 days\n"
            "- 'Missing metadata' — Required fields like Classification or Effective Date are blank\n"
            "- 'Stuck in review' — Item has been Under Review beyond SLA\n\n"
            'Action buttons:\n'
            "- Open Item — Navigate to the item's edit page\n"
            '- Open Review Calendar — Switch to Review & Approve → Review Calendar tab\n'
            '- Open Governance — Switch to Review & Approve → Decisions tab\n'
            '- Open Validation Queue — Switch to Review & Approve → Validation Queue tab\n'
            '- Open Admin — Switch to Administration page (for orphaned actor fixes)'
        ),
        'knowledge_audit.v2.help.promoted_feedback.title': 'About Promoted Feedback Inputs',
        'knowledge_audit.v2.help.promoted_feedback.body': (
            "Feedback Inputs become 'Promoted' when audit-level review determines they signal a systemic issue worth tracking at the audit level "
            '(not just resolving as individual feedback).\n\n'
            'Each row shows:\n'
            '- Feedback ID — Reference to the original feedback item\n'
            '- Category — Type of issue surfaced\n'
            '- Title — Short title from the original feedback\n'
            '- Promotion Status — Why it was promoted (Pattern / Strategic / Cross-cutting)\n'
            '- Audit Disposition — How the audit team has positioned it (Watch / Investigate / Action / Closed)\n'
            '- Owner — Audit team member responsible\n'
            '- Rationale — Why the audit team promoted this feedback\n'
            '- Created / Updated dates\n\n'
            'Why this matters:\n'
            'Most feedback resolves at the operational level (Sharing & Culture → Feedback / Improvement). '
            'But some feedback reveals deeper systemic patterns — those get promoted here for cross-cycle tracking. '
            "This is the audit team's input mechanism distinct from operational feedback handling."
        ),
        'knowledge_audit.v2.help.recommendations.title': 'About Recommendations',
        'knowledge_audit.v2.help.recommendations.body': (
            'Recommendations are algorithmically generated next-action banners based on the audit findings above.\n\n'
            'Severity tags:\n'
            '- [High] — Red banner; act immediately\n'
            '- [Medium] — Amber banner; act this cycle\n'
            '- [Low] — Blue banner; act when capacity allows\n\n'
            'Each banner includes:\n'
            "- A specific recommendation tied to a finding (e.g., 'Diversify assignments for 1 dependency-risk actors/process zones')\n"
            '- A direct navigation link to the relevant page where the action can be taken\n\n'
            'How recommendations are generated:\n'
            'A rules engine evaluates the dimensional findings and produces recommendations when thresholds are crossed. Examples:\n'
            "- Dependency Risk single-point candidate count > 0 → 'Diversify assignments...'\n"
            "- Governance Gap count > threshold → 'Clean governance integrity issues...'\n"
            "- Coverage Gap on Critical process → 'Capture critical process X...'\n"
            "- Search-Supply gap with high count → 'Investigate search query X...'\n\n"
            "Recommendations are not exhaustive. Review the underlying findings as well — some issues need human judgment that rules can't surface."
        ),
        'knowledge_audit.audit_inputs.heading': 'Audit Inputs',
        'knowledge_audit.km_map.heading': 'Knowledge Map',
        'knowledge_audit.risk.heading': 'Risk Register',
        # ── Knowledge Audit chunk 2: health, headings, action bars (EN) ──
        'knowledge_audit.v2.health.healthy': 'Healthy',
        'knowledge_audit.v2.health.needs_work': 'Needs work',
        'knowledge_audit.v2.health.critical': 'Critical',
        'knowledge_audit.v2.km.heading': 'Process-Knowledge Map',
        'knowledge_audit.v2.km.subtext': 'Inventory of who holds what knowledge across processes. Use this to identify Tacit + Critical entries that need capture.',
        'knowledge_audit.v2.risk.heading': 'Knowledge Risk Register',
        'knowledge_audit.v2.risk.subtext': 'Identified knowledge risks with likelihood, impact, and current status. Required for ISO 30401 risk-based thinking.',
        'knowledge_audit.v2.km.btn.open': 'Open Entry',
        'knowledge_audit.v2.km.btn.edit': 'Edit Entry',
        'knowledge_audit.v2.km.btn.delete': 'Delete Entry',
        'knowledge_audit.v2.km.confirm.delete': 'Delete this knowledge map entry?',
        'knowledge_audit.v2.risk.btn.open': 'Open Risk',
        'knowledge_audit.v2.risk.btn.edit': 'Edit Risk',
        'knowledge_audit.v2.risk.btn.change_status': 'Change Status',
        'knowledge_audit.v2.risk.btn.delete': 'Delete Risk',
        'knowledge_audit.v2.risk.confirm.delete': 'Delete this risk?',
        'knowledge_audit.v2.risk.prompt.change_status_rationale': 'Enter rationale for status change:',
        'knowledge_audit.v2.risk.history.title': 'Status change history',
        'knowledge_audit.v2.risk.history.empty': 'No status changes recorded.',
        'knowledge_audit.v2.hint.select_row': 'Select a row to act.',
        # Risk type labels
        'knowledge_audit.v2.risk.type.knowledge_loss': 'Knowledge Loss',
        'knowledge_audit.v2.risk.type.compliance_gap': 'Compliance Gap',
        'knowledge_audit.v2.risk.type.inconsistency': 'Inconsistency',
        'knowledge_audit.v2.risk.type.duplication': 'Duplication',
        'knowledge_audit.v2.risk.type.access_failure': 'Access Failure',
        # Severity labels (used by Risk likelihood/impact and Capture Priority)
        'knowledge_audit.v2.severity.low': 'Low',
        'knowledge_audit.v2.severity.medium': 'Medium',
        'knowledge_audit.v2.severity.high': 'High',
        # Risk status labels
        'knowledge_audit.v2.risk.status.open': 'Open',
        'knowledge_audit.v2.risk.status.accepted': 'Accepted',
        'knowledge_audit.v2.risk.status.mitigated': 'Mitigated',
        'knowledge_audit.v2.risk.status.closed': 'Closed',
        # Knowledge Map criticality
        'knowledge_audit.v2.km.criticality.critical': 'Critical',
        'knowledge_audit.v2.km.criticality.important': 'Important',
        'knowledge_audit.v2.km.criticality.low': 'Low',
        # Knowledge Map current state
        'knowledge_audit.v2.km.state.tacit_only': 'Tacit Only',
        'knowledge_audit.v2.km.state.partially_documented': 'Partially Documented',
        'knowledge_audit.v2.km.state.documented': 'Documented',
        # Knowledge Map capture priority
        'knowledge_audit.v2.km.priority.high': 'High',
        'knowledge_audit.v2.km.priority.medium': 'Medium',
        'knowledge_audit.v2.km.priority.low': 'Low',
        # Audit filter scope values
        'knowledge_audit.v2.scope.global': 'Global',
        'knowledge_audit.v2.scope.institution': 'Institution',
        'knowledge_audit.v2.scope.department': 'Department',
        'knowledge_audit.v2.scope.all': 'All',
        # Search & Retrieval gap signals
        'knowledge_audit.v2.search.signal.critical': 'Critical',
        'knowledge_audit.v2.search.signal.monitor': 'Monitor',
        'knowledge_audit.v2.search.signal.ok': 'OK',
        # Dependency Risk notes
        'knowledge_audit.v2.dependency.note.single_point': 'Single-point candidate',
        'knowledge_audit.v2.dependency.note.monitor': 'Monitor load',
        # Recommendation severity tags
        'knowledge_audit.v2.recommendation.severity.high': 'High',
        'knowledge_audit.v2.recommendation.severity.medium': 'Medium',
        'knowledge_audit.v2.recommendation.severity.low': 'Low',
        # Questionnaire scale legend (full)
        'knowledge_audit.v2.scale.0': '0 — Not applicable',
        'knowledge_audit.v2.scale.1': '1 — Initial',
        'knowledge_audit.v2.scale.2': '2 — Repeatable',
        'knowledge_audit.v2.scale.3': '3 — Defined',
        'knowledge_audit.v2.scale.4': '4 — Managed',
        'knowledge_audit.v2.scale.5': '5 — Optimizing',
        # Questionnaire compact scale labels (under each radio)
        'knowledge_audit.v2.scale.compact.0': 'N/A',
        'knowledge_audit.v2.scale.compact.1': 'Initial',
        'knowledge_audit.v2.scale.compact.2': 'Repeatable',
        'knowledge_audit.v2.scale.compact.3': 'Defined',
        'knowledge_audit.v2.scale.compact.4': 'Managed',
        'knowledge_audit.v2.scale.compact.5': 'Optimizing',
        # Maturity Level labels (Assessment History)
        'knowledge_audit.v2.maturity.initial': 'Initial',
        'knowledge_audit.v2.maturity.repeatable': 'Repeatable',
        'knowledge_audit.v2.maturity.defined': 'Defined',
        'knowledge_audit.v2.maturity.managed': 'Managed',
        'knowledge_audit.v2.maturity.optimizing': 'Optimizing',
        # Save Assessment / Reset / History action labels and dialog texts
        'knowledge_audit.v2.assessment.btn.save': 'Save Assessment',
        'knowledge_audit.v2.assessment.btn.reset': 'Reset Form',
        'knowledge_audit.v2.assessment.btn.open': 'Open Assessment',
        'knowledge_audit.v2.assessment.btn.compare': 'Compare to Current',
        'knowledge_audit.v2.assessment.btn.delete': 'Delete Assessment',
        'knowledge_audit.v2.assessment.confirm.reset': 'Reset all answers? Unsaved progress will be lost.',
        'knowledge_audit.v2.assessment.confirm.delete': 'Delete this assessment record?',
        'knowledge_audit.v2.assessment.history.heading': 'Assessment History',
        'knowledge_audit.v2.assessment.history.help.title': 'About Assessment History',
        'knowledge_audit.v2.assessment.history.help.body': (
            'Assessment History is the longitudinal record of all maturity assessments saved over time. Use it to:\n\n'
            '- Track maturity evolution — Compare assessments year over year to verify improvement\n'
            '- Identify regressions — A drop in any dimension flags an attention area\n'
            '- Build evidence — Past assessments are part of the ISO 30401 audit trail\n'
            '- Support strategy revisions — Maturity trends inform the next Strategy version\n\n'
            'Maturity Level mapping (from Average Score):\n'
            '- 0.0–1.0 → Initial\n'
            '- 1.0–2.0 → Repeatable\n'
            '- 2.0–3.0 → Defined\n'
            '- 3.0–4.0 → Managed\n'
            '- 4.0–5.0 → Optimizing\n\n'
            "These levels feed the Deployment page's Maturity Assessment, which uses the latest assessment as the canonical maturity snapshot."
        ),
        'knowledge_audit.v2.assessment.col.id': 'ID',
        'knowledge_audit.v2.assessment.col.date': 'Date',
        'knowledge_audit.v2.assessment.col.assessor': 'Assessor',
        'knowledge_audit.v2.assessment.col.avg_score': 'Average Score',
        'knowledge_audit.v2.assessment.col.maturity': 'Maturity Level',
        'knowledge_audit.v2.assessment.col.questions_answered': 'Total Questions Answered',
        'knowledge_audit.v2.assessment.history.hint': 'Saved assessments are stored in Assessment History below.',
        # Empty states
        'knowledge_audit.v2.empty.audit_inputs.title': 'No data to audit yet',
        'knowledge_audit.v2.empty.audit_inputs.body': (
            'The audit needs processes, knowledge assets, and activity to analyze. Start by creating processes '
            'in the Processes page and capturing knowledge assets via the Capture Wizard.'
        ),
        'knowledge_audit.v2.empty.km.title': 'No knowledge map entries yet',
        'knowledge_audit.v2.empty.km.body': (
            "Map your processes to who holds the critical knowledge. Click 'New Entry' to add the first row."
        ),
        'knowledge_audit.v2.empty.risk.title': 'No risks recorded yet',
        'knowledge_audit.v2.empty.risk.body': (
            "Identifying knowledge risks early helps you mitigate them before they bite. Click 'New Risk' to record the first one."
        ),
        'knowledge_audit.v2.empty.history.title': 'No saved assessments yet',
        'knowledge_audit.v2.empty.history.body': (
            "Complete the questionnaire above and click 'Save Assessment' to create your first maturity snapshot."
        ),
        # Framework alignment footers
        'knowledge_audit.v2.framework_note.audit_inputs': (
            'Framework alignment: ISO 30401 §9.1 (monitoring, measurement, analysis, evaluation); '
            'EFQM Results criterion; Annex B (Knowledge Audit Toolkit).'
        ),
        'knowledge_audit.v2.framework_note.knowledge_map': (
            'Framework alignment: Annex B §3 (Process-Knowledge Mapping). '
            'Feeds the Capture Wizard backlog and Strategy Priority Domains.'
        ),
        'knowledge_audit.v2.framework_note.risk_register': (
            'Framework alignment: ISO 30401 §6.1.1 (risks and opportunities); '
            'ISO 9001 §6.1 (risk-based thinking); Annex B §4 (Risk Register).'
        ),
        'knowledge_audit.v2.framework_note.questionnaire': (
            'Framework alignment: Annex B §5 (Audit Questionnaire); Annex G '
            '(Maturity Assessment). Results feed the Maturity Level on the Deployment page.'
        ),
        'knowledge_audit.audit.age_day_one': '1 day',
        'knowledge_audit.audit.age_days_n': '{days} days',
        'knowledge_audit.km_map.dialog.edit_title': 'Edit Knowledge Map Entry',
        'knowledge_audit.risk.dialog.edit_title': 'Edit Risk Register Entry',
        # ── French localization audit additions (EN) ─────────────────────
        # ui.py: sidebar tooltips and graph viewer toolbar
        'ui.sidebar.tooltip.toggle': 'Collapse/Expand Sidebar',
        'ui.sidebar.tooltip.theme': 'Toggle Light/Dark Mode',
        'ui.graph.placeholder.no_data': 'No data to render. Add processes/tasks first.',
        'ui.graph.toolbar.fit': 'Fit',
        'ui.graph.toolbar.hundred': '100%',
        'ui.graph.toolbar.zoom_in': 'Zoom +',
        'ui.graph.toolbar.zoom_out': 'Zoom -',
        'ui.graph.toolbar.reset_pan': 'Reset pan',
        'ui.db.no_actors': 'No actors found in DB {db_path}. Using wrong database?',
        'ui.status_badge.draft_editable': 'DRAFT — editable',
        'ui.status_badge.draft_readonly': 'DRAFT — read-only',
        'ui.status_badge.under_review': 'UNDER REVIEW — locked',
        'ui.status_badge.published': 'PUBLISHED — read-only',
        'ui.status_badge.superseded': 'SUPERSEDED — archived',
        'ui.status_badge.retired': 'RETIRED — archived',
        'ui.state_guidance.next_add_tasks': 'Next: add tasks, then Submit for Review.',
        # shared_ui.py: prereqs, guidance, indicators
        'shared_ui.prereq.owner': 'Owner',
        'shared_ui.prereq.validator': 'Validator',
        'shared_ui.prereq.effective_date': 'Effective Date',
        'shared_ui.indicator.ok': 'ok',
        'shared_ui.indicator.missing': 'missing',
        'shared_ui.prereq.summary.missing': 'Publish prerequisites: missing {fields}',
        'shared_ui.prereq.summary.ready': 'Publish prerequisites: ready',
        'shared_ui.guidance.view_only': 'View-only. Ask Admin to grant edit access.',
        'shared_ui.guidance.use_new_version': 'Use Create New Version to edit.',
        'shared_ui.guidance.next_resolution_steps': 'Next: write resolution steps, then Submit for Review.',
        'shared_ui.guidance.next_add_tasks': 'Next: add tasks, then Submit for Review.',
        'shared_ui.guidance.read_only_state': 'Read-only state.',
        'shared_ui.guidance.next_approve_publish': 'Next: Approve Publish.',
        'shared_ui.guidance.complete_prereqs': 'Next: complete publish prerequisites ({fields}), then Approve Publish.',
        # visualize_page.py: labels, buttons, placeholders, tooltips, read view sections
        'visualize.bookmark.off': '☆ Bookmark',
        'visualize.bookmark.on': '⭐ Bookmarked',
        'visualize.bookmark.tip.save_process': 'Save this process to My Work bookmarks.',
        'visualize.bookmark.tip.open_process_first': 'Open a process first.',
        'visualize.bookmark.tip.save_asset': 'Save this asset to My Work bookmarks.',
        'visualize.bookmark.tip.open_asset_first': 'Open a knowledge asset first.',
        'visualize.field.process': 'Process:',
        'visualize.field.institution': 'Institution:',
        'visualize.field.department': 'Department:',
        'visualize.field.knowledge_asset': 'Knowledge Asset:',
        'visualize.btn.load': 'Load',
        'visualize.btn.refresh': 'Refresh',
        'visualize.btn.load_map': 'Load Map',
        'visualize.btn.view_bpmn': 'View Process Flow',
        'visualize.btn.open': 'Open',
        'visualize.btn.open_larger_diagram': 'Open larger diagram',
        'visualize.tooltip.refresh_department_map': 'Refresh Department Map',
        'visualize.tooltip.refresh_system_map': 'Refresh System Map',
        'visualize.heading.tasks': 'Tasks',
        'visualize.placeholder.no_accessible': 'No accessible data to render (access restrictions may apply).',
        'visualize.placeholder.not_enough_tasks': 'Not enough tasks to infer interactions.',
        'visualize.placeholder.select_process_read': 'Select a process to open wiki-style read view.',
        'visualize.placeholder.select_asset_read': 'Select a knowledge asset to open wiki-style read view.',
        'visualize.placeholder.no_visible_processes': 'No visible processes available.',
        'visualize.placeholder.no_visible_assets': 'No visible knowledge assets available.',
        'visualize.placeholder.unable_open_process': 'Unable to open this process. Refresh and try again.',
        'visualize.placeholder.unable_open_asset': 'Unable to open this knowledge asset. Refresh and try again.',
        'visualize.placeholder.process_unavailable_fmt': 'Process P{id} is no longer available.',
        'visualize.placeholder.asset_unavailable_fmt': 'Knowledge asset A{id} is no longer available.',
        'visualize.placeholder.restricted_fmt': 'Restricted: {reason}',
        'visualize.loading.bpmn': 'Rendering process flow…',
        'visualize.loading.interactions': 'Rendering interactions…',
        'visualize.loading.institution': 'Rendering institution map…',
        'visualize.loading.institution_bpmn': 'Rendering institution process flow…',
        'visualize.loading.department': 'Rendering department map…',
        'visualize.loading.system_map': 'Rendering system map…',
        'visualize.loading.bpmn_visual': 'Loading process flow visual…',
        'visualize.error.bpmn': 'Process Flow Render Error',
        'visualize.error.interactions': 'Interactions Render Error',
        'visualize.error.institution_map': 'Institution Map Error',
        'visualize.error.institution_bpmn': 'Institution Process Flow Error',
        'visualize.error.department_map': 'Department Map Error',
        'visualize.error.system_map': 'System Map Error',
        'visualize.read.section.how_flows': 'How the process flows',
        'visualize.read.section.related_assets': 'Related knowledge assets',
        'visualize.read.section.governance_summary': 'Governance summary',
        'visualize.read.section.knowledge_content': 'Knowledge content',
        'visualize.read.section.linked_process': 'Linked process context',
        'visualize.read.section.document_info': 'Document info',
        'visualize.read.section.visual_support': 'Visual support',
        'visualize.read.visual.figure_caption': 'Figure: Existing process flow/render output used as visual support for consultation.',
        'visualize.read.visual.no_visual': 'No visual is currently available for this process.',
        'visualize.read.visual.unable_load': 'Unable to load visual. Continue with article text below.',
        'visualize.read.visual.intro_process': 'The existing process flow/rendered output is embedded below as a figure for reading support.',
        'visualize.read.visual.intro_asset': 'For operational context, the related process visual is embedded below from existing process flow/render output.',
        'visualize.read.process_intro': 'This page provides a consultation view of {name}.',
        'visualize.read.process_summary_fallback': 'The process record currently contains a short summary rather than a long-form description.',
        'visualize.read.process_flow_intro': 'The sequence below summarizes the process in practical operating order.',
        'visualize.read.process_flow_empty': 'No detailed task sequence is available yet for this process.',
        'visualize.read.related_assets_empty': 'No related knowledge assets are currently visible for your access scope.',
        'visualize.read.asset_intro': 'This {asset_type} knowledge page captures governed knowledge for consultation and reuse.',
        'visualize.read.asset_intro_fallback': 'It is intended to support informed operational or architectural decisions.',
        'visualize.read.asset_status_fmt': 'It is currently in {status} status and is read-only in this view.',
        'visualize.read.asset_no_sections': 'Detailed content sections have not been fully documented yet for this asset.',
        'visualize.read.asset_linked_fmt': 'This asset is linked to {name}. {description}',
        'visualize.read.asset_linked_no_desc': 'The linked process has no extended description in the current record.',
        'visualize.read.asset_linked_ref_fmt': 'This asset references process P{id}.',
        'visualize.read.asset_no_link': 'No process link is currently set for this asset.',
        'visualize.read.context.in_dept_inst': 'It is primarily situated in {department}, {institution}.',
        'visualize.read.context.in_inst': 'It is associated with the institution {institution}.',
        'visualize.read.context.in_dept': 'It is associated with the department {department}.',
        'visualize.read.context.none': 'Its institutional context is not explicitly filled in this record.',
        'visualize.read.asset_section.problem': 'Problem',
        'visualize.read.asset_section.symptoms': 'Symptoms',
        'visualize.read.asset_section.environment': 'Environment',
        'visualize.read.asset_section.root_cause': 'Root Cause',
        'visualize.read.asset_section.resolution_steps': 'Resolution Steps',
        'visualize.read.asset_section.workarounds': 'Workarounds',
        'visualize.read.asset_section.verification': 'Verification',
        'visualize.read.asset_section.context': 'Context',
        'visualize.read.asset_section.decision': 'Decision',
        'visualize.read.asset_section.rationale': 'Rationale',
        'visualize.read.asset_section.options_considered': 'Options Considered',
        'visualize.read.asset_section.consequences': 'Consequences',
        'visualize.read.asset_section.references': 'References',
        # sharing_page.py: treeview column headings
        'sharing.col.title': 'Title',
        'sharing.col.target': 'Target',
        'sharing.col.roles': 'Roles',
        'sharing.col.completed': 'Completed',
        'sharing.col.scope': 'Scope',
        'sharing.col.start': 'Start',
        'sharing.col.due': 'Due',
        'sharing.col.status': 'Status',
        'sharing.col.participants': 'Participants',
        'sharing.col.domain': 'Domain',
        'sharing.col.facilitator': 'Facilitator',
        'sharing.col.members': 'Members',
        'sharing.col.category': 'Category',
        'sharing.col.submitted_by': 'Submitted By',
        'sharing.col.assigned_to': 'Assigned To',
        'sharing.col.updated': 'Updated',
        'sharing.col.type': 'Type',
        'sharing.col.assigned': 'Assigned',
        'sharing.col.linked_type': 'Linked Type',
        'sharing.col.linked_id': 'Linked Id',
        'sharing.col.owner': 'Owner',
        'sharing.col.source_feedback': 'Source Feedback',
        'sharing.col.date': 'Date',
        'sharing.col.actor': 'Actor',
        'sharing.col.reason': 'Reason',
        'sharing.highlights.empty': 'No highlights yet.',
        # sharing_page.py: empty states
        'sharing.empty.onboarding': 'No onboarding items defined yet. Create onboarding steps to guide new team members.',
        'sharing.empty.routines': 'No contribution routines active. Set up regular knowledge capture sessions.',
        'sharing.empty.communities': 'No communities of practice yet. Create communities to connect knowledge holders across teams.',
        'sharing.empty.feedback': 'No feedback submitted yet. Encourage team members to share improvement suggestions.',
        'sharing.empty.recognition': 'No recognition entries yet. Acknowledge contributions to motivate knowledge sharing.',
        # sharing_page.py: form dialog titles, labels, validation
        'sharing.dialog.onboarding.title': 'Add Onboarding Item',
        'sharing.dialog.onboarding.field.title': 'Title *',
        'sharing.dialog.onboarding.field.description': 'Description',
        'sharing.dialog.onboarding.field.linked_target': 'Linked page/feature (e.g., Strategy, Search)',
        'sharing.dialog.onboarding.field.target_roles': 'Target role(s), comma-separated (blank = all)',
        'sharing.dialog.onboarding.field.display_order': 'Display order',
        'sharing.dialog.onboarding.error.title_required': 'Title is required.',
        'sharing.dialog.onboarding.error.order_numeric': 'Display order must be a number.',
        'sharing.dialog.routine.title': 'Create Contribution Routine',
        'sharing.dialog.routine.field.title': 'Title *',
        'sharing.dialog.routine.field.description': 'Description',
        'sharing.dialog.routine.field.scope_type': 'Scope type',
        'sharing.dialog.routine.field.scope_value': 'Scope value (role / domain, optional)',
        'sharing.dialog.routine.field.start_date': 'Start date (YYYY-MM-DD)',
        'sharing.dialog.routine.field.due_date': 'Due date (YYYY-MM-DD)',
        'sharing.dialog.routine.error.title_required': 'Title is required.',
        'sharing.dialog.community.title': 'Create Community',
        'sharing.dialog.community.field.title': 'Community title *',
        'sharing.dialog.community.field.domain_theme': 'Domain / theme',
        'sharing.dialog.community.field.purpose': 'Purpose',
        'sharing.dialog.community.error.title_required': 'Community title is required.',
        'sharing.dialog.highlight.title': 'Add Community Highlight',
        'sharing.dialog.highlight.field.title': 'Highlight title *',
        'sharing.dialog.highlight.field.summary': 'Summary',
        'sharing.dialog.highlight.field.date': 'Date (YYYY-MM-DD)',
        'sharing.dialog.highlight.error.title_required': 'Highlight title is required.',
        'sharing.dialog.feedback.title': 'Submit Feedback',
        'sharing.dialog.feedback.field.title': 'Feedback title *',
        'sharing.dialog.feedback.field.description': 'Description',
        'sharing.dialog.feedback.field.category': 'Category',
        'sharing.dialog.feedback.field.linked_item_type': 'Linked item type (optional)',
        'sharing.dialog.feedback.field.linked_item_id': 'Linked item ID (optional)',
        'sharing.dialog.feedback.error.title_required': 'Feedback title is required.',
        'sharing.dialog.feedback.error.linked_id_numeric': 'Linked item ID must be a number.',
        'sharing.dialog.feedback.resolution_title': 'Resolve Feedback',
        'sharing.dialog.feedback.field.resolution_notes': 'Resolution notes',
        'sharing.dialog.feedback.promote_title': 'Propose Promotion',
        'sharing.dialog.feedback.promote_target': 'Promotion type: {promotion_type}',
        'sharing.dialog.feedback.field.rationale': 'Rationale *',
        'sharing.dialog.feedback.field.reviewer_actor_id': 'Reviewer actor ID (optional)',
        'sharing.dialog.feedback.error.reviewer_numeric': 'Reviewer actor ID must be a number.',
        'sharing.dialog.feedback.review_title': 'Review Promotion',
        'sharing.dialog.feedback.review_target': 'Promotion type: {promotion_type}',
        'sharing.dialog.feedback.field.decision': 'Decision',
        'sharing.dialog.feedback.field.review_notes': 'Decision notes',
        'sharing.dialog.feedback.execution_title': 'On approve — execution payload',
        'sharing.dialog.feedback.no_payload': 'No additional payload required for this promotion type.',
        'sharing.dialog.feedback.error.owner_numeric': 'Owner actor ID must be a number.',
        'sharing.dialog.feedback.error.ids_numeric': 'Strategy / domain / objective IDs must be numbers.',
        'sharing.dialog.improvement.field.title': 'Action title',
        'sharing.dialog.improvement.field.description': 'Action description',
        'sharing.dialog.improvement.field.owner_actor_id': 'Owner actor ID',
        'sharing.dialog.improvement.field.due_date': 'Due date (YYYY-MM-DD, optional)',
        'sharing.dialog.improvement.closure_title': 'Close Improvement Action',
        'sharing.dialog.improvement.field.closure_notes': 'Closure notes',
        'sharing.dialog.improvement.field.closure_category': 'Closure category',
        'sharing.dialog.candidate.field.title': 'Candidate title',
        'sharing.dialog.candidate.field.summary': 'Candidate summary',
        'sharing.dialog.candidate.field.strategy_id': 'Existing strategy ID (optional)',
        'sharing.dialog.candidate.field.domain_id': 'Linked strategy domain ID (optional)',
        'sharing.dialog.candidate.field.objective_id': 'Linked strategy objective ID (optional)',
        'sharing.dialog.candidate.field.disposition_rationale': 'Optional initial rationale',
        'sharing.dialog.audit_signal.field.title': 'Audit input signal title',
        'sharing.dialog.audit_signal.field.summary': 'Signal summary',
        'sharing.dialog.audit_signal.field.owner_actor_id': 'Owner actor ID (optional)',
        'sharing.dialog.audit_disposition.title': 'Set Audit Input Disposition',
        'sharing.dialog.audit_disposition.field.disposition': 'Disposition',
        'sharing.dialog.audit_disposition.field.rationale': 'Rationale / comments',
        'sharing.dialog.audit_disposition.error.required': 'Select a disposition value.',
        'sharing.dialog.recognition.title': 'Issue Recognition',
        'sharing.dialog.recognition.field.actor_id': 'Actor ID to recognize *',
        'sharing.dialog.recognition.field.title': 'Title *',
        'sharing.dialog.recognition.field.reason': 'Reason',
        'sharing.dialog.recognition.field.date': 'Date (YYYY-MM-DD)',
        'sharing.dialog.recognition.error.actor_required': 'Actor ID to recognize is required (numeric).',
        'sharing.dialog.recognition.error.title_required': 'Title is required.',
        # strategy_page.py: treeview column headings and simpledialog prompts
        'strategy.review.col.date': 'Date',
        'strategy.review.col.actor': 'Actor',
        'strategy.review.col.action': 'Action',
        'strategy.review.col.status': 'Status',
        'strategy.review.col.comments': 'Comments',
        'strategy.candidate.col.title': 'Title',
        'strategy.candidate.col.disposition': 'Disposition',
        'strategy.candidate.col.linked_strategy': 'Linked Strategy',
        'strategy.candidate.col.feedback_category': 'Feedback Category',
        'strategy.candidate.col.promotion_status': 'Promotion Status',
        'strategy.candidate.col.reviewed': 'Reviewed',
        'strategy.candidate.col.age_days': 'Age Days',
        'strategy.candidate.col.updated': 'Updated',
        'strategy.prompt.objective.title': 'Objective',
        'strategy.prompt.objective.title_label': 'Objective title:',
        'strategy.prompt.metric.title': 'Metric',
        'strategy.prompt.metric.label': 'Target metric name:',
        'strategy.prompt.target.title': 'Target',
        'strategy.prompt.target.label': 'Target value (number):',
        'strategy.prompt.due_date.title': 'Due Date',
        'strategy.prompt.due_date.label': 'Due date YYYY-MM-DD:',
        'strategy.prompt.priority.title': 'Priority',
        'strategy.prompt.priority.label': 'Priority (High/Medium/Low):',
        'strategy.prompt.domain.title': 'Priority Domain',
        'strategy.prompt.domain.label': 'Domain or process name:',
        'strategy.prompt.process_link.title': 'Process Link (optional)',
        'strategy.prompt.process_link.label': 'Known process names sample: {sample}\nEnter process name to link:',
        'strategy.prompt.rationale.title': 'Rationale',
        'strategy.prompt.rationale.label': 'Why this priority?',
        'strategy.prompt.roadmap.title': 'Roadmap Item',
        'strategy.prompt.roadmap.label': 'Milestone title:',
        'strategy.prompt.phase.title': 'Phase',
        'strategy.prompt.phase.label': 'Phase (e.g., Phase 1):',
        'strategy.prompt.description.title': 'Description',
        'strategy.prompt.description.label': 'Description:',
        'strategy.prompt.start.title': 'Start',
        'strategy.prompt.start.label': 'Planned start YYYY-MM-DD:',
        'strategy.prompt.end.title': 'End',
        'strategy.prompt.end.label': 'Planned end YYYY-MM-DD:',
        'strategy.prompt.dependencies.title': 'Dependencies',
        'strategy.prompt.dependencies.label': 'Dependency notes:',
        'strategy.prompt.kpi.title': 'Performance Indicator Target',
        'strategy.prompt.kpi.label': 'Metric name/code:',
        'strategy.prompt.cadence.title': 'Cadence',
        'strategy.prompt.cadence.label': 'Cadence (Monthly/Quarterly):',
        'strategy.prompt.rationale_value.label': 'Rationale:',
        'strategy.prompt.disposition_notes.title': 'Disposition notes',
        'strategy.prompt.disposition_notes.label': 'Optional notes:',
        # strategy_page.py: child tab column headers
        'strategy.child.objective.col.title': 'Objective',
        'strategy.child.objective.col.metric': 'Target metric',
        'strategy.child.objective.col.target_value': 'Target value',
        'strategy.child.objective.col.status': 'Status',
        'strategy.child.domain.col.name': 'Domain / process',
        'strategy.child.domain.col.priority': 'Priority',
        'strategy.child.domain.col.owner': 'Owner',
        'strategy.child.domain.col.status': 'Status',
        'strategy.child.roadmap.col.phase': 'Phase',
        'strategy.child.roadmap.col.title': 'Milestone',
        'strategy.child.roadmap.col.planned_end': 'Planned end',
        'strategy.child.roadmap.col.status': 'Status',
        'strategy.child.kpi.col.metric': 'Metric',
        'strategy.child.kpi.col.target_value': 'Target value',
        'strategy.child.kpi.col.cadence': 'Cadence',
        'strategy.child.kpi.col.owner': 'Owner',
        # strategy_page.py: form dialogs
        'strategy.dialog.objective.title': 'Add Objective',
        'strategy.dialog.objective.field.title': 'Objective title',
        'strategy.dialog.objective.field.metric': 'Target metric name',
        'strategy.dialog.objective.field.target_value': 'Target value (number)',
        'strategy.dialog.objective.field.due_date': 'Due date (YYYY-MM-DD)',
        'strategy.dialog.objective.field.priority': 'Priority',
        'strategy.dialog.objective.error.title_required': 'Objective title is required.',
        'strategy.dialog.objective.error.target_numeric': 'Target value must be numeric.',
        'strategy.dialog.domain.title': 'Add Priority Domain',
        'strategy.dialog.domain.field.name': 'Domain or process name',
        'strategy.dialog.domain.field.process_link': 'Link to process',
        'strategy.dialog.domain.field.rationale': 'Rationale',
        'strategy.dialog.domain.field.priority': 'Priority',
        'strategy.dialog.domain.error.name_required': 'Domain or process name is required.',
        'strategy.dialog.roadmap.title': 'Add Roadmap Item',
        'strategy.dialog.roadmap.field.title': 'Milestone title',
        'strategy.dialog.roadmap.field.phase': 'Phase (e.g., Phase 1)',
        'strategy.dialog.roadmap.field.description': 'Description',
        'strategy.dialog.roadmap.field.planned_start': 'Planned start (YYYY-MM-DD)',
        'strategy.dialog.roadmap.field.planned_end': 'Planned end (YYYY-MM-DD)',
        'strategy.dialog.roadmap.field.dependencies': 'Dependency notes',
        'strategy.dialog.roadmap.error.title_required': 'Milestone title is required.',
        'strategy.dialog.kpi.title': 'Add KPI Target',
        'strategy.dialog.kpi.field.metric': 'Metric name',
        'strategy.dialog.kpi.field.target_value': 'Target value (number)',
        'strategy.dialog.kpi.field.cadence': 'Cadence',
        'strategy.dialog.kpi.field.rationale': 'Rationale',
        'strategy.dialog.kpi.error.metric_required': 'Metric name is required.',
        'strategy.dialog.kpi.error.target_numeric': 'Target value must be numeric.',
        'strategy.overview.empty_state': 'No KM strategy defined yet. Create your first strategy to set objectives and plan your roadmap.',
        'strategy.empty.overview': 'No KM Strategy defined yet. Create one in the Strategy Editor tab to begin.',
        'strategy.empty.objectives': 'No objectives defined yet. Click Add to create your first strategic objective.',
        'strategy.empty.domains': 'No priority domains defined yet. Click Add to identify high-priority knowledge areas.',
        'strategy.empty.roadmap': 'No roadmap items yet. Click Add to plan your KM milestones.',
        'strategy.empty.kpi': 'No KPI targets set. Click Add to define measurable goals.',
        'strategy.empty.review': "No review decisions recorded yet. Decisions will appear here when strategy reviews are conducted.",
        'strategy.empty.candidates': "No feedback candidates pending. When users submit improvement suggestions for the strategy, they'll appear here for review.",
        # KM Strategy v2 — page-level help and per-tab help popups.
        'strategy.v2.help.close': 'Close',
        'strategy.v2.help.page.title': 'About KM Strategy',
        'strategy.v2.help.page.body': (
            'This page is where you define and manage the Knowledge Management strategy for the organization. '
            "The strategy is the top-level driver that aligns objectives, knowledge domains, KPIs, and roadmap milestones with the organization's mission "
            'and ISO 30401 leadership requirements.\n\n'
            'Seven tabs work together:\n\n'
            '- Overview — A read-only summary of the active strategy (status, owner, reviewer, dates, objective progress, KPI count, next review).\n\n'
            '- Strategy Editor — Create, edit, and manage the lifecycle of strategies. Use New Draft to start a new version, Save / Submit to push it through review, '
            'Activate to make it the live strategy, and Archive to retire old versions.\n\n'
            '- Objectives — Specific, measurable strategic objectives with target metrics and target values. Each objective rolls up to the Active strategy.\n\n'
            '- Priority Domains — Knowledge domains (e.g., IT Operations, HR Processes, Compliance) ranked by strategic priority. '
            'This drives where the team focuses capture and curation effort first.\n\n'
            '- Roadmap — Phased milestones (Phase 1, Phase 2, Phase 3) with planned end dates. The roadmap turns the strategy into a sequenced execution plan.\n\n'
            '- Performance Indicator Targets — KPI definitions with target values and measurement cadences (Monthly / Quarterly). '
            'These KPIs feed the dashboards and the Reports & Evidence pack.\n\n'
            '- Review/Decisions — A log of all formal review actions taken on the strategy (initial review, quarterly checks, decisions made). '
            'Provides the audit trail required by ISO 30401.\n\n'
            '- Feedback Candidates — User-submitted improvement suggestions for the strategy, with disposition workflow '
            '(Incorporated / Pending / Rejected / Superseded). Closes the loop between operational use and strategic governance.\n\n'
            'The Strategy is alive: it has a lifecycle (Draft → Submitted → Active → Archived), is reviewed on a defined cadence, '
            'and is continuously improved through feedback candidates.'
        ),
        'strategy.v2.help.overview.title': 'About the Overview',
        'strategy.v2.help.overview.body': (
            'The Overview gives you a one-glance status of the currently Active strategy.\n\n'
            'What you see:\n'
            '- Active strategy ID and title\n'
            '- Status (Draft / Submitted / Active / Archived)\n'
            '- Owner (the actor accountable for the strategy) and Reviewer (the actor who validates it)\n'
            '- Effective Date (when this strategy version became active)\n'
            '- Next Review Date (when it is due for periodic review)\n'
            '- Objectives summary (completed / in progress / overdue)\n'
            '- KPI targets count\n\n'
            'If no strategy is active, the Overview will guide you to the Strategy Editor to create one. '
            'To make changes, switch to the Strategy Editor tab.'
        ),
        'strategy.v2.help.editor.title': 'About the Strategy Editor',
        'strategy.v2.help.editor.body': (
            'The Strategy Editor is where you author and govern strategy documents.\n\n'
            'Lifecycle:\n'
            '- Draft — Editable. Use New Draft to create a fresh version.\n'
            '- Submitted — Sent to the Reviewer for validation. The Reviewer may Approve or Request Changes.\n'
            '- Active — The currently published strategy. Only one strategy can be Active at a time.\n'
            '- Archived — Retired strategies, kept for audit purposes.\n\n'
            'Action buttons:\n'
            '- New Draft — Create a new strategy version\n'
            '- Save — Persist current edits without changing status\n'
            '- Submit — Send the draft to the Reviewer\n'
            '- Request Changes — Reviewer action: send back to owner with comments\n'
            '- Activate — Reviewer action: publish the strategy and supersede the previous Active one\n'
            '- Archive — Move an inactive strategy to Archived\n'
            '- Export Evidence — Generate a formatted evidence document of the strategy for the Reports & Evidence pack\n\n'
            'Required fields:\n'
            'Title, Summary, Owner, Reviewer, Effective Date, Review Frequency, Next Review Date.\n\n'
            'Optional:\n'
            'Context/Problem (what the strategy responds to), Scope (what it covers), Notes.'
        ),
        'strategy.v2.help.objectives.title': 'About Objectives',
        'strategy.v2.help.objectives.body': (
            'Strategic objectives are the measurable outcomes the KM Strategy commits to achieving. '
            'Each objective should follow SMART principles (Specific, Measurable, Achievable, Relevant, Time-bound).\n\n'
            'Each objective has:\n'
            "- Objective — The outcome statement (e.g., 'Capture top 20 critical processes')\n"
            "- Target metric — How progress is measured (e.g., 'Processes documented')\n"
            '- Target value — The numeric target (e.g., 20)\n'
            '- Status — Planned / In Progress / Completed / Blocked / Cancelled\n\n'
            'Objectives are linked to the Active strategy. They appear in the Overview summary (X of Y completed) '
            'and feed the Reports & Evidence pack.\n\n'
            'Tip: Keep the number of objectives small (3–7) for focus. Sub-objectives or task lists can live in your project tracker, not here.'
        ),
        'strategy.v2.help.domains.title': 'About Priority Domains',
        'strategy.v2.help.domains.body': (
            "Priority domains rank the organization's knowledge domains by strategic importance. "
            'They drive where capture and curation effort goes first.\n\n'
            'Each entry has:\n'
            "- Domain / process — The knowledge area (e.g., 'IT Operations', 'HR Processes', 'Compliance Documentation')\n"
            '- Priority — High / Medium / Low\n'
            '- Owner — The actor accountable for the domain\n'
            '- Status — Planned / Active / Completed / Deferred\n\n'
            'Why this matters:\n'
            'Public-sector organizations have more knowledge to capture than capacity to capture it. '
            "Priority domains force a strategic choice: 'We will document IT Operations and HR before Compliance this year.' "
            'This list directly informs the Capture Wizard backlog and the Knowledge Audit scope.'
        ),
        'strategy.v2.help.roadmap.title': 'About the Roadmap',
        'strategy.v2.help.roadmap.body': (
            'The roadmap turns the strategy into a sequenced execution plan with phased milestones and planned end dates.\n\n'
            'Each milestone has:\n'
            '- Phase — Phase 1 (foundation), Phase 2 (expansion), Phase 3 (maturity)\n'
            "- Milestone — The deliverable (e.g., 'Establish governance committee', 'Capture HR critical processes')\n"
            '- Planned end — Target completion date\n'
            '- Status — Planned / In Progress / Completed / Delayed\n\n'
            'The phases align with the deployment maturity levels in Annex G of the framework. '
            'Phase 1 typically corresponds to Initial → Defined maturity, Phase 2 to Defined → Managed, '
            'Phase 3 to Managed → Optimizing.\n\n'
            "Tip: Keep milestones outcome-oriented ('repository taxonomy defined') rather than activity-oriented ('hold a workshop')."
        ),
        'strategy.v2.help.kpis.title': 'About Performance Indicator Targets',
        'strategy.v2.help.kpis.body': (
            'This is where you define the KPI targets that measure whether the strategy is succeeding.\n\n'
            'Each KPI has:\n'
            "- Metric — The indicator name (e.g., 'Active contribution rate', 'Asset freshness', 'Search success rate', 'Average retrieval time')\n"
            '- Target value — The numeric target\n'
            '- Cadence — How often the KPI is measured (Monthly / Quarterly)\n'
            '- Owner — The actor accountable for the KPI\n\n'
            'These KPI definitions are the source of truth for:\n'
            '- The KPI dashboard (Reports & Evidence → KPIs tab)\n'
            '- The Framework Health page metrics\n'
            '- Monthly / Quarterly governance review meetings\n\n'
            'Tip: Use the four canonical KM KPIs from Annex F as a starting point: '
            'contribution rate, freshness, search success, retrieval time.'
        ),
        'strategy.v2.help.review.title': 'About Review and Decisions',
        'strategy.v2.help.review.body': (
            'This tab logs all formal review actions taken on the strategy, providing the audit trail required by '
            'ISO 30401 leadership clauses.\n\n'
            'Each entry captures:\n'
            '- Date — When the review or decision occurred\n'
            '- Actor — Who logged the entry\n'
            "- Action — What was done (e.g., 'Initial review', 'Quarterly check', 'Activate', 'Archive')\n"
            '- Status — The resulting state\n'
            '- Comments — Free-text rationale or notes\n\n'
            'When entries are created automatically:\n'
            'The system creates an entry whenever a strategy is Activated, Archived, or has its status changed via the Strategy Editor.\n\n'
            'When to add a manual entry:\n'
            'After a quarterly review meeting, after a sponsor decision, after an exception is granted — anything that should be traceable.\n\n'
            'This log is included in the Strategy section of the evidence pack.'
        ),
        'strategy.v2.help.feedback.title': 'About Feedback Candidates',
        'strategy.v2.help.feedback.body': (
            'Feedback candidates are user-submitted improvement suggestions for the strategy. '
            'They flow in from comment fields and feedback forms across the app.\n\n'
            'Disposition workflow:\n'
            '- Mark Incorporated — The suggestion was adopted into the next strategy draft\n'
            '- Keep Pending — Under consideration; revisit at the next review cycle\n'
            '- Reject Candidate — Out of scope or not viable; record the rationale\n'
            '- Mark Superseded/Obsolete — A newer suggestion or strategy version replaces this one\n\n'
            'Why this matters:\n'
            'Closing the loop between operational use and strategic governance is a hallmark of a mature KM system. '
            'Auditors look for evidence that user feedback is reviewed and dispositioned — not just collected. '
            'Candidates flow through the disposition workflow on their own track; their disposition state does not block strategy activation.'
        ),
        # KM Strategy v2 — chunk 2: editor field labels, overview cards, status names.
        'strategy.v2.field.owner': 'Owner',
        'strategy.v2.field.reviewer': 'Reviewer',
        'strategy.v2.field.effective_date': 'Effective Date',
        'strategy.v2.field.next_review_date': 'Next Review Date',
        'strategy.v2.field.review_frequency': 'Review Frequency',
        'strategy.v2.btn.edit_strategy': 'Edit Strategy',
        'strategy.v2.overview.editing_label': 'Editing:',
        'strategy.v2.overview.in_n_days': 'in {n} days',
        'strategy.v2.overview.overdue_by_n_days': 'overdue by {n} days',
        'strategy.v2.overview.objectives_card': 'Objectives',
        'strategy.v2.overview.kpi_targets_card': 'KPI Targets',
        'strategy.v2.overview.next_review_card': 'Next Review',
        'strategy.v2.overview.completed_format': '{done} / {total} completed',
        'strategy.v2.overview.in_progress_overdue': '{in_progress} in progress, {overdue} overdue',
        'strategy.v2.overview.kpis_defined': '{count} defined',
        'strategy.v2.actor.unknown': '(unknown)',
        'strategy.v2.review.status_logged': 'Logged',
        'strategy.v2.status.draft': 'Draft',
        'strategy.v2.status.submitted': 'Submitted',
        'strategy.v2.status.active': 'Active',
        'strategy.v2.status.archived': 'Archived',
        'strategy.v2.status.planned': 'Planned',
        'strategy.v2.status.in_progress': 'In Progress',
        'strategy.v2.status.completed': 'Completed',
        'strategy.v2.status.blocked': 'Blocked',
        'strategy.v2.status.cancelled': 'Cancelled',
        'strategy.v2.status.delayed': 'Delayed',
        'strategy.v2.status.deferred': 'Deferred',
        'strategy.v2.priority.high': 'High',
        'strategy.v2.priority.medium': 'Medium',
        'strategy.v2.priority.low': 'Low',
        'strategy.v2.cadence.monthly': 'Monthly',
        'strategy.v2.cadence.quarterly': 'Quarterly',
        'strategy.v2.cadence.weekly': 'Weekly',
        'strategy.v2.cadence.annual': 'Annual',
        'strategy.v2.empty.objectives.title': 'No objectives defined',
        'strategy.v2.empty.objectives.body': "Add strategic objectives to track outcomes. Click 'Add' to define your first one.",
        'strategy.v2.empty.domains.title': 'No priority domains',
        'strategy.v2.empty.domains.body': "Rank knowledge domains by strategic importance to focus capture effort. Click 'Add' to start.",
        'strategy.v2.empty.roadmap.title': 'No roadmap milestones',
        'strategy.v2.empty.roadmap.body': "Phase the strategy into milestones with target dates. Click 'Add' to define your first phase.",
        'strategy.v2.empty.kpis.title': 'No KPI targets defined',
        'strategy.v2.empty.kpis.body': "Define the KPIs that measure strategy success. Use Annex F as a starting point. Click 'Add' to begin.",
        'strategy.v2.empty.review.title': 'No review entries yet',
        'strategy.v2.empty.review.body': 'Review entries are logged automatically when the strategy lifecycle changes. Manual entries can also be added.',
        'strategy.v2.btn.edit_selected': 'Edit Selected',
        'strategy.v2.hint.select_to_edit': 'Select a row to edit.',
        'strategy.v2.hint.select_candidate': 'Select a candidate to act.',
        'strategy.v2.candidate.details.heading_fmt': 'Candidate #{id}',
        'strategy.v2.candidate.details.rationale_label': 'Disposition rationale',
        'strategy.v2.candidate.details.linked_label': 'Linked',
        'strategy.v2.candidate.details.reviewed_label': 'Reviewed at',
        'strategy.v2.candidate.details.strategy_token': 'strategy',
        'strategy.v2.candidate.details.objective_token': 'objective',
        'strategy.v2.candidate.details.domain_token': 'domain',
        'governance.raci.dialog.roles_section': 'Role assignments',
        # my_work_page.py: tooltip/reason strings
        'my_work.reason.save_bookmark': 'Save this item in bookmarks.',
        'my_work.reason.remove_bookmark': 'Remove saved bookmark.',
        'my_work.reason.read_only_unavailable': 'Read-only access is unavailable for this row.',
        'my_work.reason.process_unavailable_fmt': 'Process #{id} is no longer available.',
        'my_work.reason.asset_unavailable_fmt': 'Asset #{id} is no longer available.',
        'my_work.reason.no_workflow_action': 'No workflow action for this row.',
        'my_work.reason.search_no_open': 'Search row has no open action.',
        'my_work.reason.read_only': 'Read-only access.',
        'my_work.reason.submit_draft': 'Submit draft into validation workflow.',
        'my_work.reason.approve_publish': 'Approve and publish validated item.',
        'my_work.reason.open_feedback': 'Open latest review feedback.',
        'my_work.reason.no_feedback': 'No pending feedback.',
        'my_work.reason.search_informational': 'Search history entry is informational.',
        'my_work.reason.summary_informational': 'Summary row is informational.',
        'my_work.reason.action_unavailable': 'Action unavailable.',
        'my_work.reason.select_item': 'Select an item to continue.',
        'my_work.restricted.process_prefix_fmt': '[Access denied] process #{id}',
        'my_work.restricted.asset_prefix_fmt': '[Access denied] asset #{id}',
        'my_work.type.process': 'Process',
        'my_work.type.adr': 'Decision Record',
        'my_work.type.ka': 'Knowledge Article',
        'my_work.type.summary': 'Summary',
        'my_work.type.search': 'Search',
        'my_work.selected_fmt': 'Selected {type} #{id}',
        # process_wizard_section.py: labels, buttons, errors
        'wizard.process.title': 'Process Wizard',
        'wizard.step.1': '1) Basics',
        'wizard.step.2': '2) Governance',
        'wizard.step.3': '3) Tasks',
        'wizard.step.4': '4) Quality checks',
        'wizard.step.5': '5) Review & confirm',
        'wizard.field.name': 'Process Name *',
        'wizard.field.description': 'Description/purpose *',
        'wizard.field.category': 'Process Category',
        'wizard.task.col.employee': 'Employee',
        'wizard.task.col.category': 'Category',
        'wizard.task.col.subtype': 'Subtype',
        'wizard.task.col.classification': 'Classification',
        'wizard.task.col.group': 'Group',
        'wizard.task.col.label': 'Label',
        'wizard.btn.add_task': 'Add Task',
        'wizard.btn.edit_task': 'Edit Task',
        'wizard.btn.remove': 'Remove',
        'wizard.btn.move_up': 'Move Up',
        'wizard.btn.move_down': 'Move Down',
        'wizard.btn.add_skeleton': 'Add Start/End skeleton',
        'wizard.btn.auto_number': 'Auto-number steps',
        'wizard.quality.tasks_count_fmt': 'Tasks count: {count}',
        'wizard.quality.start_present.yes': 'Start event present: Yes',
        'wizard.quality.start_present.no': 'Start event present: No (warning)',
        'wizard.quality.end_present.yes': 'End event present: Yes',
        'wizard.quality.end_present.no': 'End event present: No (warning)',
        'wizard.quality.handoffs_fmt': 'Predicted handoffs: {count}',
        'wizard.summary.name_fmt': 'Name: {name}',
        'wizard.summary.description_fmt': 'Description: {description}',
        'wizard.summary.classification_fmt': 'Classification / access: {classification} / {access_group}',
        'wizard.summary.owner_fmt': 'Owner / validator: {owner} / {validator}',
        'wizard.summary.institution_fmt': 'Institution / Department: {institution} / {department}',
        'wizard.summary.effective_fmt': 'Effective / review: {effective} / every {freq} month(s)',
        'wizard.summary.next_review_fmt': 'Next review date: {next_review}',
        'wizard.summary.tasks_count_fmt': 'Tasks count: {count}',
        'wizard.summary.start_end_fmt': 'Start/End present: {start}/{end}',
        'wizard.summary.handoffs_fmt': 'Handoffs count: {count}',
        'wizard.error.name_required': 'Process Name is required.',
        'wizard.error.description_required': 'Description/purpose is required.',
        'wizard.error.view_only': 'View-only. Ask Admin for edit access.',
        'wizard.error.canceled': 'Wizard canceled. No data saved.',
        'wizard.error.view_only_short': 'View-only. Ask Admin for edit.',
        'wizard.error.access_group_required': 'Access group is required for Confidential/Restricted.',
        'wizard.submit.access_group_required': 'Access group is required for Confidential/Restricted.',
        'wizard.submit.prereq_missing_fmt': 'Publish prerequisites: missing {fields}',
        'wizard.submit.requires_role': 'Requires Editor/Admin role and Draft status.',
        'wizard.submit.allowed': 'Allowed: wizard submit checks passed.',
        'wizard.status.under_review_locked': 'Under Review — locked',
        # Process page v2 — help popups (PART 1, 11, 12)
        'process.help.icon': '?',
        'process.help.dialog_title': 'Help',
        'process.help.close': 'Close',
        'process.help.owner.title': 'Owner',
        'process.help.owner.body': 'The person responsible for keeping this process accurate. They can edit drafts and respond to review requests.',
        'process.help.validator.title': 'Validator',
        'process.help.validator.body': 'The person who reviews and approves this process before it can be published. Different from Owner — Validator provides independent verification.',
        'process.help.effective_date.title': 'Effective Date',
        'process.help.effective_date.body': 'The date this process becomes officially active. Before this date, it is a draft. After this date, it is the official reference.',
        'process.help.review_frequency.title': 'Review Frequency',
        'process.help.review_frequency.body': "How often (in months) this process must be reviewed to ensure it remains accurate. After this period, it appears in 'Overdue Reviews' for the validator.",
        'process.help.classification.title': 'Classification',
        'process.help.classification.body': 'Information sensitivity level: Public (anyone), Internal (staff), Confidential (specific groups), Restricted (highest sensitivity).',
        'process.help.access_group.title': 'Access Group',
        'process.help.access_group.body': 'The defined group whose members can view this process. Required for Confidential and Restricted classifications.',
        'process.help.task.employee.title': 'Step Employee',
        'process.help.task.employee.body': 'The person responsible for performing this task in the process.',
        'process.help.task.category.title': 'Step Category',
        'process.help.task.category.body': 'The type of activity: Activity (manual work), System (automated), Decision (branching), etc.',
        'process.help.task.subtype.title': 'Step Subtype',
        'process.help.task.subtype.body': 'Whether this task is performed manually or by a system.',
        'process.help.task.classification.title': 'Step Classification',
        'process.help.task.classification.body': 'Sensitivity of work performed in this task — usually inherits from the process.',
        'process.help.lifecycle.title': 'Process Lifecycle',
        'process.help.lifecycle.body': (
            'A process moves through four states:\n\n'
            '1. Draft — Author is creating or editing. Editable by owner only.\n\n'
            '2. Under Review — Author has submitted for validation. Validator must approve or request changes. Not editable.\n\n'
            '3. Published — Officially active. Can be referenced and used. Not editable directly — create a new version to make changes.\n\n'
            '4. Retired — Archived for audit. Read-only. No longer the active reference.\n\n'
            "Periodic reviews: Published items must be reviewed every X months (set by Review Frequency). Overdue reviews appear in the validator's My Tasks."
        ),
        # Process v2 — Lifecycle indicator (PART 2)
        'process.v2.lifecycle.draft': 'Draft',
        'process.v2.lifecycle.under_review': 'Under Review',
        'process.v2.lifecycle.published': 'Published',
        'process.v2.lifecycle.retired': 'Retired',
        'process.v2.lifecycle.title': 'Lifecycle',
        # Process v2 — Next Step banner (PART 3)
        'process.v2.next_step.draft': "What's next? Add tasks below, fill required fields, then click 'Submit for Review' to send for validation.",
        'process.v2.next_step.under_review': 'This process is awaiting validation by {validator}. You cannot edit it during review.',
        'process.v2.next_step.under_review_no_validator': 'This process is awaiting validation. You cannot edit it during review.',
        'process.v2.next_step.published': "This process is officially active. To make changes, click 'Create New Version' to start a new draft.",
        'process.v2.next_step.retired': 'This process is archived. It cannot be edited but is preserved for audit purposes.',
        'process.v2.next_step.superseded': 'This version has been superseded by a newer one.',
        # Process v2 — Section sub-headers (PART 4)
        'process.v2.section.ownership': 'Ownership',
        'process.v2.section.schedule': 'Schedule',
        'process.v2.section.visibility': 'Visibility',
        'process.v2.section.process_steps': 'Process Steps',
        'process.v2.section.process_steps_subtitle': 'Each step is one action in the process. Steps run top to bottom.',
        # Process v2 — Designer / list (PART 5)
        'process.v2.filter.show_label': 'Show:',
        'process.v2.filter.option.all': 'All',
        'process.v2.filter.option.draft': 'Draft only',
        'process.v2.filter.option.under_review': 'Under Review only',
        'process.v2.filter.option.published': 'Published only',
        'process.v2.filter.option.retired': 'Retired only',
        'process.v2.empty.no_results': 'No processes match your filters. Try clearing the search or changing the status filter.',
        # Process v2 — Empty Tasks (PART 6)
        'process.v2.empty.no_tasks': "No tasks defined yet. Click 'Add Task' to define the first step of this process.",
        # Process v2 — Explain (PART 8)
        'process.v2.explain.heading': 'Why these buttons are disabled:',
        'process.v2.explain.editable.cannot_under_review': 'Cannot edit because the process is currently Under Review by {validator}.',
        'process.v2.explain.editable.cannot_published': 'Cannot edit because the process is Published. Click Create New Version to start a draft.',
        'process.v2.explain.editable.cannot_retired': 'Cannot edit because the process has been Retired.',
        'process.v2.explain.editable.cannot_role': 'Cannot edit because your current role does not allow it.',
        'process.v2.explain.editable.cannot_view': 'You do not have permission to edit this process. Request access to view its content.',
        'process.v2.explain.editable.ok': 'You can edit this process.',
        'process.v2.explain.publish.cannot_status': 'Cannot publish because the validator has not yet approved it.',
        'process.v2.explain.publish.cannot_role': 'Cannot publish because your role is not Reviewer or Admin.',
        'process.v2.explain.publish.cannot_fields': 'Cannot publish because required fields are missing: {fields}.',
        'process.v2.explain.publish.ok': 'This process is ready to be published.',
        # Process v2 — Restricted item (PART 10)
        'process.v2.restricted.title': 'Access Required',
        'process.v2.restricted.body': 'You need to be a member of the {group} access group to view its content.',
        'process.v2.restricted.body_no_group': 'Request access from your administrator to view its content.',
        'process.v2.restricted.request_button': 'Request Access',
        # Process v2 — Action button group labels (PART 9)
        'process.v2.actions.editor_label': 'Editor actions',
        'process.v2.actions.reviewer_label': 'Reviewer actions',
        'process.v2.actions.admin_label': 'Admin actions',
        # Process v2 — Governance History info card (PART 7)
        'process.v2.timeline.info_card.status': 'Status',
        'process.v2.timeline.info_card.owner': 'Owner',
        'process.v2.timeline.info_card.validator': 'Validator',
        'process.v2.timeline.info_card.last_updated': 'Last updated',
        'process.v2.timeline.info_card.next_review': 'Next review',
        'process.v2.timeline.info_card.no_owner': '— no owner —',
        'process.v2.timeline.info_card.no_validator': '— no validator —',
        'process.v2.timeline.info_card.no_date': '—',
        'process.v2.timeline.info_card.review_in_days': 'in {days} days',
        'process.v2.timeline.info_card.review_overdue': 'overdue by {days} days',
        'process.v2.timeline.info_card.review_today': 'today',
        # ── Knowledge Assets v2 (PARTS 1-14) ──────────────────────────────
        # Lifecycle indicator + help (PART 3)
        'knowledge_assets.v2.lifecycle.title': 'Lifecycle',
        'knowledge_assets.v2.lifecycle.draft': 'Draft',
        'knowledge_assets.v2.lifecycle.under_review': 'Under Review',
        'knowledge_assets.v2.lifecycle.published': 'Published',
        'knowledge_assets.v2.lifecycle.retired': 'Retired',
        'knowledge_assets.v2.lifecycle.help_title': 'Asset Lifecycle',
        'knowledge_assets.v2.lifecycle.help_body': (
            'Knowledge assets move through four states:\n\n'
            '1. Draft — Author is creating or editing. Editable by owner only.\n\n'
            '2. Under Review — Submitted for validation. Reviewer must approve or request changes. Not editable.\n\n'
            '3. Published — Officially active. Read-only — create a new version to make changes.\n\n'
            '4. Retired — Archived for audit. Read-only.'
        ),
        # Next-step banner (PART 4)
        'knowledge_assets.v2.next_step.draft': "Fill required fields, then click 'Submit for Review' when ready.",
        'knowledge_assets.v2.next_step.under_review': 'Awaiting validation by {validator}. You cannot edit during review.',
        'knowledge_assets.v2.next_step.under_review_no_validator': 'Awaiting validation. You cannot edit during review.',
        'knowledge_assets.v2.next_step.published': "This asset is officially active. Click 'Create New Version' to make changes.",
        'knowledge_assets.v2.next_step.retired': 'This asset is archived for audit. Read-only.',
        # Asset-type help popup (PART 2)
        'knowledge_assets.v2.types.help_title': 'Asset Types Explained',
        'knowledge_assets.v2.types.help_body': (
            '📖  Knowledge Article (KA) — General information articles.\n'
            '     Best for: tutorials, references, troubleshooting guides.\n\n'
            '🎯  Decision Record (ADR) — Documents an important choice and reasoning.\n'
            '     Best for: architecture decisions, policy changes, vendor selections.\n\n'
            '📋  Standard Procedure (SOP) — Step-by-step instructions.\n'
            '     Best for: routine tasks, compliance procedures.\n\n'
            '❓  FAQ — Common questions and answers.\n'
            '     Best for: quickly finding answers to recurring questions.\n\n'
            '✅  Checklist — Verification or compliance lists.\n'
            '     Best for: pre-flight checks, audit readiness, onboarding.\n\n'
            '💡  Lessons Learned (AAR) — After-action review insights.\n'
            '     Best for: post-incident learnings, project retrospectives.'
        ),
        # Detail panel tabs (PART 5)
        'knowledge_assets.v2.tab.content': 'Content',
        'knowledge_assets.v2.tab.metadata': 'Metadata',
        'knowledge_assets.v2.tab.governance': 'Governance',
        'knowledge_assets.v2.tab.history': 'History',
        'knowledge_assets.v2.tab.feedback': 'Feedback',
        # Consolidated prerequisites checklist (PART 6)
        'knowledge_assets.v2.prereq.heading': 'To publish this asset, you need:',
        'knowledge_assets.v2.prereq.ready': 'Publish prerequisites are met. You can publish this asset.',
        'knowledge_assets.v2.prereq.owner_ok': 'Owner assigned ({name})',
        'knowledge_assets.v2.prereq.validator_ok': 'Validator assigned ({name})',
        'knowledge_assets.v2.prereq.effective_date_ok': 'Effective Date set ({date})',
        'knowledge_assets.v2.prereq.owner_missing': 'Owner — click here to set',
        'knowledge_assets.v2.prereq.validator_missing': 'Validator — click here to set',
        'knowledge_assets.v2.prereq.effective_date_missing': 'Effective Date — click here to set',
        # Type-specific field help popups (PART 7)
        'knowledge_assets.v2.help.sop.purpose.title': 'Purpose',
        'knowledge_assets.v2.help.sop.purpose.body': 'Why this procedure exists and what it accomplishes.',
        'knowledge_assets.v2.help.sop.scope.title': 'Scope',
        'knowledge_assets.v2.help.sop.scope.body': "What this procedure covers and what it doesn't. Who should use it.",
        'knowledge_assets.v2.help.sop.responsibilities.title': 'Responsibilities',
        'knowledge_assets.v2.help.sop.responsibilities.body': 'Who is responsible for performing each step.',
        'knowledge_assets.v2.help.sop.procedure_steps.title': 'Procedure Steps',
        'knowledge_assets.v2.help.sop.procedure_steps.body': 'The numbered, sequential steps. Be specific and actionable.',
        'knowledge_assets.v2.help.sop.references.title': 'References',
        'knowledge_assets.v2.help.sop.references.body': 'Related documents, regulations, or resources.',
        'knowledge_assets.v2.help.adr.context.title': 'Context',
        'knowledge_assets.v2.help.adr.context.body': 'The situation that required a decision. Background information.',
        'knowledge_assets.v2.help.adr.decision.title': 'Decision',
        'knowledge_assets.v2.help.adr.decision.body': 'The choice that was made (in clear, declarative language).',
        'knowledge_assets.v2.help.adr.rationale.title': 'Rationale',
        'knowledge_assets.v2.help.adr.rationale.body': 'Why this option was chosen over alternatives.',
        'knowledge_assets.v2.help.adr.options.title': 'Options Considered',
        'knowledge_assets.v2.help.adr.options.body': "Other options that were evaluated and why they weren't chosen.",
        'knowledge_assets.v2.help.adr.consequences.title': 'Consequences',
        'knowledge_assets.v2.help.adr.consequences.body': 'Implications of this decision — both positive and negative.',
        'knowledge_assets.v2.help.ka.problem.title': 'Problem',
        'knowledge_assets.v2.help.ka.problem.body': 'What problem or question does this article address?',
        'knowledge_assets.v2.help.ka.symptoms.title': 'Symptoms',
        'knowledge_assets.v2.help.ka.symptoms.body': 'What does the user experience that brought them here?',
        'knowledge_assets.v2.help.ka.environment.title': 'Environment',
        'knowledge_assets.v2.help.ka.environment.body': 'What context or system does this apply to?',
        'knowledge_assets.v2.help.ka.root_cause.title': 'Root Cause',
        'knowledge_assets.v2.help.ka.root_cause.body': 'The underlying cause of the problem.',
        'knowledge_assets.v2.help.ka.resolution.title': 'Resolution Steps',
        'knowledge_assets.v2.help.ka.resolution.body': 'The actionable solution, step by step.',
        'knowledge_assets.v2.help.ka.verification.title': 'Verification',
        'knowledge_assets.v2.help.ka.verification.body': 'How to confirm the problem is solved.',
        'knowledge_assets.v2.help.faq.question.title': 'Question',
        'knowledge_assets.v2.help.faq.question.body': 'The question as a user would ask it.',
        'knowledge_assets.v2.help.faq.answer.title': 'Answer',
        'knowledge_assets.v2.help.faq.answer.body': 'Clear, concise answer.',
        'knowledge_assets.v2.help.checklist.items.title': 'Checklist Items',
        'knowledge_assets.v2.help.checklist.items.body': 'List of items to verify, in order. Each item should be a single check.',
        'knowledge_assets.v2.help.aar.event.title': 'Event Description',
        'knowledge_assets.v2.help.aar.event.body': 'What event or project is being reviewed.',
        'knowledge_assets.v2.help.aar.planned.title': 'What Was Planned',
        'knowledge_assets.v2.help.aar.planned.body': 'The original plan or expectation.',
        'knowledge_assets.v2.help.aar.happened.title': 'What Happened',
        'knowledge_assets.v2.help.aar.happened.body': 'What actually occurred, factually.',
        'knowledge_assets.v2.help.aar.lessons.title': 'Lessons Learned',
        'knowledge_assets.v2.help.aar.lessons.body': 'Key insights gained from the experience.',
        'knowledge_assets.v2.help.aar.recommendations.title': 'Recommendations',
        'knowledge_assets.v2.help.aar.recommendations.body': 'Specific actions to take going forward.',
        'knowledge_assets.v2.help.linked_process.title': 'Linked Process',
        'knowledge_assets.v2.help.linked_process.body': 'Linked processes — assets can reference processes they support, like a Daily Backup Procedure linked to the Backup Workflow.',
        # Create-flow dialog (PART 8)
        'knowledge_assets.v2.create.dialog_title': 'New Asset',
        'knowledge_assets.v2.create.heading': 'How would you like to create this asset?',
        'knowledge_assets.v2.create.quick_title': 'Quick New',
        'knowledge_assets.v2.create.quick_subtitle': '(for experienced users)',
        'knowledge_assets.v2.create.quick_body': 'Just pick a type and fill in fields directly.',
        'knowledge_assets.v2.create.wizard_title': 'Guided Wizard',
        'knowledge_assets.v2.create.wizard_subtitle': '(recommended for first-time users)',
        'knowledge_assets.v2.create.wizard_body': 'Step-by-step prompts walk you through each field with examples and explanations.',
        'knowledge_assets.v2.create.cancel': 'Cancel',
        'knowledge_assets.v2.create.use_wizard_link': 'Use guided wizard',
        # Filter presets + chip filters (PARTS 9, 12)
        'knowledge_assets.v2.preset.all': 'All assets',
        'knowledge_assets.v2.preset.my_drafts': 'My drafts',
        'knowledge_assets.v2.preset.published': 'Published only',
        'knowledge_assets.v2.preset.needs_review': 'Needs my review',
        'knowledge_assets.v2.preset.overdue': 'Overdue review',
        'knowledge_assets.v2.chip.all': 'All',
        'knowledge_assets.v2.chip.count': '{label} ({count})',
        'knowledge_assets.v2.advanced_filters.label': '{chev} Advanced filters',
        'knowledge_assets.v2.advanced_filters.with_count': '{chev} Advanced filters ({n})',
        # Restricted-overlay (PART 10)
        'knowledge_assets.v2.restricted.title': 'Access Required',
        'knowledge_assets.v2.restricted.body': 'Members of the {group} access group can view its content.',
        'knowledge_assets.v2.restricted.body_no_group': 'Request access from your administrator to view its content.',
        'knowledge_assets.v2.restricted.request_button': 'Request Access',
        # Linked-process indicator (PART 11)
        'knowledge_assets.v2.linked_process.row': '🔗 P{id}',
        'knowledge_assets.v2.linked_process.label': '🔗 Linked to: {name}',
        'knowledge_assets.v2.linked_process.none': 'No linked process.',
        'knowledge_assets.v2.linked_process.open': 'Open process',
        # Action-bar group labels (PART 13)
        'knowledge_assets.v2.actions.editor_label': 'Editor actions',
        'knowledge_assets.v2.actions.reviewer_label': 'Reviewer actions',
        'knowledge_assets.v2.actions.lifecycle_label': 'Lifecycle actions',
        'knowledge_assets.v2.actions.request_changes': 'Request Changes',
        'knowledge_assets.v2.actions.request_changes_prompt': 'Describe the changes the author should make:',
        # Feedback (PART 14)
        'knowledge_assets.v2.feedback.heading': 'Was this article helpful?',
        'knowledge_assets.v2.feedback.helpful': '👍 Yes',
        'knowledge_assets.v2.feedback.not_helpful': '👎 No',
        'knowledge_assets.v2.feedback.comment_label': 'Tell us why (optional):',
        'knowledge_assets.v2.feedback.submit': 'Submit',
        'knowledge_assets.v2.feedback.toast': 'Thanks for your feedback!',
        'knowledge_assets.v2.feedback.summary': '👍 {helpful}   👎 {not_helpful}',
        # Asset list / row labels (PART 1)
        'knowledge_assets.v2.col.type': 'Type',
        'knowledge_assets.v2.col.title': 'Title',
        'knowledge_assets.v2.col.status': 'Status',
        'knowledge_assets.v2.col.version': 'Version',
        'knowledge_assets.v2.col.updated': 'Updated',
        'knowledge_assets.v2.row.restricted_title': 'Access required',
        'knowledge_assets.v2.row.no_updated': '—',
        'knowledge_assets.v2.icon.help': '?',
        'knowledge_assets.v2.title_help_tooltip': 'Click to learn about each asset type.',
        # ── Wizard v2 (Capture & Process Wizard improvements) ─────────────────
        'wizard.v2.progress_caption': 'Step {current} of {total} — {pct}% complete',
        'wizard.v2.required_note': 'Fields marked with * are required',
        'wizard.v2.help.dialog_title': 'Help',
        'wizard.v2.tooltip.save_draft': 'Save your progress and close. You can resume from My Tasks.',
        'wizard.v2.tooltip.save_submit': 'Save and submit for review. Editors will not be able to edit during review.',
        'wizard.v2.tooltip.cancel': 'Discard all changes and close the wizard.',
        'wizard.v2.tooltip.back': 'Go back to the previous step.',
        'wizard.v2.tooltip.next': 'Go to the next step.',
        'wizard.v2.tooltip.next_disabled': 'Fill required fields to continue.',
        'wizard.v2.tooltip.next_last_step': 'You are on the last step. Use Save & Submit.',
        # Capture Wizard intro card
        'wizard.v2.capture.intro.line1': 'This wizard helps you create a knowledge asset in 6 steps.',
        'wizard.v2.capture.intro.line2': '⏱ Estimated time: 5-10 minutes',
        'wizard.v2.capture.intro.line3': '💾 You can save a draft and finish later anytime.',
        # Process Wizard intro card
        'wizard.v2.process.intro.line1': 'This wizard helps you define a business process in 5 steps.',
        'wizard.v2.process.intro.line2': '⏱ Estimated time: 10-15 minutes',
        'wizard.v2.process.intro.line3': '💾 You can save a draft and finish later anytime.',
        # Capture asset type cards (PART 3)
        'wizard.v2.capture.type.best_for_fmt': 'Best for: {examples}',
        'wizard.v2.capture.type.KA.name': 'Knowledge Article',
        'wizard.v2.capture.type.KA.desc': 'General informational content covering a topic in depth.',
        'wizard.v2.capture.type.KA.best_for': 'tutorials, references, troubleshooting guides',
        'wizard.v2.capture.type.ADR.name': 'Decision Record',
        'wizard.v2.capture.type.ADR.desc': 'Captures an important choice and the reasoning behind it.',
        'wizard.v2.capture.type.ADR.best_for': 'architecture decisions, vendor selection, policy changes',
        'wizard.v2.capture.type.SOP.name': 'Standard Procedure (SOP)',
        'wizard.v2.capture.type.SOP.desc': 'Step-by-step instructions for routine tasks.',
        'wizard.v2.capture.type.SOP.best_for': 'operational procedures, compliance workflows',
        'wizard.v2.capture.type.FAQ.name': 'FAQ — Frequently Asked Question',
        'wizard.v2.capture.type.FAQ.desc': 'Common question with its answer.',
        'wizard.v2.capture.type.FAQ.best_for': 'quick answers to recurring user questions',
        'wizard.v2.capture.type.CHECKLIST.name': 'Checklist / Procedure List',
        'wizard.v2.capture.type.CHECKLIST.desc': 'Verification or compliance list of items to confirm.',
        'wizard.v2.capture.type.CHECKLIST.best_for': 'pre-flight checks, audit readiness',
        'wizard.v2.capture.type.AAR.name': 'Lessons Learned (After-Action Review)',
        'wizard.v2.capture.type.AAR.desc': 'Insights captured after an event or project.',
        'wizard.v2.capture.type.AAR.best_for': 'post-incident reviews, project retrospectives',
        # Help popups (PART 4)
        'wizard.v2.help.capture.title': "Clear, descriptive title that summarizes the asset (avoid generic names like 'New Article')",
        'wizard.v2.help.capture.classification': 'Information sensitivity. Public (anyone), Internal (staff only), Confidential (specific groups), Restricted (highest security)',
        'wizard.v2.help.capture.owner': 'The person responsible for keeping this asset accurate and up to date',
        'wizard.v2.help.capture.validator': 'The person who must approve before this becomes published. Different from Owner.',
        'wizard.v2.help.process.name': "A clear, action-oriented name (e.g., 'Employee Onboarding', not 'New Process 1')",
        'wizard.v2.help.process.description': 'What this process accomplishes and why it exists. 2-3 sentences usually enough.',
        'wizard.v2.help.process.category': 'Functional area or domain. Examples: HR, Finance, IT, Operations, Compliance.',
        # Process Wizard step 1 field labels reused with help icon
        'wizard.v2.process.field.name': 'Process Name',
        'wizard.v2.process.field.description': 'Description/purpose',
        # Review (PART 8)
        'wizard.v2.review.intro': 'Review your entries below. Click Back to change a step.',
        'wizard.v2.review.yes': 'Yes',
        'wizard.v2.review.no': 'No',
        'wizard.v2.review.section.basics': 'Basics',
        'wizard.v2.review.section.classification': 'Classification & access',
        'wizard.v2.review.section.context': 'Linked context',
        'wizard.v2.review.section.governance': 'Governance',
        'wizard.v2.review.field.type': 'Type',
        'wizard.v2.review.field.title': 'Title',
        'wizard.v2.review.field.classification': 'Classification',
        'wizard.v2.review.field.access_group': 'Access group',
        'wizard.v2.review.field.tags': 'Tags',
        'wizard.v2.review.field.linked_process': 'Linked process',
        'wizard.v2.review.field.owner': 'Owner',
        'wizard.v2.review.field.validator': 'Validator',
        'wizard.v2.review.field.effective_date': 'Effective date',
        'wizard.v2.review.field.review_freq': 'Review frequency (months)',
        'wizard.v2.review.field.next_review': 'Next review',
        'wizard.v2.review.missing_fmt': '⚠ Missing publish prerequisites: {fields}',
        'wizard.v2.review.missing_none': '✓ All publish prerequisites met',
        'wizard.v2.review.submit_eligibility_fmt': 'Submit for review: {state} — {reason}',
        'wizard.v2.review.btn.save_draft': 'Save as Draft',
        'wizard.v2.review.btn.submit': 'Submit for Review',
        # Process review (PART 8)
        'wizard.v2.process.review.section.basics': 'Basics',
        'wizard.v2.process.review.section.classification': 'Classification & access',
        'wizard.v2.process.review.section.governance': 'Governance',
        'wizard.v2.process.review.section.tasks': 'Tasks & quality',
        'wizard.v2.process.review.field.name': 'Name',
        'wizard.v2.process.review.field.description': 'Description',
        'wizard.v2.process.review.field.category': 'Category',
        'wizard.v2.process.review.field.classification': 'Classification',
        'wizard.v2.process.review.field.access_group': 'Access group',
        'wizard.v2.process.review.field.owner': 'Owner',
        'wizard.v2.process.review.field.validator': 'Validator',
        'wizard.v2.process.review.field.institution': 'Institution',
        'wizard.v2.process.review.field.department': 'Department',
        'wizard.v2.process.review.field.effective_date': 'Effective date',
        'wizard.v2.process.review.field.review_freq': 'Review frequency (months)',
        'wizard.v2.process.review.field.next_review': 'Next review date',
        'wizard.v2.process.review.field.task_count': 'Tasks count',
        'wizard.v2.process.review.field.start_event': 'Start event present',
        'wizard.v2.process.review.field.end_event': 'End event present',
        'wizard.v2.process.review.field.handoffs': 'Predicted handoffs',
        'wizard.v2.process.review.warnings_title': 'Quality warnings:',
        # Leave-warning dialog (PART 9)
        'wizard.v2.leave.title': 'Unsaved changes',
        'wizard.v2.leave.message': 'You have unsaved changes. Are you sure you want to leave? Your work will be lost.',
        'wizard.v2.leave.btn.save': 'Save as Draft',
        'wizard.v2.leave.btn.discard': 'Discard and Leave',
        'wizard.v2.leave.btn.stay': 'Stay',
        # Visualizations v2 — page-level help, per-tab help, legends, filters,
        # exports and acting-as banner (Visualizations page improvements).
        'viz.v2.help.page.tooltip': 'About Visualizations',
        'viz.v2.help.page.title': 'About Visualizations',
        'viz.v2.help.page.body': (
            'Visualizations help you understand your knowledge ecosystem visually.\n\n'
            'The 6 view types each show a different angle:\n\n'
            '📊 Process Flow — Step-by-step diagram of one process\n'
            '🔄 Interactions — Who hands work to whom in a process\n'
            '🏛️ Institution — Connections within one institution\n'
            '🏢 Departments — Cross-department workflow patterns\n'
            '🗺️ System Map — Top-level view of all actors and their interactions\n'
            '📄 Process Consultation — Read-only view of process details\n'
            '📑 Asset Consultation — Read-only view of a knowledge asset\n\n'
            'Use these to spot bottlenecks, isolated teams, and opportunities for improvement.\n\n'
            'For audit and reports, use the Export button on each tab to save the diagram as an image.'
        ),
        'viz.v2.help.close': 'Close',
        'viz.v2.help.tab.process_flow.title': 'Process Flow Diagram',
        'viz.v2.help.tab.process_flow.body': (
            'Visualizes one process as a step-by-step diagram.\n\n'
            'Reading the diagram:\n'
            '- Boxes = tasks/activities\n'
            '- Arrows = sequence (which task follows which)\n'
            '- Decision diamonds = conditional branches\n'
            '- Labels show task names and assigned actors\n\n'
            'Use this to:\n'
            '- Train new team members on a process\n'
            '- Identify redundant or unclear steps\n'
            '- Communicate the process visually\n'
            '- Spot circular dependencies'
        ),
        'viz.v2.help.tab.interactions.title': 'Process Interactions Diagram',
        'viz.v2.help.tab.interactions.body': (
            'Shows the people involved in a process and how work flows between them.\n\n'
            'Reading the diagram:\n'
            '- Nodes = actors (people or roles)\n'
            '- Arrows = handoffs from one actor to another\n'
            '- Numbers = frequency of handoffs\n'
            '- Self-loops = consecutive tasks by the same person\n\n'
            'Use this to:\n'
            '- Identify communication bottlenecks\n'
            '- Spot single points of failure\n'
            '- See if processes use too many handoffs\n'
            '- Plan backup coverage'
        ),
        'viz.v2.help.tab.institution.title': 'Institution Map',
        'viz.v2.help.tab.institution.body': (
            "Shows how one institution's processes connect actors.\n\n"
            'Reading the diagram:\n'
            '- Nodes = actors within the selected institution\n'
            '- Arrows = work handoffs\n'
            '- Numbers = handoff frequency\n\n'
            'Below the map, you see the tasks for the focal actor.\n\n'
            'Use this to:\n'
            '- Understand cross-process coordination within an institution\n'
            '- Identify key actors\n'
            '- Plan institution-wide improvements'
        ),
        'viz.v2.help.tab.departments.title': 'Department Map',
        'viz.v2.help.tab.departments.body': (
            'Shows how departments interact through processes.\n\n'
            'Reading the diagram:\n'
            '- Nodes = departments\n'
            '- Arrows = handoffs between departments\n'
            '- Numbers = frequency of cross-department work\n'
            '- Self-loops = work within the department\n\n'
            'Use this to:\n'
            '- Identify cross-department dependencies\n'
            '- Spot coordination problems\n'
            '- Plan inter-department training\n'
            '- Justify new staffing or tools'
        ),
        'viz.v2.help.tab.system_map.title': 'System Overview',
        'viz.v2.help.tab.system_map.body': (
            'High-level view of all actors and their interactions across all processes.\n\n'
            'Reading the diagram:\n'
            '- Nodes = actors (people or roles)\n'
            '- Arrows = handoffs across all processes\n'
            '- Numbers = total frequency\n'
            '- Cluster patterns reveal team structure\n\n'
            'Use this to:\n'
            '- See the big picture\n'
            '- Identify isolated actors\n'
            '- Spot key network hubs\n'
            '- Plan organization-wide changes'
        ),
        'viz.v2.help.tab.process_read.title': 'Process Consultation View',
        'viz.v2.help.tab.process_read.body': (
            'Read-only consultation view of a process for review and reference.\n\n'
            'Includes:\n'
            '- Full process description\n'
            '- Embedded process flow diagram\n'
            '- Owner, validator, classification, and review schedule\n'
            '- Linked knowledge assets\n\n'
            'Use this to:\n'
            '- Review a process before applying it\n'
            '- Share with auditors or external reviewers\n'
            '- Print or export for offline reference\n\n'
            'Click Bookmark to save this view to your bookmarks.'
        ),
        'viz.v2.help.tab.knowledge_asset_read.title': 'Asset Consultation View',
        'viz.v2.help.tab.knowledge_asset_read.body': (
            'Read-only consultation view of a knowledge asset.\n\n'
            'Includes:\n'
            '- Full content (if documented)\n'
            '- Linked process context\n'
            '- Document info (owner, validator, classification, dates)\n\n'
            'Use this to:\n'
            '- Review the asset before using it\n'
            "- Verify it's current and approved\n"
            '- Share with auditors\n\n'
            'Click Bookmark to save this view to your bookmarks.'
        ),
        'viz.v2.legend.process_flow': (
            'Legend:\n'
            '⬜ Box = Task / activity\n'
            '➡ Arrow = Sequence\n'
            '◆ Diamond = Decision branch\n'
            '◯ Circle = Start / end event'
        ),
        'viz.v2.legend.interactions': (
            'Legend:\n'
            '⬤ Node = Actor (person or role)\n'
            '➡ Arrow = Handoff direction\n'
            '🔢 Number on arrow = Number of handoffs\n'
            '↻ Self-loop = Consecutive tasks by same actor'
        ),
        'viz.v2.legend.institution': (
            'Legend:\n'
            '⬤ Node = Actor in this institution\n'
            '➡ Arrow = Work handoff\n'
            '🔢 Number = Handoff frequency'
        ),
        'viz.v2.legend.departments': (
            'Legend:\n'
            '🟦 Node = Department\n'
            '➡ Arrow = Work handoff direction\n'
            '🔢 Number on arrow = Number of handoffs\n'
            '↻ Self-loop = Internal department work'
        ),
        'viz.v2.legend.system_map': (
            'Legend:\n'
            '⬤ Node = Actor (person or role)\n'
            '➡ Arrow = Handoff (any process)\n'
            '🔢 Number on arrow = Total frequency\n'
            'Clusters = Team structure'
        ),
        'viz.v2.btn.export_png': 'Export as PNG',
        'viz.v2.export.dialog_title': 'Export diagram as PNG',
        'viz.v2.export.no_image_title': 'Export',
        'viz.v2.export.no_image_body': 'No diagram is currently rendered. Click Load first, then try again.',
        'viz.v2.export.no_consultation_visual': 'Open a process first to export its visual diagram.',
        'viz.v2.export.success_title': 'Export complete',
        'viz.v2.export.success_body': 'Diagram saved to:\n{path}',
        'viz.v2.export.error_title': 'Export failed',
        'viz.v2.filter.label': 'Show:',
        'viz.v2.filter.all': 'All',
        'viz.v2.filter.public': 'Public only',
        'viz.v2.filter.internal': 'Internal only',
        'viz.v2.filter.confidential': 'Confidential only',
        'viz.v2.banner.acting_as_changed': 'Acting as changed{actor}. Refresh to update view.',
        'viz.v2.banner.refresh_now': 'Refresh now',
        'viz.v2.banner.dismiss': 'Dismiss',
        'viz.v2.actor.not_assigned': 'Not assigned',
        'viz.v2.actor.unknown_fmt': 'Unknown (id {actor_id})',
        'viz.v2.empty.suggested': "Try: '{first}' or '{second}'",
        'viz.v2.empty.process_flow.title': 'Select a process to begin',
        'viz.v2.empty.process_flow.subtitle': 'Choose from the dropdown above',
        'viz.v2.empty.interactions.title': 'Select a process to begin',
        'viz.v2.empty.interactions.subtitle': 'Choose from the dropdown above',
        'viz.v2.empty.institution.title': 'Select an institution to begin',
        'viz.v2.empty.institution.subtitle': 'Choose from the dropdown above',
        'viz.v2.empty.departments.title': 'Pick a department or use All Departments',
        'viz.v2.empty.departments.subtitle': 'Choose from the dropdown above',
        'viz.v2.empty.system_map.title': 'Click Load to render the system overview',
        'viz.v2.empty.system_map.subtitle': 'No selection needed',
        'viz.v2.empty.process_read.title': 'Select a process to begin',
        'viz.v2.empty.process_read.subtitle': 'Choose from the dropdown above',
        'viz.v2.empty.knowledge_asset_read.title': 'Select a knowledge asset to begin',
        'viz.v2.empty.knowledge_asset_read.subtitle': 'Choose from the dropdown above',
        'viz.v2.access_group_unknown': '(unknown)',
        'viz.v2.open_in_process_flow_btn': 'Open in Process Flow tab',
        'viz.v2.doc_info_type': 'Type',
        'viz.v2.doc_info_status': 'Status',
        'viz.v2.doc_info_version': 'Version',
        'viz.v2.doc_info_owner': 'Owner',
        'viz.v2.doc_info_validator': 'Validator',
        'viz.v2.doc_info_effective_date': 'Effective date',
        'viz.v2.doc_info_next_review': 'Next review date',
        'viz.v2.doc_info_classification': 'Classification',
        'viz.v2.doc_info_access_group': 'Access group',
        # Review & Approve v2 — page-level / per-tab help, action grouping, RACI legend,
        # and Decisions/Meetings/RACI action labels added by the gap-closure pass.
        'review_approve.v2.page_help_title': 'About Review & Approve',
        'review_approve.v2.page_help_body': (
            'This page is the governance hub for Knowledge Management. It brings together '
            'five workflows in one place:\n\n'
            '- Validation Queue — Review items submitted for publication. Decide whether to '
            'approve, request changes, or flag exceptions before items become published knowledge.\n\n'
            '- Review Calendar — Track post-publication periodic reviews. Published items have a '
            'Next Review Date; this calendar shows what is due, overdue, or upcoming so reviewers '
            'can keep content fresh.\n\n'
            '- Decisions — Record formal governance decisions made by the KM Committee or sponsors. '
            'Each decision has an owner, due date, and status, providing a traceable audit trail of '
            'how the framework is steered.\n\n'
            '- Meetings — Log governance meeting rhythms (weekly triage, monthly KPI review, '
            'quarterly maturity assessment). This is the operational heartbeat of the KM Committee.\n\n'
            '- RACI Responsibility Matrix — Define who is Responsible, Accountable, Consulted, and '
            'Informed for each KM activity. This is the canonical role definition for the framework.\n\n'
            'Together these five tabs implement the governance layer of the KM framework, in '
            'alignment with ISO 30401 leadership and ISO 9001 management responsibility requirements.'
        ),
        'review_approve.v2.help_close': 'Close',
        'review_approve.v2.tab_help.validation_queue.title': 'About the Validation Queue',
        'review_approve.v2.tab_help.validation_queue.body': (
            'The Validation Queue lists items that have been submitted for pre-publication review by '
            'the assigned Validator. This is where governance decisions about whether to publish are '
            'made.\n\n'
            'How items get here:\n'
            'An owner submits a draft Process or Knowledge Asset for review. The item moves to '
            "'Under Review' status and appears in the Validation Queue of its assigned Validator.\n\n"
            'Filters:\n'
            '- Type — Process or Knowledge Asset\n'
            '- Status — Under Review (default), Returned for Changes, etc.\n'
            '- Classification — Internal, Confidential, Restricted\n'
            '- Only items assigned to me — Hide items assigned to other validators\n'
            '- Age (days) — How long the item has been waiting. Items older than the SLA need '
            'attention.\n\n'
            'Actions:\n'
            '- Open — View full item details\n'
            '- Approve Publish — Move item to Published status\n'
            '- Request Changes — Send the item back to the owner with comments\n'
            '- Mark Reviewed (Periodic) — Confirm a periodic review without changing publication '
            'status\n\n'
            'Exports:\n'
            '- Export Queue Report — Snapshot of the current queue for offline review\n'
            '- Export Returned for Changes — Items sent back to owners\n'
            '- Export Stuck/Exception — Items past SLA or with workflow issues, used as evidence '
            'for governance review.\n\n'
            'The Validation Queue is the gate between draft work and published knowledge assets.'
        ),
        'review_approve.v2.tab_help.review_calendar.title': 'About the Review Calendar',
        'review_approve.v2.tab_help.review_calendar.body': (
            'The Review Calendar tracks post-publication periodic reviews. Every published item has '
            'a Next Review Date set when it was approved (typically 6 or 12 months out). This '
            'calendar shows you what is due.\n\n'
            'Two sections:\n'
            '- Overdue Reviews — Items past their Next Review Date. These are governance debt and '
            'must be reviewed promptly to keep the repository trustworthy.\n'
            '- Upcoming Reviews — Items due in the near future, sorted by date.\n\n'
            'Filters:\n'
            '- Range / From / To — Limit the calendar window\n'
            '- Type — Filter by Process or Knowledge Asset type\n'
            '- Status — Typically Published (the only items eligible for periodic review)\n'
            '- Only assigned to me — Hide reviews assigned to others\n\n'
            'Actions:\n'
            '- Open — View the item\n'
            '- Mark Reviewed — Confirm the periodic review is complete and reset the Next Review Date\n\n'
            'Why this matters:\n'
            'Periodic review is a core requirement of ISO 30401 and ISO 9001 — published knowledge '
            'must remain current and accurate. The Review Calendar is the operational tool that '
            'makes periodic review visible and trackable.'
        ),
        'review_approve.v2.tab_help.decisions.title': 'About Decisions',
        'review_approve.v2.tab_help.decisions.body': (
            'The Decisions log records formal governance decisions made by the KM Committee or '
            'sponsors. Each decision has an ID, date, summary, owner, due date, and status.\n\n'
            'When to record a decision:\n'
            '- A KM Committee meeting reaches a formal conclusion (e.g., '
            "'Approve KM Strategy 2026', 'Standardize asset templates')\n"
            '- A sponsor approves a policy change\n'
            '- An exception is granted\n'
            '- Any choice that should be traceable in an audit\n\n'
            'Status lifecycle:\n'
            '- Open — Decision recorded, action not yet started\n'
            '- In Progress — Owner is executing the decision\n'
            '- Closed — Decision implemented and verified\n\n'
            'Why this matters:\n'
            'This log provides the audit trail required by ISO 30401 (leadership) and ISO 9001 '
            '(management responsibility). It also feeds into the Reports & Evidence pack for '
            'periodic governance review.'
        ),
        'review_approve.v2.tab_help.meetings.title': 'About Meetings',
        'review_approve.v2.tab_help.meetings.body': (
            'The Meetings log records governance meeting rhythms. The framework defines three '
            'standard cadences:\n\n'
            '- Weekly — Quick triage: review queue, blockers, tactical decisions\n'
            '- Monthly — KPI review, capture progress, asset additions\n'
            '- Quarterly — Maturity assessment, strategy alignment, policy updates\n\n'
            'Each meeting entry captures:\n'
            '- Type (Weekly / Monthly / Quarterly)\n'
            '- Scheduled date and Held date (the gap reveals execution discipline)\n'
            '- Summary (key topics, decisions, action items)\n\n'
            'Why this matters:\n'
            'Governance discipline is measured by the regularity of meetings actually held — not '
            'just scheduled. Auditors and ISO 30401 assessors look for evidence that the KM '
            'Committee operates on a consistent rhythm. The Meetings log is that evidence.'
        ),
        'review_approve.v2.tab_help.raci.title': 'About the RACI Matrix',
        'review_approve.v2.tab_help.raci.body': (
            'The RACI Matrix defines who does what for each KM activity. It is the canonical role '
            'definition for the framework.\n\n'
            'What R/A/C/I mean:\n'
            '- R — Responsible: The person who does the work. Multiple people can be Responsible.\n'
            '- A — Accountable: The single person who owns the outcome and signs off. There must '
            'be exactly one Accountable per activity.\n'
            '- C — Consulted: Subject matter experts whose input is sought before the work is '
            'done. Two-way dialogue.\n'
            '- I — Informed: Stakeholders kept up to date on progress or decisions. One-way '
            'communication.\n\n'
            'How to read the matrix:\n'
            "Each row is a KM activity (e.g., 'Run knowledge audit'). Each column is a governance "
            'role (Sponsor, KM Lead, Process Owner, etc.). The cell tells you the role\'s '
            'involvement in that activity.\n\n'
            'Why this matters:\n'
            'RACI prevents the two most common governance failures: tasks that fall through the '
            'cracks (no R) and decisions that stall (no clear A). It is required evidence for ISO '
            '30401 leadership clauses and is referenced in Annex A of the framework.'
        ),
        'review_approve.v2.actions.item_actions_label': 'Item Actions:',
        'review_approve.v2.actions.exports_label': 'Exports:',
        'review_approve.v2.actions.open_decision': 'Open Decision',
        'review_approve.v2.actions.edit_decision': 'Edit Decision',
        'review_approve.v2.actions.close_decision': 'Close Decision',
        'review_approve.v2.actions.open_meeting': 'Open Meeting',
        'review_approve.v2.actions.edit_meeting': 'Edit Meeting',
        'review_approve.v2.actions.edit_activity': 'Edit Activity',
        'review_approve.v2.actions.remove_activity': 'Remove Activity',
        'review_approve.v2.hint.select_decision': 'Select a decision to act.',
        'review_approve.v2.hint.select_meeting': 'Select a meeting to act.',
        'review_approve.v2.raci.role_responsible': 'Responsible',
        'review_approve.v2.raci.role_accountable': 'Accountable',
        'review_approve.v2.raci.role_consulted': 'Consulted',
        'review_approve.v2.raci.role_informed': 'Informed',
        # Sharing & Culture v2 — page-level help and per-tab help popups.
        'sharing_culture.v2.help.close': 'Close',
        'sharing_culture.v2.help.page.title': 'About Sharing & Culture',
        'sharing_culture.v2.help.page.body': (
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
        ),
        'sharing_culture.v2.help.onboarding.title': 'About Onboarding',
        'sharing_culture.v2.help.onboarding.body': (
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
        'sharing_culture.v2.help.routines.title': 'About Contribution Routines',
        'sharing_culture.v2.help.routines.body': (
            'Contribution Routines are the recurring rhythms that turn knowledge sharing from an aspiration into an operational habit.\n\n'
            'Each routine has:\n'
            "- Title — The routine name (e.g., 'Quarterly After-Action Review', 'Weekly team Q&A', 'Monthly knowledge capture session')\n"
            '- Scope — Who participates (All, Department, specific Team)\n'
            '- Start / Due — When it began and when it is due to repeat or end\n'
            '- Status — Active / Paused / Completed\n'
            '- Participants — Number of people currently engaged\n\n'
            'Why this matters:\n'
            'Research on knowledge management consistently shows that routines beat one-off events. '
            'A scheduled weekly Q&A produces more shared knowledge than three ad-hoc workshops. '
            "Routines also create the SECI cycle's socialization moments where tacit knowledge becomes explicit.\n\n"
            'Tip: Start small with one or two routines, measure participation, then scale up.'
        ),
        'sharing_culture.v2.help.communities.title': 'About Communities',
        'sharing_culture.v2.help.communities.body': (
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
        'sharing_culture.v2.help.feedback.title': 'About Feedback / Improvement',
        'sharing_culture.v2.help.feedback.body': (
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
        'sharing_culture.v2.help.recognition.title': 'About Recognition',
        'sharing_culture.v2.help.recognition.body': (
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
            'Without recognition, contribution becomes invisible work that no one feels motivated to do.\n\n'
            "Tip: Issue recognition consistently — quarterly at minimum. A recognition log that is stale signals that contribution doesn't matter."
        ),
        # Sharing & Culture v2 — Feedback / Improvement tab columns, types, statuses, buttons, hints, empty state.
        'sharing_culture.v2.feedback.col_id': 'ID',
        'sharing_culture.v2.feedback.col_date': 'Date',
        'sharing_culture.v2.feedback.col_submitter': 'Submitter',
        'sharing_culture.v2.feedback.col_subject': 'Subject',
        'sharing_culture.v2.feedback.col_type': 'Type',
        'sharing_culture.v2.feedback.col_status': 'Status',
        'sharing_culture.v2.feedback.col_owner': 'Owner',
        'sharing_culture.v2.feedback.col_age': 'Age (days)',
        'sharing_culture.v2.feedback.type.bug': 'Bug',
        'sharing_culture.v2.feedback.type.suggestion': 'Suggestion',
        'sharing_culture.v2.feedback.type.question': 'Question',
        'sharing_culture.v2.feedback.type.compliment': 'Compliment',
        'sharing_culture.v2.feedback.status.open': 'Open',
        'sharing_culture.v2.feedback.status.in_progress': 'In Progress',
        'sharing_culture.v2.feedback.status.resolved': 'Resolved',
        'sharing_culture.v2.feedback.status.rejected': 'Rejected',
        'sharing_culture.v2.feedback.btn.open': 'Open Feedback',
        'sharing_culture.v2.feedback.btn.edit': 'Edit Feedback',
        'sharing_culture.v2.feedback.btn.mark_resolved': 'Mark Resolved',
        'sharing_culture.v2.feedback.btn.reject': 'Reject',
        'sharing_culture.v2.feedback.btn.submit_new': 'Submit New Feedback',
        'sharing_culture.v2.feedback.empty.title': 'No feedback yet',
        'sharing_culture.v2.feedback.empty.body': "Be the first to share feedback or an improvement idea. Click 'Submit New Feedback' to start.",
        'sharing_culture.v2.feedback.hint.select': 'Select a row to act.',
        'sharing_culture.v2.feedback.dialog.resolution_prompt': 'Enter resolution text:',
        'sharing_culture.v2.feedback.dialog.rejection_prompt': 'Enter rejection rationale:',
        'sharing_culture.v2.feedback.dialog.submit_title': 'Submit New Feedback',
        'sharing_culture.v2.feedback.field.subject': 'Subject',
        'sharing_culture.v2.feedback.field.description': 'Description',
        'sharing_culture.v2.feedback.field.type': 'Type',
        'sharing_culture.v2.feedback.error.subject_required': 'Subject is required.',
        'sharing_culture.v2.feedback.error.description_required': 'Description is required.',
        'sharing_culture.v2.feedback.error.resolution_required': 'Resolution text is required.',
        'sharing_culture.v2.feedback.error.rationale_required': 'Rejection rationale is required.',
        # Sharing & Culture v2 (CHUNK 2) — Onboarding metric cards row.
        'sharing_culture.v2.metric.onboarding.title': 'Onboarding',
        'sharing_culture.v2.metric.onboarding.secondary': 'completed',
        'sharing_culture.v2.metric.routines.title': 'Routines',
        'sharing_culture.v2.metric.routines.secondary': 'active',
        'sharing_culture.v2.metric.communities.title': 'Communities',
        'sharing_culture.v2.metric.communities.secondary': 'active',
        'sharing_culture.v2.metric.feedback.title': 'Feedback',
        'sharing_culture.v2.metric.feedback.secondary': 'open / resolved',
        'sharing_culture.v2.metric.improvement.title': 'Improvement',
        'sharing_culture.v2.metric.improvement.secondary': 'open / overdue',
        'sharing_culture.v2.metric.recognition.title': 'Recognition',
        'sharing_culture.v2.metric.recognition.secondary': 'entries',
        # Sharing & Culture v2 (CHUNK 2) — empty state title + body for data tabs.
        'sharing_culture.v2.empty.onboarding.title': 'No onboarding items defined',
        'sharing_culture.v2.empty.onboarding.body': "Onboarding checklists guide new staff through the KM system. Click 'Add onboarding item' to create the first item.",
        'sharing_culture.v2.empty.routines.title': 'No contribution routines yet',
        'sharing_culture.v2.empty.routines.body': "Routines turn knowledge sharing into a habit. Click 'Create routine' to schedule your first weekly Q&A, monthly capture session, or quarterly review.",
        'sharing_culture.v2.empty.communities.title': 'No communities yet',
        'sharing_culture.v2.empty.communities.body': "Communities of Practice are voluntary peer groups around a shared domain. Click 'Create community' to start the first one.",
        'sharing_culture.v2.empty.recognition.title': 'No recognition entries yet',
        'sharing_culture.v2.empty.recognition.body': "Recognize contributors to motivate continued sharing. Click 'Issue recognition' to log the first acknowledgment.",
        # Sharing & Culture v2 (CHUNK 2) — action buttons, hints, and confirmations.
        'sharing_culture.v2.btn.edit_selected': 'Edit Selected',
        'sharing_culture.v2.btn.delete_selected': 'Delete Selected',
        'sharing_culture.v2.btn.open_routine': 'Open Routine',
        'sharing_culture.v2.btn.edit_routine': 'Edit Routine',
        'sharing_culture.v2.btn.delete_routine': 'Delete Routine',
        'sharing_culture.v2.btn.add_participant': 'Add Participant',
        'sharing_culture.v2.btn.mark_status': 'Mark Status',
        'sharing_culture.v2.btn.open_community': 'Open Community',
        'sharing_culture.v2.btn.edit_community': 'Edit Community',
        'sharing_culture.v2.btn.leave_selected': 'Leave Selected',
        'sharing_culture.v2.btn.open_entry': 'Open Entry',
        'sharing_culture.v2.btn.edit_entry': 'Edit Entry',
        'sharing_culture.v2.btn.delete_entry': 'Delete Entry',
        'sharing_culture.v2.hint.select_row': 'Select a row to act.',
        'sharing_culture.v2.hint.select_routine': 'Select a routine to act.',
        'sharing_culture.v2.hint.select_community': 'Select a community to act.',
        'sharing_culture.v2.hint.select_entry': 'Select a recognition entry to act.',
        'sharing_culture.v2.confirm.delete_onboarding': 'Delete this onboarding item?',
        'sharing_culture.v2.confirm.delete_routine': 'Delete this routine?',
        'sharing_culture.v2.confirm.delete_entry': 'Delete this recognition entry?',
        # Sharing & Culture v2 (CHUNK 3) — localized status / scope / role / completed / empty values.
        'sharing_culture.v2.status.active': 'Active',
        'sharing_culture.v2.status.paused': 'Paused',
        'sharing_culture.v2.status.completed': 'Completed',
        'sharing_culture.v2.status.dormant': 'Dormant',
        'sharing_culture.v2.status.closed': 'Closed',
        'sharing_culture.v2.status.inactive': 'Inactive',
        'sharing_culture.v2.scope.all': 'All',
        'sharing_culture.v2.scope.department': 'Department',
        'sharing_culture.v2.scope.team': 'Team',
        'sharing_culture.v2.role.editor': 'Editor',
        'sharing_culture.v2.role.reviewer': 'Reviewer',
        'sharing_culture.v2.role.admin': 'Admin',
        'sharing_culture.v2.role.all': 'All',
        'sharing_culture.v2.completed.yes': 'Yes',
        'sharing_culture.v2.completed.no': 'No',
        'sharing_culture.v2.empty_value': '—',
        'sharing_culture.v2.tooltip.no_due_date': 'No due date set.',
        # Framework alignment footer notes (one per tab) — for journal article reviewers.
        'sharing_culture.v2.framework_note.onboarding': 'Framework alignment: ISO 30401 §7.2 (Competence) — onboarding ensures awareness and competence development for KM roles.',
        'sharing_culture.v2.framework_note.routines': 'Framework alignment: SECI socialization quadrant — routines institutionalize tacit-to-tacit knowledge sharing.',
        'sharing_culture.v2.framework_note.communities': 'Framework alignment: ISO 30401 §6.1 (Communities of Practice) — recommended KM mechanism for cross-boundary learning.',
        'sharing_culture.v2.framework_note.feedback': 'Framework alignment: ISO 30401 §10 (Improvement) and ISO 9001 §10.3 — continuous improvement loop for the KM system itself.',
        'sharing_culture.v2.framework_note.recognition': 'Framework alignment: EFQM People criterion — recognition reinforces engagement and sustains contribution.',
        # Administration v2 — page-level help
        'administration.v2.help.close': 'Close',
        'administration.v2.help.page.title': 'About Administration',
        'administration.v2.help.page.body': (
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
        ),
        # Administration v2 — Audit Log help
        'administration.v2.help.audit_log.title': 'About the Audit Log',
        'administration.v2.help.audit_log.body': (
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
        # Administration v2 — Settings help
        'administration.v2.help.settings.title': 'About Settings',
        'administration.v2.help.settings.body': (
            'The Settings Control Center configures how the platform looks and behaves. Five categories:\n\n'
            '- Theme & Color — Pick light or dark Mode, choose a Bootstrap base theme (flatly, darkly, etc.), '
            'set the Accent color, and toggle High contrast for accessibility. The Live Preview pane on the right '
            'shows changes before you Apply or Save.\n\n'
            '- Typography — Font family, size scale, and line height for the whole app.\n\n'
            '- Tables — Default row striping, gridline visibility, and column auto-sizing behavior across all '
            'treeview tables.\n\n'
            '- Layout — Page padding, sidebar default state (collapsed/expanded), and content max-width.\n\n'
            '- Advanced — Cache, telemetry, and developer toggles. Use with care.\n\n'
            'Action buttons:\n'
            '- Apply — Apply the current settings to the running app without saving (preview behavior in real screens)\n'
            '- Save — Persist the current settings as the new default\n'
            '- Reset to defaults — Revert all categories to factory defaults (with confirmation)\n'
            '- Revert — Discard unsaved changes since the last Save\n\n'
            "The 'Saved' indicator at bottom-right confirms when changes are persisted."
        ),
        # Administration v2 — Disposal help
        'administration.v2.help.disposal.title': 'About the Disposal Register',
        'administration.v2.help.disposal.body': (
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
        # Administration v2 — Security help
        'administration.v2.help.security.title': 'About Security',
        'administration.v2.help.security.body': (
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
        # Administration v2 — Employees help
        'administration.v2.help.employees.title': 'About Employees',
        'administration.v2.help.employees.body': (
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
        # Administration v2 — Notes column help
        'administration.v2.help.notes_column.title': 'About the Notes Column',
        'administration.v2.help.notes_column.body': (
            'The Notes column carries structured event details, often as JSON for machine-readable audit forensics.\n\n'
            'Common Notes patterns:\n'
            "- Disposal events: 'Disposed: <reason>' (plain text)\n"
            "- Status change events: '<from_status> → <to_status>' (plain text)\n"
            '- Item events: \'{"event_type": "<event>", "from_status": "<old>", "to_status": "<new>"}\' (JSON)\n'
            '- Promotion events: \'{"event_type": "Promotion Decision", ...}\' (JSON)\n\n'
            "Click 'View Details' on any row to see the full Notes payload formatted for readability — this is the "
            'recommended way to read complex JSON entries rather than scrolling the truncated table cell.'
        ),
        # Administration v2 — entity type display labels
        'administration.v2.entity.knowledge_asset': 'Knowledge Asset',
        'administration.v2.entity.process': 'Process',
        'administration.v2.entity.km_feedback_entry': 'Feedback Entry',
        'administration.v2.entity.km_feedback_promotion': 'Feedback Promotion',
        'administration.v2.entity.km_improvement_action': 'Improvement Action',
        'administration.v2.entity.km_recognition_entry': 'Recognition Entry',
        'administration.v2.entity.audit_assessment': 'Audit Assessment',
        'administration.v2.entity.risk_register': 'Risk Register',
        'administration.v2.entity.knowledge_map': 'Knowledge Map',
        'administration.v2.entity.strategy': 'Strategy',
        'administration.v2.entity.objective': 'Objective',
        'administration.v2.entity.priority_domain': 'Priority Domain',
        'administration.v2.entity.roadmap_milestone': 'Roadmap Milestone',
        'administration.v2.entity.kpi_target': 'KPI Target',
        'administration.v2.entity.decision': 'Decision',
        'administration.v2.entity.meeting': 'Meeting',
        'administration.v2.entity.onboarding_item': 'Onboarding Item',
        'administration.v2.entity.contribution_routine': 'Contribution Routine',
        'administration.v2.entity.community': 'Community',
        'administration.v2.entity.disposal_record': 'Disposal Record',
        'administration.v2.entity.access_log': 'Access Log',
        'administration.v2.entity.legal_handling': 'Legal Handling Decision',
        'administration.v2.entity.actor': 'Employee',
        # Administration v2 — misc
        'administration.v2.bootstrap_protection_banner': 'This is the system bootstrap account and cannot be modified.',
        'administration.v2.btn.copy_to_clipboard': 'Copy to clipboard',
        'administration.v2.view_details_title': 'Audit Log Entry Details',
        # Administration v2 chunk 2 — Disposal action bar + dialog
        'administration.v2.btn.new_disposal': 'New Disposal Entry',
        'administration.v2.btn.open_disposal': 'Open Disposal',
        'administration.v2.btn.edit_disposal': 'Edit Disposal',
        'administration.v2.confirm.edit_disposal': (
            'Editing a disposal record changes the audit trail. Continue?'
        ),
        'administration.v2.disposal.field.asset': 'Asset:',
        'administration.v2.disposal.field.approver': 'Approver:',
        'administration.v2.disposal.field.asset_id': 'Asset ID (linked)',
        'administration.v2.disposal.validation.asset_required': 'Pick an asset to dispose.',
        'administration.v2.disposal.validation.reason_required': 'Reason required.',
        'administration.v2.disposal.reason.replaced': 'Replaced by new SOP',
        'administration.v2.disposal.reason.inaccurate': 'Information no longer accurate',
        'administration.v2.disposal.reason.retired': 'Process retired',
        'administration.v2.disposal.reason.compliance': 'Compliance requirement',
        'administration.v2.disposal.reason.other': 'Other — specify',
        # Administration v2 chunk 2 — Legal handling action bar + close menu
        'administration.v2.btn.open_decision': 'Open Decision',
        'administration.v2.btn.edit_decision': 'Edit Decision',
        'administration.v2.btn.close_decision': 'Close',
        'administration.v2.confirm.edit_decision': (
            'Editing a legal handling decision changes the audit trail. Continue?'
        ),
        'administration.v2.legal.status.active': 'Active',
        'administration.v2.legal.status.superseded': 'Superseded',
        'administration.v2.legal.status.withdrawn': 'Withdrawn',
        'administration.v2.legal.field.status': 'Status',
        'administration.v2.legal.field.status_rationale': 'Status Rationale',
        'administration.v2.legal.close.dialog.title': 'Set Decision Status',
        'administration.v2.legal.close.dialog.prompt': 'Optional rationale (leave blank to skip):',
        # Administration v2 chunk 2 — Access Log range filter + pagination
        'administration.v2.access_log.range_label': 'Range:',
        'administration.v2.access_log.from': 'From:',
        'administration.v2.access_log.to': 'To:',
        'administration.v2.access_log.range.24h': 'Last 24 hours',
        'administration.v2.access_log.range.7d': 'Last 7 days',
        'administration.v2.access_log.range.30d': 'Last 30 days',
        'administration.v2.access_log.range.90d': 'Last 90 days',
        'administration.v2.access_log.range.custom': 'Custom',
        'administration.v2.btn.load_more': 'Load more',
        # Administration v2 chunk 2 — Access Groups (Employees tab)
        'administration.v2.access_groups.label': 'Access Groups',
        'administration.v2.access_groups.empty': 'No access groups defined yet.',
        'administration.v2.access_groups.tooltip.default': (
            'Grants additional read access to items tagged for this group.'
        ),
        'administration.v2.access_groups.help.title': 'About Access Groups',
        'administration.v2.access_groups.help.body': (
            "Access Groups grant additional permissions on specific classified content beyond the user's base Role.\n\n"
            'How effective permissions are computed:\n'
            'A user can access a classified item if EITHER:\n'
            '- Their Role includes the required permission, OR\n'
            '- They are a member of an Access Group that includes that permission\n\n'
            'Example:\n'
            "A user with Role 'Viewer' (read-only on non-classified content) who is added to the 'HR Confidential' "
            'access group gains read access to HR Confidential items — without becoming an Editor or Admin.\n\n'
            'Tips:\n'
            '- Use Access Groups for content-specific permissions, not role-wide changes\n'
            '- Audit Access Group membership periodically — add it to your governance review meeting agenda\n'
            '- Removing a user from an Access Group is immediate; their access is revoked at the next page load\n'
            "- The 'access_groups' table is configured by Admins via the database or a separate Admin sub-page (not yet implemented in this version)"
        ),
        # Administration v2 chunk 2 — Roles help (Employees tab)
        'administration.v2.roles.help.title': 'About Roles',
        'administration.v2.roles.help.body': (
            'The Role field assigns a base permission set to the employee. Four roles exist:\n\n'
            '- Viewer — Read-only access to non-classified Knowledge Assets, Processes, and dashboards. '
            'Cannot create, edit, or comment.\n\n'
            '- Editor — Can create Drafts of Processes and Knowledge Assets, edit own drafts, submit for review. '
            'Can comment and submit feedback.\n\n'
            '- Reviewer — All Editor permissions, plus the ability to validate items in their Validation Queue '
            '(Approve Publish / Request Changes). Reviewer is typically assigned per-item via the Validator '
            'field, not via Role alone.\n\n'
            '- Admin — Full system access including all governance pages, the Administration page, the ability to '
            'manage other employees, and override capabilities.\n\n'
            'Roles are additive with Access Groups — see the Access Groups help for the full RBAC model.'
        ),
        'administration.v2.role.viewer': 'Viewer',
        'administration.v2.role.editor': 'Editor',
        'administration.v2.role.reviewer': 'Reviewer',
        'administration.v2.role.admin': 'Admin',
        # Administration v2 chunk 2 — empty states
        'administration.v2.empty.audit_log.title': 'No audit log entries match your filters',
        'administration.v2.empty.audit_log.body': (
            'Try widening the time range, clearing filters, or searching different keywords.'
        ),
        'administration.v2.empty.disposal.title': 'No disposals recorded yet',
        'administration.v2.empty.disposal.body': (
            'Disposals are recorded when an outdated or replaced asset is formally retired. '
            "Click 'New Disposal Entry' to record one."
        ),
        'administration.v2.empty.access_log.title': 'No access events match your filters',
        'administration.v2.empty.access_log.body': (
            'Try a wider time range or clear the Actor and Classification filters.'
        ),
        'administration.v2.empty.legal.title': 'No legal handling decisions recorded',
        'administration.v2.empty.legal.body': (
            'Decisions are recorded when a legal request prompts a formal disclosure determination. '
            "Click 'New Entry' to log one."
        ),
        'administration.v2.empty.employees.title': 'No employees found',
        'administration.v2.empty.employees.body': (
            'This is unusual — the Initial Admin account should always be present. '
            'Run scripts/seed_demo_data_full.py --reset to restore the bootstrap.'
        ),
        # Administration v2 chunk 2 — framework alignment footers
        'administration.v2.framework_note.audit_log': (
            'Framework alignment: ISO 27001 §A.12.4 (Logging and monitoring); '
            'ISO 30401 §9.1 (monitoring, measurement, analysis, evaluation). '
            'Retention: 5 years for events on Confidential/Restricted classified assets; '
            '1 year otherwise (Annex E §3).'
        ),
        'administration.v2.framework_note.settings': (
            'Framework alignment: ISO 27001 §A.12.4 (Event logging) '
            '— Settings changes are recorded in the Audit Log; '
            'ISO 9001 §7.5.3 (Control of documented information). '
            'Use the Live Preview to verify changes before saving.'
        ),
        'administration.v2.framework_note.disposal': (
            'Framework alignment: Annex D §4 (Retention and Disposal); '
            'ISO 9001 §7.5.3 (Control of documented information). '
            'Every disposal must have a recorded approver and reason.'
        ),
        'administration.v2.framework_note.security': (
            'Framework alignment: ISO 27001 §A.9 (Access control), §A.12.4 (Logging); '
            'ISO 30401 §7.5 (documented information control); '
            'Annex E §5 (Privacy and Legal).'
        ),
        'administration.v2.framework_note.employees': (
            'Framework alignment: ISO 30401 §7.1 (Resources), §7.2 (Competence); '
            'ISO 27001 §A.9.2 (User access management). '
            'Role + Access Group together implement the RBAC model defined in Annex A §2.'
        ),
        # Administration v2 chunk 2 — common hints
        'administration.v2.hint.select_to_act': 'Select a row to act.',
        'administration.v2.hint.select_decision': 'Select a decision to act.',
        # Administration v2 — Settings polish (per-category help popups)
        # PART 6: friendly labels with technical names in parens for searchability.
        'administration.v2.settings.help.theme.title': 'About Look & Feel',
        'administration.v2.settings.help.theme.body': (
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
            'Pick a preset that matches your environment. The Live Preview on the right shows the chosen preset '
            'in action.\n\n'
            'Highlight color (technical name: Accent):\n'
            'The highlight color is used for primary actions (Save buttons, active tabs, status badges). Pick a '
            "color that contrasts well against the chosen background and aligns with your organization's "
            "identity. Use the preset palette or click Custom... to pick any color.\n\n"
            'Stronger contrast for accessibility (technical name: High contrast):\n'
            'A dedicated accessibility mode that boosts text contrast, thickens borders, and increases focus-ring '
            'visibility. Recommended for users with low vision or in glare-prone environments. Affects the whole '
            'app, not just this page.'
        ),
        'administration.v2.settings.help.typography.title': 'About Text',
        'administration.v2.settings.help.typography.body': (
            'Text controls the fonts and sizing for the entire app.\n\n'
            'Font (technical name: Font family):\n'
            "The base font used for all text. Default 'Segoe UI' on Windows. Other common choices: Inter, Roboto, "
            'Helvetica. Stick to system fonts for fastest rendering.\n\n'
            'Text size (technical name: Base font size):\n'
            'The size used for body text and form labels. Range: 9–16 pixels. Recommended: 11–13 pixels for '
            'desktop displays. Larger sizes help readability on high-resolution screens; smaller sizes pack more '
            'information.\n\n'
            'Heading size (technical name: Heading scale):\n'
            'How much bigger headings are than regular text. Three options:\n'
            '- Subtle (1.10) — Headings only slightly bigger; flat hierarchy\n'
            '- Standard (1.15) — Balanced default\n'
            '- Bold (1.30) — Strong visual hierarchy for long documents\n\n'
            'Code & data font (technical name: Monospace font):\n'
            "Used for technical content like the Audit Log details. Default 'Consolas'. Other choices: "
            'Cascadia Code, Fira Code, Source Code Pro.'
        ),
        'administration.v2.settings.help.tables.title': 'About Lists & Tables',
        'administration.v2.settings.help.tables.body': (
            'Lists & Tables control the appearance and density of all data tables across the app — '
            'Validation Queue, Knowledge Assets list, Audit Log, every tab with a table.\n\n'
            'Row text size (technical name: Table font size):\n'
            'The size of text in table rows. Range: 9–14 pixels. Smaller values let you see more rows at once; '
            'larger values are easier to read.\n\n'
            'Column heading size (technical name: Header font size):\n'
            'The size of column heading text. Usually 1–2 pixels larger than the row text for visual hierarchy.\n\n'
            'Row spacing (technical name: Row height):\n'
            'The vertical space per row. Range: 18–36 pixels. Taller rows are easier to click and read; shorter '
            'rows show more data at once.\n\n'
            'Stripe rows for easier reading (technical name: Alternate row shading):\n'
            'When enabled, every other row has a subtle background tint, making it easier to scan across wide '
            'tables. Recommended on for tables with many columns.\n\n'
            'Show cell borders (technical name: Gridlines):\n'
            'When enabled, horizontal and vertical lines separate every cell. Useful for very dense data; can '
            'feel cluttered for simpler tables. Recommended off for typical use.'
        ),
        'administration.v2.settings.help.layout.title': 'About Window & Sidebar',
        'administration.v2.settings.help.layout.body': (
            'Window & Sidebar controls the page structure: sidebar width, sidebar label visibility, and session '
            'restore behavior.\n\n'
            'Sidebar width:\n'
            'The width of the left navigation sidebar in pixels. Range: 180–320 pixels. Wider sidebars show '
            'longer page names; narrower sidebars give more space to page content.\n\n'
            'Hide sidebar labels (icons only) (technical name: Compact sidebar):\n'
            'When enabled, only icons are shown in the sidebar (no text labels). Hover reveals the page name. '
            'Saves significant horizontal space on smaller screens.\n\n'
            'Reopen the last page when I start the app (technical name: Restore last page on startup):\n'
            'When enabled, the app reopens on the same page you were on when you closed it. Disable to always '
            'start on the Dashboard.\n\n'
            'Remember window size and position (technical name: Restore last window size/position):\n'
            'When enabled, the app remembers its window dimensions and screen position between sessions. '
            'Disable to use system defaults each launch.'
        ),
        'administration.v2.settings.help.advanced.title': 'About Language & Spacing',
        'administration.v2.settings.help.advanced.body': (
            'Language & Spacing controls language, spacing density, button size, and icon size.\n\n'
            'Language (technical name: UI Language):\n'
            'The language used for navigation, labels, popups, and all UI text. Currently English and French are '
            'fully supported. Switching languages takes effect immediately for static text; some dynamic content '
            'may require restarting the app.\n\n'
            'Spacing (technical name: Density):\n'
            'The vertical space between elements (form fields, list items, sub-sections).\n'
            '- Tight — Tight spacing; fits more content on screen\n'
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
            'Use Tight + Small if you have a small screen or want maximum information density. Use Spacious + '
            'Large for accessibility or presentation contexts.'
        ),
        # Administration v2 — Settings polish (units, scale anchors, options)
        'administration.v2.settings.unit.px': 'px',
        'administration.v2.settings.scale.density': 'Compact ← Normal → Comfortable',
        'administration.v2.settings.scale.button_size': 'Small ← Normal → Large',
        'administration.v2.settings.scale.icon_scale': 'Small ← Normal → Large',
        'administration.v2.settings.option.compact': 'Compact',
        'administration.v2.settings.option.normal': 'Normal',
        'administration.v2.settings.option.comfortable': 'Comfortable',
        'administration.v2.settings.option.small': 'Small',
        'administration.v2.settings.option.large': 'Large',
        # Administration v2 — Settings polish (action bar, indicators)
        'administration.v2.settings.btn.reset_category': 'Reset Category',
        'administration.v2.settings.btn.reset_all': 'Reset All Categories',
        'administration.v2.settings.confirm.reset_all': (
            'Reset all 5 settings categories to defaults? This cannot be undone.'
        ),
        'administration.v2.settings.indicator.saved': 'Saved',
        'administration.v2.settings.indicator.unsaved': 'Unsaved changes',
        # Administration v2 — Settings polish (search box)
        'administration.v2.settings.search.placeholder': 'Search settings...',
        'administration.v2.settings.search.found_in': 'Found in: {category} ({field})',
        # Administration v2.settings — friendly category names (PART 1)
        'administration.v2.settings.category.look_and_feel': 'Look & Feel',
        'administration.v2.settings.category.text': 'Text',
        'administration.v2.settings.category.lists_tables': 'Lists & Tables',
        'administration.v2.settings.category.window_sidebar': 'Window & Sidebar',
        'administration.v2.settings.category.language_spacing': 'Language & Spacing',
        # Administration v2.settings — friendly field labels (PART 1)
        'administration.v2.settings.field.background': 'Background',
        'administration.v2.settings.field.style_preset': 'Style preset',
        'administration.v2.settings.field.style_preset_sub': 'Pre-designed color palettes for the whole app',
        'administration.v2.settings.field.highlight_color': 'Highlight color',
        'administration.v2.settings.field.stronger_contrast': 'Stronger contrast for accessibility',
        'administration.v2.settings.field.stronger_contrast_sub': 'Boost text and border visibility for users with low vision',
        'administration.v2.settings.field.font': 'Font',
        'administration.v2.settings.field.text_size': 'Text size',
        'administration.v2.settings.field.heading_size': 'Heading size',
        'administration.v2.settings.field.code_font': 'Code & data font',
        'administration.v2.settings.field.code_font_sub': 'Used for technical content like the Audit Log details',
        'administration.v2.settings.field.row_text_size': 'Row text size',
        'administration.v2.settings.field.column_heading_size': 'Column heading size',
        'administration.v2.settings.field.row_spacing': 'Row spacing',
        'administration.v2.settings.field.stripe_rows': 'Stripe rows for easier reading',
        'administration.v2.settings.field.show_borders': 'Show cell borders',
        'administration.v2.settings.field.hide_sidebar_labels': 'Hide sidebar labels (icons only)',
        'administration.v2.settings.field.reopen_last_page': 'Reopen the last page when I start the app',
        'administration.v2.settings.field.remember_window': 'Remember window size and position',
        'administration.v2.settings.field.language': 'Language',
        'administration.v2.settings.field.spacing': 'Spacing',
        'administration.v2.settings.field.button_size': 'Button size',
        'administration.v2.settings.field.icon_size': 'Icon size',
        # Administration v2.settings — spacing/size option values (PART 1)
        'administration.v2.settings.option.tight': 'Tight',
        'administration.v2.settings.option.standard': 'Standard',
        'administration.v2.settings.option.spacious': 'Spacious',
        'administration.v2.settings.option.subtle': 'Subtle',
        'administration.v2.settings.option.bold': 'Bold',
        # Administration v2.settings — Show advanced names toggle
        'administration.v2.settings.show_advanced_names': 'Show advanced names',
        # Administration v2.settings — inline ⓘ help popups (PART 3)
        'administration.v2.settings.inline_help.style_preset.title': 'About style presets',
        'administration.v2.settings.inline_help.style_preset.body': (
            "A style preset is a pre-designed color palette for the whole app — backgrounds, "
            "buttons, headers, and borders all coordinated. Pick one based on your environment: "
            "'Flatly' is a clean light style, 'Darkly' is a modern dark style, 'Cosmo' is bright "
            "and high-contrast. Hover over each option in the Live Preview to see how it looks."
        ),
        'administration.v2.settings.inline_help.highlight_color.title': 'About highlight color',
        'administration.v2.settings.inline_help.highlight_color.body': (
            "The highlight color is used for primary actions — the Save button, active tabs, "
            "status badges. Pick a color that contrasts well with your chosen background and "
            "reflects your organization's identity."
        ),
        'administration.v2.settings.inline_help.stronger_contrast.title': 'About stronger contrast',
        'administration.v2.settings.inline_help.stronger_contrast.body': (
            "Stronger contrast boosts text visibility, thickens borders, and increases focus "
            "indicators. It is recommended for users with low vision or in glare-prone environments. "
            "It does not change colors, only their intensity."
        ),
        'administration.v2.settings.inline_help.heading_size.title': 'About heading size',
        'administration.v2.settings.inline_help.heading_size.body': (
            "Heading size controls how much bigger headings are compared to regular text. 'Subtle' "
            "makes headings only slightly bigger; 'Bold' makes them much bigger. Choose 'Bold' for "
            "stronger visual hierarchy in long documents."
        ),
        'administration.v2.settings.inline_help.spacing.title': 'About spacing',
        'administration.v2.settings.inline_help.spacing.body': (
            "Spacing controls the gaps between elements like form fields and buttons. 'Tight' fits "
            "more on screen; 'Spacious' is easier on the eyes during long sessions."
        ),
        # Administration v2.settings — color picker labels (PART 2)
        'administration.v2.settings.color_picker.preset_label': 'Preset colors',
        'administration.v2.settings.color_picker.custom': 'Custom...',
        'administration.v2.settings.color_picker.current': 'Current:',
        # Administration v2.settings — live preview labels (PART 4)
        'administration.v2.settings.preview.sidebar_width_label': 'Sidebar width: {n} px',
        'administration.v2.settings.preview.reduced_note': '(reduced for preview)',
        'administration.v2.settings.preview.spacing_row': 'Spacing: {value}',
        'administration.v2.settings.preview.button_size_row': 'Button size: {value}',
        'administration.v2.settings.preview.icon_size_row': 'Icon size: {value}',
    },
    'fr': {
        'app.title': 'ProcessKMS',
        'auth.signin': 'Connexion',
        'auth.password': 'Mots de passe',
        'auth.logout': 'Déconnexion',
        'auth.enter': 'Saisissez le mot de passe de {name}.',
        'auth.denied': 'Échec de la connexion. Après cinq échecs, attendez une minute. Si ce compte n’a pas de mot de passe, contactez un administrateur.',
        'auth.new': 'Créez un mot de passe d’au moins {length} caractères pour {name}.',
        'auth.confirm': 'Confirmez le mot de passe.',
        'auth.mismatch': 'Les deux saisies ne correspondent pas.',
        'auth.no_admin': 'Aucun administrateur disponible. Contactez le responsable du poste.',
        'auth.length': 'Utilisez au moins {length} caractères.',
        'auth.saved': 'Mot de passe enregistré pour {name}.',
        'auth.duplicate': 'Ce nom est déjà utilisé. Sélectionnez le compte existant pour le modifier.',
        'auth.protect': 'Vous ne pouvez pas supprimer ou rétrograder votre compte administrateur actif.',
        'access.mask.process': '[Accès refusé] Processus n° {id}',
        'access.mask.asset': '[Accès refusé] Fiche n° {id}',
        'model.ka.dialog.successor_exists': 'Cette fiche a déjà une version suivante. Ouvrez cette version pour continuer.',
        'model.ka.dialog.version_conflict': 'La publication est impossible car la version précédente n’est plus en vigueur.',
        'model.ka.dialog.linked_impact': 'Terminez l’analyse d’impact associée avant de supprimer cette fiche.',
        'governance.option.public': 'Public',
        'governance.option.none': 'Aucun',
        'governance.option.asset': 'Actif',
        'governance.reason.status': 'Le statut actuel est « {status} ».',
        'governance.reason.role': 'Votre rôle ne permet pas cette action.',
        'governance.reason.assignment': 'Cette action est réservée au relecteur désigné.',
        'governance.reason.metadata': 'Renseignez le propriétaire, le relecteur et la date d’effet avant la publication.',
        'governance.reason.group': 'Vous devez appartenir au groupe d’accès requis.',
        'governance.reason.owner': 'Seul l’éditeur propriétaire ou un administrateur peut effectuer cette action.',
        'governance.reason.retire': 'Seul un administrateur peut retirer cet élément.',
        'governance.periodic.assigned': 'Relecteur périodique désigné : {name}. {reason}',
        'governance.periodic.entity_not_found': 'Impossible de charger l’élément sélectionné.',
        'governance.periodic.not_visible_to_actor': 'Vous ne pouvez pas consulter cet élément.',
        'governance.periodic.status_not_published': 'Seul un élément publié peut être marqué comme revu.',
        'governance.periodic.next_review_date_missing': 'Renseignez la prochaine date de revue.',
        'governance.periodic.assigned_validator_missing': 'Désignez un relecteur périodique.',
        'governance.periodic.viewer_cannot_mark_reviewed': 'Un lecteur ne peut pas marquer un élément comme revu.',
        'governance.periodic.admin_override': 'L’administrateur peut effectuer cette action.',
        'governance.periodic.assigned_validator_is_different_actor': 'Vous n’êtes pas le relecteur désigné pour cet élément.',
        'governance.periodic.role_not_allowed_for_mark_reviewed': 'Votre rôle ne permet pas de marquer cet élément comme revu.',
        'governance.periodic.assigned_validator_match': 'Vous êtes le relecteur périodique désigné.',
        'governance.option.process': 'Processus',
        'governance.option.all': 'Tous',
        'governance.option.internal': 'Interne',
        'governance.option.confidential': 'Confidentiel',
        'governance.option.restricted': 'Restreint',
        'governance.option.this_week': 'Cette semaine',
        'governance.option.next_30_days': '30 prochains jours',
        'governance.option.this_month': 'Ce mois',
        'governance.option.custom': 'Personnalisé',
        'topbar.acting_as': 'Utilisateur actif :',
        'topbar.role': 'Rôle',
        'topbar.role_only_fmt': 'Rôle : {role}',
        'topbar.nav_denied': "Cet espace n'est pas accessible pour le rôle actuel.",
        'my_work.page.title': 'Mes tâches',
        'my_work.page.subtitle': 'Votre file de travail personnelle. Consultez vos brouillons, revues, favoris et activité récente.',
        'search.page.title': 'Recherche',
        'search.page.subtitle': 'Recherchez des processus et actifs de connaissance par mot-clé.',
        'deployment.page.title': 'Déploiement',
        'deployment.page.subtitle': 'Suivez la progression de votre déploiement par phases et évaluez la maturité organisationnelle.',
        'nav.home': 'Accueil',
        'nav.framework': 'Cadre KM',
        'nav.user_guide': "Guide d'utilisation",
        'nav.knowledge_audit': 'Audit des connaissances',
        'nav.my_work': 'Mon travail',
        'nav.model': 'Modèle',
        'nav.visualize': 'Visualisations',
        'nav.insights': 'Analyse',
        'nav.strategy': 'Stratégie KM',
        'nav.sharing': 'Partage et culture',
        'nav.deployment': 'Déploiement',
        'nav.search': 'Recherche',
        'nav.governance': 'Gouvernance',
        'nav.admin': 'Administration',
        'nav.my_tasks': 'Mes tâches',
        'nav.processes': 'Processus',
        'nav.knowledge_assets': 'Actifs de connaissance',
        'nav.capture_wizard': 'Assistant de capture',
        'nav.process_wizard': 'Assistant processus',
        'nav.dashboard': 'Tableau de bord',
        'nav.framework_health': 'Santé du cadre',
        'nav.reports': 'Rapports',
        'nav.review_approve': 'Revue et approbation',
        'nav.administration': 'Administration',
        'nav.section.work': 'TRAVAIL',
        'nav.section.create': 'CRÉER',
        'nav.section.monitor': 'SUIVRE',
        'nav.section.govern': 'GOUVERNER',
        'nav.section.admin': 'ADMINISTRATION',
        'admin.tab.audit_log': "Journal d'audit",
        'admin.tab.settings': 'Paramètres',
        'admin.tab.disposal_register': "Registre d'élimination",
        'admin.tab.security': 'Sécurité',
        'admin.tab.employees': 'Employés',
        'settings.advanced.language_section': "Langue de l’interface",
        'settings.advanced.language_label': "Langue de l’interface",
        'settings.advanced.language_help': "Choisissez la langue d’interface utilisée pour la navigation et les libellés.",
        'settings.language': 'Langue',
        'settings.language.help': "Langue d'interface pour les libellés et la navigation.",
        'language.en': 'English',
        'language.fr': 'Français',
        'status.draft': 'Brouillon',
        'status.under_review': 'En validation',
        'status.published': 'Publié',
        'status.superseded': 'Remplacé',
        'status.retired': 'Retiré',
        'status.active': 'Actif',
        'status.archived': 'Archivé',
        'status.pending_review': 'En attente de validation',
        'status.accepted_audit_backlog': "Accepté dans le backlog d'audit",
        'role.admin': 'Administrateur',
        'role.editor': 'Éditeur',
        'role.reviewer': 'Validateur',
        'role.viewer': 'Lecteur',
        'term.preferred_ar': 'Terme préféré (AR)',
        'term.preferred_fr': 'Terme préféré (FR)',
        'home.section.kpi': 'Instantané des indicateurs de performance (KPI)',
        'home.section.adr': 'Instantané des fiches de décision',
        'home.section.ka': 'Instantané des articles de connaissance',
        'home.section.attention': 'Points à traiter',
        'home.section.quick': 'Actions rapides',
        'home.kpi.processes': 'Processus',
        'home.kpi.actors': 'Acteurs',
        'home.kpi.tasks': 'Tâches',
        'home.kpi.institutions': 'Institutions',
        'home.kpi.departments': 'Départements',
        'home.adr.total': 'Total des fiches de décision',
        'home.ka.total': 'Total des articles de connaissance',
        'home.overdue': 'En retard de revue',
        'home.attention.adrs': 'Fiches de décision en retard de revue : {count}',
        'home.attention.processes': 'Processus en validation : {count}',
        'home.no_issues': 'Aucun point bloquant',
        'home.action.new_process': 'Nouveau processus',
        'home.action.new_adr': 'Nouvelle fiche de décision',
        'home.action.refresh': 'Actualiser',
        'home.sharing.unavailable': 'Indicateurs de partage indisponibles.',
        'home.sharing.metrics': 'Intégration : {onboarding_completed}/{onboarding_total} finalisé | Routines actives : {active_routines} | Retours ouverts : {feedback_open} | Reconnaissances : {recognition_entries}',
        'framework.title': 'Santé du cadre KM',
        'framework.subtitle': 'Suivez la progression à travers les six étapes du cycle de vie KM. Cliquez sur une étape pour accéder à la page concernée.',
        'framework.stage.audit.name': 'Audit',
        'framework.stage.strategy.name': 'Stratégie',
        'framework.stage.capture.name': 'Capture',
        'framework.stage.repository.name': 'Référentiel',
        'framework.stage.sharing.name': 'Partage',
        'framework.stage.improvement.name': 'Amélioration',
        'framework.status.healthy': 'Sain',
        'framework.status.attention': 'À risque',
        'framework.status.action_required': 'Critique',
        'framework.metric.audit_entries': "entrées d'audit",
        'framework.metric.active_strategy': 'stratégie active',
        'framework.metric.draft_strategies': 'stratégies en brouillon',
        'framework.metric.no_strategy': 'aucune stratégie',
        'framework.metric.published_items': 'éléments publiés',
        'framework.metric.draft_items': 'uniquement des brouillons',
        'framework.metric.nothing_captured': 'rien de capturé',
        'framework.metric.search_success': 'succès de recherche',
        'framework.metric.no_search_feedback': 'aucun retour de recherche',
        'framework.metric.communities_routines': 'communautés + routines',
        'framework.metric.kpi_entries': "entrées d'indicateurs de performance",
        'framework.metric.no_kpi': 'aucune donnée de performance',
        'framework.governance.title': 'Gouvernance',
        'framework.governance.subtitle': "Rôles, politiques et journal d'audit soutiennent chaque étape du cycle de vie.",
        'framework.details.title': 'Détails par étape',
        'framework.quick_actions.title': 'Actions rapides',
        'framework.quick_actions.start_audit': "Lancer l'audit",
        'framework.quick_actions.create_asset': 'Créer un actif',
        'framework.quick_actions.review_items': 'Réviser les éléments',
        'framework.quick_actions.view_reports': 'Voir les rapports',
        'framework.details.audit.knowledge_map': 'Entrées de cartographie : {n}',
        'framework.details.audit.risk_register': 'Entrées du registre des risques : {n}',
        'framework.details.audit.questionnaire': 'Réponses au questionnaire : {n}',
        'framework.details.audit.watch_no_map': 'Aucune entrée de cartographie',
        'framework.details.audit.rec_start': 'Commencez par cartographier les connaissances critiques et identifier les risques.',
        'framework.details.audit.rec_continue': "Maintenez l'audit à jour et ajoutez les risques au fil de l'eau.",
        'framework.details.strategy.status': 'Statut : {s}',
        'framework.details.strategy.objectives': 'Objectifs : {n}',
        'framework.details.strategy.roadmap': 'Éléments de feuille de route : {n}',
        'framework.details.strategy.status_draft': 'Brouillon uniquement',
        'framework.details.strategy.status_none': 'Aucun',
        'framework.details.strategy.watch_no_active': 'Aucune stratégie active',
        'framework.details.strategy.rec_create': 'Créez et activez une stratégie KM pour ancrer les priorités.',
        'framework.details.strategy.rec_review': 'Revoyez régulièrement les objectifs et la feuille de route.',
        'framework.details.capture.published': 'Actifs publiés : {n}',
        'framework.details.capture.drafts': 'Brouillons en attente : {n}',
        'framework.details.capture.under_review': 'En revue : {n}',
        'framework.details.capture.watch_stale': '{n} brouillons de plus de 30 jours',
        'framework.details.capture.rec_drafts': 'Faites avancer les brouillons inactifs ou retirez-les.',
        'framework.details.capture.rec_capture': "Capturez les connaissances critiques avec l'assistant.",
        'framework.details.repository.searches': 'Recherches totales : {n}',
        'framework.details.repository.success': 'Taux de succès des recherches : {v}',
        'framework.details.repository.retrieval': 'Temps moyen de récupération : {v}',
        'framework.details.repository.watch_no_feedback': 'Aucun retour de recherche enregistré',
        'framework.details.repository.watch_low_success': 'Faible taux de succès des recherches',
        'framework.details.repository.rec_improve': 'Améliorez les résultats de recherche et la trouvabilité des actifs.',
        'framework.details.repository.rec_maintain': 'Surveillez les tendances de recherche et les requêtes peu utiles.',
        'framework.details.sharing.communities': 'Communautés actives : {n}',
        'framework.details.sharing.routines': 'Routines actives : {n}',
        'framework.details.sharing.onboarding': "Taux d'intégration : {v}",
        'framework.details.sharing.recognition': 'Entrées de reconnaissance : {n}',
        'framework.details.sharing.watch_no_community': 'Aucune communauté active',
        'framework.details.sharing.rec_kickstart': 'Lancez une communauté de pratique et une routine de partage.',
        'framework.details.sharing.rec_sustain': 'Maintenez la cadence et reconnaissez les contributeurs actifs.',
        'framework.details.improvement.kpi': 'Relevés de KPI : {n}',
        'framework.details.improvement.reviews': 'Revues mensuelles : {n}',
        'framework.details.improvement.evidence': 'Dossier de preuves : {v}',
        'framework.details.improvement.watch_no_kpi': 'Aucune donnée de KPI enregistrée',
        'framework.details.improvement.rec_record': 'Enregistrez des relevés de KPI et tenez une revue mensuelle.',
        'framework.details.improvement.rec_evidence': 'Clôturez les éléments restants du dossier de preuves pour la conformité.',
        'framework.details.improvement.rec_sustain': 'Maintenez la cadence mensuelle et agissez sur les insights.',
        'framework.v2.status.no_data': 'Sans données',
        'framework.v2.metric.audit_entries': 'entrées dans la cartographie',
        'framework.v2.metric.active_strategy': 'stratégie active',
        'framework.v2.metric.draft_strategies': 'stratégies en brouillon',
        'framework.v2.metric.no_strategy': 'aucune stratégie',
        'framework.v2.metric.published_assets': 'actifs publiés',
        'framework.v2.metric.draft_only': 'uniquement des brouillons',
        'framework.v2.metric.nothing_captured': 'rien de capturé',
        'framework.v2.metric.search_success': 'taux de succès de recherche',
        'framework.v2.metric.no_search_feedback': 'aucun retour de recherche',
        'framework.v2.metric.contribution_routines': 'routines de contribution',
        'framework.v2.metric.kpi_readings': 'relevés KPI enregistrés',
        'framework.v2.metric.no_kpi': 'aucune donnée KPI',
        'framework.v2.gov.decisions.title': 'Décisions actives',
        'framework.v2.gov.decisions.subtitle': '{open} ouvertes / {closed} fermées',
        'framework.v2.gov.meetings.title': 'Réunions récentes',
        'framework.v2.gov.meetings.subtitle': '{w} hebdomadaires, {m} mensuelles (90 derniers jours)',
        'framework.v2.gov.raci.title': 'Matrice RACI',
        'framework.v2.gov.raci.complete': 'Complète',
        'framework.v2.gov.raci.empty': 'Vide',
        'framework.v2.gov.raci.subtitle': '{n} activités cartographiées',
        'framework.v2.gov.audit_log.title': "Journal d'audit ce mois",
        'framework.v2.gov.audit_log.subtitle': 'entrées ce mois-ci',
        'framework.v2.trend.up': '+{n}',
        'framework.v2.trend.down': '{n}',
        'framework.v2.trend.no_change': 'pas de changement',
        'framework.v2.advice.all_good': 'Tous les indicateurs sont au vert. Continuez ainsi !',
        'framework.v2.advice.audit.empty': "Aucune entrée de cartographie pour l'instant. Commencez par cartographier vos connaissances critiques et ajoutez 3+ entrées au registre des risques.",
        'framework.v2.advice.audit.q_overdue': 'Le dernier questionnaire date de {m} mois — planifiez-en un nouveau ce mois-ci.',
        'framework.v2.advice.audit.q_due_soon': 'Le dernier questionnaire date de {m} mois. Planifiez le prochain dans {n} mois.',
        'framework.v2.advice.audit.add_risks': "Ajoutez {n} entrées au registre des risques pour améliorer la couverture.",
        'framework.v2.advice.audit.add_map': 'Ajoutez {n} entrées de cartographie pour atteindre la base recommandée de 5.',
        'framework.v2.advice.strategy.empty': 'Aucune stratégie active. Créez un brouillon, définissez 3 à 5 objectifs, et soumettez-le pour approbation.',
        'framework.v2.advice.strategy.overdue': '{n} objectif(s) en retard — replanifiez ou clôturez-les.',
        'framework.v2.advice.strategy.add_obj': 'Ajoutez {n} objectifs pour atteindre une base solide de 3+.',
        'framework.v2.advice.strategy.add_roadmap': 'Ajoutez des éléments de feuille de route pour traduire les objectifs en livrables.',
        'framework.v2.advice.capture.empty': "Rien de capturé pour l'instant. Utilisez l'assistant de capture pour documenter votre premier actif.",
        'framework.v2.advice.capture.stale': '{n} brouillons inactifs depuis plus de 30 jours — finalisez-les ou retirez-les.',
        'framework.v2.advice.capture.review_backlog': '{n} éléments en attente de revue — assignez des relecteurs pour absorber le backlog.',
        'framework.v2.advice.capture.publish_more': 'Vous avez {d} brouillons pour seulement {p} publiés — finalisez les brouillons les plus mûrs.',
        'framework.v2.advice.repository.no_data': "Aucun retour de recherche pour l'instant. Encouragez les utilisateurs à indiquer si la recherche a résolu leur question.",
        'framework.v2.advice.repository.low': 'Le succès de recherche à {v}% est sous 50%. Examinez les requêtes en échec et améliorez les titres/tags des actifs concernés.',
        'framework.v2.advice.repository.medium': "Le succès de recherche à {v}% s'améliore — visez 70%+ en enrichissant les tags des sujets les plus recherchés.",
        'framework.v2.advice.repository.low_volume': "Le volume de recherche est faible ({n}). Mettez en avant la barre de recherche dans l'onboarding et les canaux d'équipe.",
        'framework.v2.advice.sharing.no_community': 'Aucune communauté de pratique active — lancez-en une pour centraliser la discussion.',
        'framework.v2.advice.sharing.no_routine': 'Aucune routine de contribution active — planifiez un point de partage récurrent.',
        'framework.v2.advice.sharing.onboarding_low': "Taux d'onboarding à {v}% — assignez des responsables d'onboarding.",
        'framework.v2.advice.sharing.no_recognition': 'Ajoutez des entrées de reconnaissance pour renforcer la culture de contribution.',
        'framework.v2.advice.improvement.empty': "Aucun relevé KPI ni revue mensuelle pour l'instant. Commencez par un KPI et une revue ce mois-ci.",
        'framework.v2.advice.improvement.no_kpi': "Enregistrez votre premier relevé KPI pour activer l'analyse de tendance.",
        'framework.v2.advice.improvement.no_review': 'Tenez votre première revue mensuelle pour faire émerger les insights et les actions.',
        'framework.v2.advice.improvement.evidence': 'Dossier de preuves à {v}%. Clôturez les éléments restants pour la conformité.',
        'framework.v2.details.strategy.watch_overdue': '{n} objectifs sont en retard',
        'framework.v2.tip.audit.title': "Critères de santé d'Audit",
        'framework.v2.tip.audit.body': "Cette étape est Saine si :\n✓ La cartographie a 5+ entrées\n✓ Le registre des risques a 3+ entrées\n✓ Le dernier questionnaire d'audit date de moins de 6 mois\n\nDevient « À risque » si une cible est manquée depuis 60+ jours.\nDevient « Critique » si le questionnaire date de plus de 12 mois.",
        'framework.v2.tip.strategy.title': 'Critères de santé de Stratégie',
        'framework.v2.tip.strategy.body': "Cette étape est Saine si :\n✓ Une stratégie est active (pas brouillon)\n✓ Aucun objectif n'est en retard\n✓ La feuille de route a au moins un élément\n\nDevient « À risque » si un brouillon existe ou si des objectifs glissent.\nDevient « Critique » si aucune stratégie n'est enregistrée.",
        'framework.v2.tip.capture.title': 'Critères de santé de Capture',
        'framework.v2.tip.capture.body': "Cette étape est Saine si :\n✓ Au moins un actif est publié\n✓ Moins de 5 brouillons de plus de 30 jours\n\n« À risque » si seulement des brouillons existent ; « Critique » si rien n'est capturé.",
        'framework.v2.tip.repository.title': 'Critères de santé de Référentiel',
        'framework.v2.tip.repository.body': 'Cette étape est Saine si :\n✓ Taux de succès de recherche supérieur à 70 %\n✓ Des retours de recherche sont enregistrés\n\n« À risque » entre 40-70 % ; « Critique » sous 40 % ou sans aucun retour.',
        'framework.v2.tip.sharing.title': 'Critères de santé de Partage',
        'framework.v2.tip.sharing.body': "Cette étape est Saine si :\n✓ Au moins une communauté de pratique active\n✓ Au moins une routine de contribution active\n\n« À risque » si une seule existe ; « Critique » si aucune.",
        'framework.v2.tip.improvement.title': "Critères de santé d'Amélioration",
        'framework.v2.tip.improvement.body': 'Cette étape est Saine si :\n✓ Des relevés KPI sont enregistrés\n✓ Des revues mensuelles ont lieu\n✓ Des éléments du dossier de preuves sont clôturés\n\n« À risque » si KPI ou revue manquent ; « Critique » si les deux manquent.',
        'framework.v2.tip.generic.title': 'Critères de santé',
        'framework.v2.help.title': "Comment fonctionne Santé du cadre KM",
        'framework.v2.help.body': "Cette page suit la santé de votre cycle de vie KM à travers six étapes.\n\nChaque étape représente une activité majeure de la gestion des connaissances :\n\n🔍 Audit — Identifier les connaissances critiques et les écarts\n🎯 Stratégie — Définir la direction et les priorités\n✏️ Capture — Documenter les connaissances en actifs\n📂 Référentiel — Organiser et retrouver les connaissances\n🤝 Partage — Diffuser les connaissances dans les équipes\n📈 Amélioration — Mesurer et affiner\n\nLe statut reflète la performance de chaque étape :\n✓ Sain — Cibles atteintes, sur la bonne voie\n⚠ À risque — Quelques cibles manquées, attention requise\n⛔ Critique — Problèmes majeurs nécessitant une action\n\nCliquez sur une étape pour entrer dans le détail et agir.",
        'framework.v2.help.close': 'Fermer',
        'framework.v2.quick_actions.title': 'Ce qui requiert votre attention',
        'framework.v2.quick.continue_drafts': '✏️ Poursuivre {n} brouillons',
        'framework.v2.quick.review_overdue': '⏰ Réviser {n} éléments en retard',
        'framework.v2.quick.new_feedback': '💬 Lire {n} nouveaux retours',
        'framework.v2.quick.view_report': '📊 Voir le rapport de ce mois',
        'home.intro.title': 'Tableau de bord',
        'home.intro.subtitle': "Vue d'ensemble de votre gestion des connaissances. Voyez ce qui requiert attention, suivez les indicateurs clés et surveillez l'activité récente.",
        'home.section.attention_needed': 'Requiert votre attention',
        'home.section.overview': 'Aperçu rapide',
        'home.section.recent_activity': 'Activité récente',
        'home.attention.review_queue': '{count} élément(s) en attente de votre validation.',
        'home.attention.review_queue_action': 'Valider maintenant',
        'home.attention.overdue_reviews': '{count} actif(s) publié(s) ont dépassé leur date de prochaine revue.',
        'home.attention.overdue_reviews_action': 'Voir les retards',
        'home.attention.returned_drafts': '{count} de vos brouillons ont des retours en attente.',
        'home.attention.returned_drafts_action': 'Voir les retours',
        'home.attention.stale_drafts': "{count} brouillon(s) n'ont pas été modifiés depuis plus de 30 jours.",
        'home.attention.all_clear': 'Tout est en ordre — rien ne requiert votre attention pour le moment.',
        'home.metric.published': 'Actifs publiés',
        'home.metric.under_review': 'En revue',
        'home.metric.search_success': 'Taux de succès des recherches',
        'home.metric.search_success_subtitle': '30 derniers jours',
        'home.metric.freshness': 'Fraîcheur des connaissances',
        'home.metric.freshness_subtitle': 'Revues à jour',
        'home.metric.contributors': 'Contributeurs actifs',
        'home.metric.contributors_subtitle': 'Ce mois-ci',
        'home.recent.col_time': 'Quand',
        'home.recent.col_who': 'Qui',
        'home.recent.col_action': 'Action',
        'home.recent.col_item': 'Élément',
        'home.recent.empty': "Aucune activité enregistrée. Commencez par créer votre premier processus ou actif de connaissance.",
        'home.recent.empty_action': 'Créer votre premier actif',
        'home.recent.yesterday': 'Hier',
        'home.recent.just_now': "À l'instant",
        'home.recent.minute_ago': 'Il y a 1 minute',
        'home.recent.minutes_ago': 'Il y a {count} minutes',
        'home.recent.hour_ago': 'Il y a 1 heure',
        'home.recent.hours_ago': 'Il y a {count} heures',
        'home.recent.day_ago': 'Il y a 1 jour',
        'home.recent.days_ago': 'Il y a {count} jours',
        'home.action.refresh_btn': 'Actualiser',
        # ---- dashboard.v2 (tableau de bord rénové, FR) ----
        'dashboard.v2.refresh_tooltip': 'Actualiser les données du tableau de bord',
        'dashboard.v2.refresh.updated_just_now': "À l'instant",
        'dashboard.v2.greeting.morning': 'Bonjour',
        'dashboard.v2.greeting.afternoon': 'Bon après-midi',
        'dashboard.v2.greeting.evening': 'Bonsoir',
        'dashboard.v2.greeting.late': 'Tard dans la soirée ?',
        'dashboard.v2.greeting.role_caption.admin': "Vue d'ensemble — Admin",
        'dashboard.v2.greeting.role_caption.editor': "Vue d'ensemble — Rédaction",
        'dashboard.v2.greeting.role_caption.reviewer': "Vue d'ensemble — Révision",
        'dashboard.v2.greeting.role_caption.viewer': 'Votre liste de lecture',
        'dashboard.v2.quick_actions.title': 'Actions rapides',
        'dashboard.v2.quick.search': 'Rechercher',
        'dashboard.v2.quick.bookmarks': 'Mes favoris',
        'dashboard.v2.quick.new_asset': 'Nouvel actif',
        'dashboard.v2.quick.new_process': 'Nouveau processus',
        'dashboard.v2.quick.my_drafts': 'Mes brouillons',
        'dashboard.v2.quick.review_queue': 'File de validation',
        'dashboard.v2.quick.periodic_reviews': 'Revues périodiques',
        'dashboard.v2.quick.manage_team': 'Gérer l’équipe',
        'dashboard.v2.quick.reports': 'Rapports',
        'dashboard.v2.quick.settings': 'Paramètres',
        'dashboard.v2.attention.all_clear': 'Tout est en ordre — rien ne requiert votre attention pour le moment. Bravo !',
        'dashboard.v2.attention.stale_drafts_action': 'Voir les brouillons',
        'dashboard.v2.metric.published_subtitle': 'sur {total} au total',
        'dashboard.v2.metric.under_review_subtitle': 'Délai moyen de revue : {days} j',
        'dashboard.v2.metric.search_success_subtitle': '30 derniers jours · cible 70 %',
        'dashboard.v2.metric.contributors_subtitle': 'Sur {total} collaborateurs',
        'dashboard.v2.metric.editor.my_drafts': 'Mes brouillons',
        'dashboard.v2.metric.editor.my_drafts_subtitle': 'En cours',
        'dashboard.v2.metric.editor.pending': 'Soumis pour validation',
        'dashboard.v2.metric.editor.pending_subtitle': 'Envoyés en revue',
        'dashboard.v2.metric.editor.owned': 'Mes éléments publiés',
        'dashboard.v2.metric.editor.owned_subtitle': 'Publiés et sous ma responsabilité',
        'dashboard.v2.metric.editor.revisions': 'Révisions à faire',
        'dashboard.v2.metric.editor.revisions_subtitle': 'Retournés pour modification',
        'dashboard.v2.metric.reviewer.awaiting': 'En attente de ma revue',
        'dashboard.v2.metric.reviewer.awaiting_subtitle': 'File de validation',
        'dashboard.v2.metric.reviewer.periodic': 'Revues périodiques à venir',
        'dashboard.v2.metric.reviewer.periodic_subtitle': 'Dans les 30 prochains jours',
        'dashboard.v2.metric.reviewer.overdue': 'Revues en retard',
        'dashboard.v2.metric.reviewer.overdue_subtitle': 'Date de revue dépassée',
        'dashboard.v2.metric.reviewer.done_this_month': 'Revues ce mois-ci',
        'dashboard.v2.metric.reviewer.done_this_month_subtitle': 'Mon activité récente',
        'dashboard.v2.metric.viewer.bookmarks': 'Mes favoris',
        'dashboard.v2.metric.viewer.bookmarks_subtitle': 'Éléments enregistrés',
        'dashboard.v2.metric.viewer.recent': 'Vus récemment',
        'dashboard.v2.metric.viewer.recent_subtitle': '30 derniers jours',
        'dashboard.v2.metric.viewer.new': 'Nouveautés cette semaine',
        'dashboard.v2.metric.viewer.new_subtitle': 'Récemment publiés',
        'dashboard.v2.metric.viewer.feedback': 'Retours envoyés',
        'dashboard.v2.metric.viewer.feedback_subtitle': 'Mes contributions',
        'dashboard.v2.trend.vs_last_month': 'vs mois dernier',
        'dashboard.v2.activity.filter_label': 'Afficher :',
        'dashboard.v2.activity.filter.all': 'Toutes les actions',
        'dashboard.v2.activity.filter.created': 'Créés',
        'dashboard.v2.activity.filter.updated': 'Mis à jour',
        'dashboard.v2.activity.filter.approved': 'Approuvés',
        'dashboard.v2.activity.filter.disposed': 'Éliminés',
        'dashboard.v2.activity.view_all': 'Tout voir →',
        'dashboard.v2.activity.section.today': "Aujourd'hui",
        'dashboard.v2.activity.section.yesterday': 'Hier',
        'dashboard.v2.activity.section.this_week': 'Cette semaine',
        'dashboard.v2.activity.section.earlier': 'Plus ancien',
        'dashboard.v2.activity.action.created': 'Création',
        'dashboard.v2.activity.action.updated': 'Mise à jour',
        'dashboard.v2.activity.action.deleted': 'Suppression',
        'dashboard.v2.activity.action.disposed': 'Élimination',
        'dashboard.v2.activity.action.role_changed': 'Rôle modifié —',
        'dashboard.v2.activity.action.status_changed': 'Statut modifié —',
        'dashboard.v2.activity.action.approved': 'Approuvé',
        'dashboard.v2.activity.action.submitted': 'Soumis pour revue',
        'dashboard.v2.activity.action.access_modified': "Modification d'accès sur",
        'dashboard.v2.activity.action.reviewed': 'Revu',
        'dashboard.v2.activity.action.published': 'Publié',
        'dashboard.v2.activity.action.rejected': 'Rejeté',
        'dashboard.v2.activity.action.returned_for_changes': 'Retourné pour modification :',
        'dashboard.v2.activity.action.archived': 'Archivé',
        'dashboard.v2.entity.knowledge_asset': 'Actif de connaissance',
        'dashboard.v2.entity.process': 'Processus',
        'dashboard.v2.entity.task': 'Tâche',
        'dashboard.v2.entity.actor': 'Utilisateur',
        'dashboard.v2.entity.strategy': 'Stratégie',
        'dashboard.v2.entity.objective': 'Objectif',
        'dashboard.v2.entity.strategy_candidate': 'Candidat stratégique',
        'dashboard.v2.entity.strategy_review': 'Revue stratégique',
        'dashboard.v2.entity.feedback': 'Retour',
        'dashboard.v2.entity.feedback_promotion': 'Promotion de retour',
        'dashboard.v2.entity.improvement_action': "Action d'amélioration",
        'dashboard.v2.entity.audit_input': "Entrée d'audit",
        'dashboard.v2.entity.unknown': 'Élément',
        'dashboard.v2.whats_new.title': 'Nouveautés cette semaine',
        'dashboard.v2.whats_new.empty': 'Aucun nouvel élément publié cette semaine.',
        'dashboard.v2.whats_new.view_all': 'Tout voir →',
        'knowledge_audit.intro.title': 'Audit des connaissances',
        'knowledge_audit.intro.subtitle': 'Évaluez la santé des connaissances de votre organisation. Identifiez les lacunes, les risques et les domaines à améliorer.',
        'knowledge_audit.empty.audit_inputs': "Aucun signal d'audit détecté pour le moment. Au fur et à mesure que vous capturez des actifs de connaissance et effectuez des recherches, les signaux d'audit apparaîtront ici automatiquement.",
        'knowledge_audit.km_map.empty_state': 'Aucune entrée de cartographie. Associez vos domaines de connaissance critiques aux processus pour identifier ce qui doit être capturé.',
        'knowledge_audit.risk.empty_state': 'Aucun risque enregistré. Ajoutez des risques liés aux connaissances pour les suivre et les atténuer.',
        'knowledge_audit.questionnaire.intro': "Évaluez la maturité KM de votre organisation sur chaque dimension. Les résultats aident à prioriser les actions d'amélioration.",
        'knowledge_audit.group.coverage_gaps': 'Couverture et lacunes',
        'knowledge_audit.group.search_retrieval': 'Recherche et récupération',
        'knowledge_audit.group.governance_quality': 'Gouvernance et qualité',
        'knowledge_audit.audit.health.label': 'Score de santé des connaissances',
        'knowledge_audit.audit.health.healthy': 'Sain',
        'knowledge_audit.audit.health.attention': 'Attention requise',
        'knowledge_audit.audit.health.critical': 'Action requise',
        'knowledge_audit.audit.recommendations.empty': 'Aucune action recommandée pour cette sélection.',
        'model.intro.title': 'Atelier de contenu',
        'model.intro.subtitle': 'Créez et gérez les processus, les actifs de connaissance et utilisez les assistants guidés pour une capture structurée.',
        'model.processes.page_title': 'Processus',
        'model.processes.page_subtitle': 'Créez et modifiez les définitions de processus métier avec tâches, acteurs et gouvernance.',
        'model.knowledge_assets.page_title': 'Actifs de connaissance',
        'model.knowledge_assets.page_subtitle': 'Gérez les fiches de décision, articles de connaissance, procédures, FAQ, listes de contrôle et retours d\'expérience.',
        'model.capture_wizard.page_title': 'Assistant de capture',
        'model.capture_wizard.page_subtitle': 'Création guidée étape par étape d\'un nouvel actif de connaissance.',
        'model.process_wizard.page_title': 'Assistant processus',
        'model.process_wizard.page_subtitle': 'Création guidée étape par étape d\'un nouveau processus métier avec tâches et gouvernance.',
        'visualize.intro.title': 'Visualisations',
        'visualize.intro.subtitle': 'Explorez les flux de processus, les cartes organisationnelles et les vues détaillées de vos actifs de connaissance.',
        'visualize.empty.process_flow': '📊  Sélectionnez un processus et cliquez sur Charger pour voir son diagramme de flux.',
        'visualize.empty.interactions': '🔗  Sélectionnez un processus pour visualiser les interactions et transferts de tâches.',
        'insights.intro.title': 'Rapports et preuves',
        'insights.intro.subtitle': 'Suivez les performances, examinez les tendances et préparez les preuves d\'audit.',
        'insights.kpi.empty': "Aucune donnée de performance enregistrée. Utilisez le bouton Enregistrer un indicateur pour commencer le suivi.",
        'insights.review.empty': 'Aucune revue mensuelle réalisée. Lancez votre première revue pour suivre la progression.',
        'insights.evp.intro': 'Suivez les preuves disponibles pour la préparation aux audits. Cochez les éléments au fur et à mesure et ajoutez les références.',
        # Reports & Evidence v2: tab introductions (FR)
        'reports.v2.tab.reports.intro': 'Identifiez les goulots d\'étranglement et les acteurs très sollicités. Utilisez ce tableau pour équilibrer la charge et réduire les points uniques de défaillance.',
        'reports.v2.tab.monthly_review.intro': 'Indicateurs de santé en un coup d\'œil pour les 30/90 derniers jours. Générez des dossiers de preuves et des instantanés pour les revues de conformité.',
        'reports.v2.tab.analysis.intro': 'Visualisez les transferts de connaissances entre acteurs et processus. Identifiez les schémas de communication et la complexité des processus.',
        'reports.v2.tab.kpi_dashboard.intro': 'Suivez la performance des KPI par rapport aux cibles dans le temps. Enregistrez les relevés mensuels pour suivre la progression.',
        'reports.v2.tab.review_log.intro': 'Consignez les revues de gouvernance périodiques. Documentez les décisions, le périmètre et les résultats pour la traçabilité d\'audit.',
        'reports.v2.tab.evidence_pack.intro': 'Suivez l\'achèvement des exigences de gouvernance. Requis pour la préparation aux audits ISO 30401 / ISO 9001.',
        # Cartes goulots
        'reports.v2.card.top_in': 'Personne la plus sollicitée',
        'reports.v2.card.top_out': 'Distributeur de tâches le plus actif',
        'reports.v2.card.top_central': 'Personne la plus connectée',
        'reports.v2.summary.many_depend': 'De nombreuses tâches sont dirigées VERS cette personne.',
        'reports.v2.summary.hands_off': 'Transfère fréquemment du travail VERS d\'autres.',
        'reports.v2.summary.highly_connected': 'Reçoit et transmet de nombreux transferts.',
        # Aide goulots
        'reports.v2.bottlenecks.help.title': 'Qu\'est-ce qu\'un goulot d\'étranglement ?',
        'reports.v2.bottlenecks.help.heading': 'Qu\'est-ce qu\'un goulot d\'étranglement ?',
        'reports.v2.bottlenecks.help.body': (
            "Un goulot d'étranglement est une personne dont la charge peut ralentir les "
            "processus si elle est indisponible.\n\n"
            "Entrant = combien de fois elle reçoit des tâches (travail entrant)\n"
            "Sortant = combien de fois elle transmet du travail à d'autres\n"
            "Score = indicateur de charge combinée\n\n"
            "Utilisez cette vue pour :\n"
            "- Identifier les points uniques de défaillance\n"
            "- Prévoir une couverture de remplacement\n"
            "- Équilibrer la charge dans l'équipe\n\n"
            "Des recommandations apparaissent ci-dessous selon les données réelles."
        ),
        'reports.v2.bottlenecks.help.tooltip': 'Cliquez pour une explication des goulots, Entrants, Sortants et Score.',
        # Cartes KPI - revue mensuelle
        'reports.v2.kpi.success.title': 'Taux de succès des recherches (30 derniers jours)',
        'reports.v2.kpi.success.sub': 'Cible : 70 % | Fenêtre : 30 derniers jours',
        'reports.v2.kpi.retrieval.title': 'Temps médian de récupération (30 derniers jours)',
        'reports.v2.kpi.retrieval.sub': 'Cible : moins de 5 s | Fenêtre : 30 derniers jours',
        'reports.v2.kpi.freshness.title': 'Taux de fraîcheur (30 derniers jours)',
        'reports.v2.kpi.freshness.sub': 'Cible : 90 % | Fenêtre : 30 derniers jours',
        'reports.v2.kpi.throughput.title': 'Débit de validation (90 derniers jours)',
        'reports.v2.kpi.throughput.sub': 'Cible : moins de 7 jours | Fenêtre : 90 derniers jours',
        'reports.v2.kpi.retrieval_type.title': 'Temps médian de récupération par type',
        'reports.v2.kpi.retrieval_type.value': 'P {p} · A {a} · K {k}',
        'reports.v2.kpi.retrieval_type.sub': 'Processus / ADR (Décision) / Article de connaissance',
        'reports.v2.kpi.ka_helpful.title': 'Taux d\'utilité des articles de connaissance (30 derniers jours)',
        'reports.v2.kpi.ka_helpful.sub': 'Cible : 80 % | Fenêtre : 30 derniers jours',
        # Badges de statut
        'reports.v2.badge.above_target': 'Au-dessus de la cible',
        'reports.v2.badge.below_target': 'En-dessous de la cible',
        'reports.v2.badge.meeting_target': 'Cible atteinte',
        'reports.v2.badge.fast': 'Dans la cible',
        'reports.v2.badge.too_slow': 'Au-dessus de la cible — trop lent',
        # Détail des temps de récupération
        'reports.v2.retrieval_breakdown.title': 'Temps médian de récupération par type',
        'reports.v2.retrieval_breakdown.process': 'Processus',
        'reports.v2.retrieval_breakdown.adr': 'ADR (Décision)',
        'reports.v2.retrieval_breakdown.ka': 'Article de connaissance',
        # Tendance
        'reports.v2.trend.title': 'Tendance de performance (6 derniers mois)',
        'reports.v2.trend.placeholder': 'La tendance apparaîtra dès que des instantanés mensuels seront disponibles.',
        'reports.v2.trend.error': 'Impossible d\'afficher le graphique : {error}',
        'reports.v2.trend.legend.success': 'Succès des recherches',
        'reports.v2.trend.legend.freshness': 'Fraîcheur',
        'reports.v2.trend.legend.ka_helpful': 'Utilité des articles',
        # Menu d'export
        'reports.v2.export.title': 'Exporter',
        'reports.v2.export.menu': 'Exporter ▼',
        'reports.v2.export.gov_csv': 'Exporter l\'instantané de conformité (CSV)',
        # Tooltip de couverture des données
        'reports.v2.coverage.tooltip': 'Basé sur {n} points de données couvrant les 30 derniers jours (réponses : {r}, échantillons : {q}, retours KA : {k}).',
        # Tooltips des colonnes complexité
        'reports.v2.complexity.col.length.tooltip': 'Nombre de tâches dans le processus',
        'reports.v2.complexity.col.distinct_actors.tooltip': 'Nombre de personnes distinctes impliquées',
        'reports.v2.complexity.col.handoffs.tooltip': 'Nombre de transferts de travail entre acteurs',
        'reports.v2.complexity.help.title': 'Lecture des scores de complexité',
        'reports.v2.complexity.help.heading': 'Complexité des processus',
        'reports.v2.complexity.help.body': (
            "Les scores de complexité aident à repérer les processus inefficaces ou risqués :\n\n"
            "- Longueur élevée + peu d'acteurs = risque de goulot\n"
            "- Beaucoup de transferts + nombreux acteurs = surcharge de coordination\n"
            "- Processus longs et complexes : bons candidats à une revue"
        ),
        'reports.v2.complexity.help.tooltip': 'Cliquez pour comprendre les scores de complexité.',
        # KPI Dashboard - cartes de synthèse
        'reports.v2.kpi.summary.best.title': 'Indicateur le plus performant',
        'reports.v2.kpi.summary.worst.title': 'Indicateur le moins performant',
        'reports.v2.kpi.summary.improved.title': 'Plus forte progression sur la période',
        'reports.v2.kpi.summary.no_data': 'Aucune donnée pour le moment',
        'reports.v2.kpi.summary.value_fmt': 'Actuel : {actual:.2f}{unit} · Cible : {target:.2f}{unit}',
        'reports.v2.kpi.summary.gap_fmt': 'Actuel : {actual:.2f}{unit} · Cible : {target:.2f}{unit} (écart {gap:+.2f})',
        'reports.v2.kpi.summary.improved_fmt': '{prev:.2f} → {curr:.2f}{unit} (+{delta:.2f})',
        'reports.v2.kpi.trend.title': 'Tendance des KPI (6 dernières périodes)',
        'reports.v2.kpi.trend.placeholder': 'La tendance apparaîtra dès qu\'au moins deux périodes de données existent.',
        'reports.v2.kpi.trend.error': 'Impossible d\'afficher le graphique : {error}',
        'reports.v2.kpi.trend.x_label': 'Période',
        'reports.v2.kpi.trend.y_label': 'Valeur',
        # Journal de revue : filtres et chronologie
        'reports.v2.review.filter.period': 'Période :',
        'reports.v2.review.filter.scope': 'Périmètre :',
        'reports.v2.review.filter.reviewer': 'Réviseur :',
        'reports.v2.review.filter.reset': 'Réinitialiser les filtres',
        'reports.v2.review.view.table': 'Tableau',
        'reports.v2.review.view.timeline': 'Chronologie',
        'reports.v2.review.col.summary': 'Résumé rapide',
        'reports.v2.review.timeline.entry_title': '{period} · {reviewer}',
        'reports.v2.review.timeline.created_fmt': 'Créé le : {created}',
        'reports.v2.review.timeline.scope_label': 'Périmètre :',
        'reports.v2.review.timeline.view_full': 'Voir la revue complète',
        'reports.v2.review.section.basics': '1. Période et périmètre',
        'reports.v2.review.section.results': '2. Résultats et problèmes',
        'reports.v2.review.section.decisions': '3. Décisions et actions',
        'reports.v2.review.section.followup': '4. Suivi',
        # Dossier de preuves : groupes, statut, aide
        'reports.v2.evp.group.strategy': 'Stratégie et gouvernance',
        'reports.v2.evp.group.assets': 'Gestion des actifs',
        'reports.v2.evp.group.operations': 'Opérations et revues',
        'reports.v2.evp.group.compliance': 'Conformité et qualité',
        'reports.v2.evp.status_fmt': 'État du dossier de preuves : {satisfied} / {total} complets',
        'reports.v2.evp.status.complete': '✓ Complet',
        'reports.v2.evp.status.pending': '○ En attente',
        'reports.v2.evp.col.status': 'Statut',
        'reports.v2.evp.action.mark_complete': 'Marquer comme complet',
        'reports.v2.evp.help.title': 'Preuve requise',
        'reports.v2.evp.help.tooltip': 'Quelle preuve est requise ?',
        'reports.v2.evp.save_hint': 'Les modifications ne sont pas enregistrées avant la sauvegarde.',
        'reports.v2.evp.help.scope_objectives': 'Documentation montrant l\'approbation par la direction du périmètre KM, des résultats cibles et des critères de succès. Exemples : document de stratégie signé, courriel d\'approbation, procès-verbaux du conseil.',
        'reports.v2.evp.help.governance_raci': 'Une matrice RACI/de rôles pour la gouvernance KM ainsi que les minutes d\'au moins une réunion de revue de gouvernance.',
        'reports.v2.evp.help.strategy': 'Document de stratégie KM actif listant les objectifs mesurables, KPI, responsables et dates cibles.',
        'reports.v2.evp.help.inventory': 'Un registre/cartographie actuel des actifs de connaissance : type, propriétaire, statut, cadence de revue.',
        'reports.v2.evp.help.bpmn_sop': 'Au moins un processus documenté en BPMN ou SOP, avec tâches et acteurs cartographiés.',
        'reports.v2.evp.help.capture': 'Preuves d\'utilisation des modèles de capture ou de l\'assistant de capture (par ex. brouillons récents).',
        'reports.v2.evp.help.published': 'Au moins un actif publié : article, ADR, SOP, FAQ, AAR ou checklist.',
        'reports.v2.evp.help.validation': 'Enregistrements d\'affectation de réviseurs, d\'approbations et de résultats de validation pour au moins un actif.',
        'reports.v2.evp.help.search': 'Journaux de requêtes de recherche et retours indiquant que les utilisateurs trouvent et utilisent les actifs.',
        'reports.v2.evp.help.kpi_actuals': 'KPI réels enregistrés pour au moins une période, avec les cibles associées.',
        'reports.v2.evp.help.monthly_review': 'Une revue mensuelle complète avec périmètre, décisions et actions consignées.',
        # Reports & Evidence : popups d'aide détaillée (PARTIES 1-6)
        'reports.help.tooltip.click': 'Cliquez pour plus de détails',
        # PARTIE 1 : onglet Reports
        'reports.help.bottlenecks.title': "Qu'est-ce qu'un goulot d'étranglement ?",
        'reports.help.bottlenecks.body': (
            "Un goulot d'étranglement est une personne dont la charge peut ralentir "
            "les processus si elle est indisponible.\n\n"
            "Entrant = combien de fois elle reçoit des tâches (travail entrant)\n"
            "Sortant = combien de fois elle transmet du travail à d'autres\n"
            "Score = indicateur de charge combinée\n\n"
            "Utilisez cette vue pour :\n"
            "- Identifier les points uniques de défaillance\n"
            "- Prévoir une couverture de remplacement\n"
            "- Équilibrer la charge dans l'équipe"
        ),
        'reports.help.card.top_in.title': 'Personne la plus sollicitée',
        'reports.help.card.top_in.body': (
            "Cette personne reçoit de nombreux transferts de tâches. Elle peut "
            "devenir un goulot d'étranglement si elle est indisponible.\n\n"
            "Pensez à documenter son travail et à prévoir une couverture de "
            "remplacement afin que l'équipe puisse continuer à avancer en son absence."
        ),
        'reports.help.card.top_out.title': 'Distributeur de tâches le plus actif',
        'reports.help.card.top_out.body': (
            "Cette personne transfère fréquemment du travail à d'autres. C'est "
            "souvent un coordinateur ou un intermédiaire.\n\n"
            "Vérifiez si ses transferts apportent de la valeur ou peuvent être "
            "automatisés afin de réduire la charge de coordination."
        ),
        'reports.help.card.top_central.title': 'Personne la plus connectée',
        'reports.help.card.top_central.body': (
            "Cette personne est très connectée — elle reçoit et envoie de nombreux "
            "transferts.\n\n"
            "Elle peut être un porteur de connaissances clé ou un nœud de flux de "
            "travail. Assurez-vous que son savoir est capté et partagé pour ne pas "
            "créer un point unique de défaillance."
        ),
        'reports.help.recommendations.label': 'Détails des recommandations',
        'reports.help.recommendations.title': 'Comment les recommandations sont générées',
        'reports.help.recommendations.body': (
            "Les recommandations proviennent de l'analyse des charges des acteurs :\n\n"
            "- Entrants élevés → suggère délégation ou couverture\n"
            "- Sortants élevés → suggère revue d'automatisation\n"
            "- Schémas atypiques → suggère revue du flux de travail\n\n"
            "Ce sont des indications, pas des règles. Utilisez votre jugement selon "
            "le contexte de votre équipe."
        ),
        # PARTIE 2 : onglet Monthly Review
        'reports.help.monthly.kpi_summary.title': 'À propos des indicateurs de performance',
        'reports.help.monthly.kpi_summary.body': (
            "Ces KPI mesurent la santé de votre système de gestion des connaissances "
            "sur des périodes récentes.\n\n"
            "Chaque carte affiche :\n"
            "- Le nom de la métrique et la fenêtre de temps (30 ou 90 jours)\n"
            "- La valeur actuelle comparée à la cible\n"
            "- Le statut : Bon (cible atteinte), Mauvais (en-dessous), ou Info (sans cible)\n\n"
            "Cliquez sur chaque indicateur pour voir les détails de tendance."
        ),
        'reports.help.monthly.success.title': 'Taux de succès des recherches',
        'reports.help.monthly.success.body': (
            "Pourcentage des recherches ayant retourné des résultats jugés utiles "
            "par l'utilisateur (cliqués ou marqués utiles).\n\n"
            "Cible : 70 % et plus — la trouvabilité est bonne.\n"
            "En-dessous de 70 % — vérifiez les métadonnées et les termes de recherche.\n\n"
            "Source : interactions de recherche des 30 derniers jours."
        ),
        'reports.help.monthly.retrieval.title': 'Temps médian de récupération',
        'reports.help.monthly.retrieval.body': (
            "Temps écoulé entre le lancement d'une recherche et l'ouverture d'un résultat.\n\n"
            "Cible : moins de 5 secondes — décisions rapides.\n"
            "Au-dessus de 5 s — la recherche peut être lente ou les résultats peu clairs.\n"
            "Au-dessus de 15 s — vérifiez l'UI ou la qualité du contenu."
        ),
        'reports.help.monthly.freshness.title': 'Taux de fraîcheur',
        'reports.help.monthly.freshness.body': (
            "Pourcentage des actifs publiés revus dans leur cycle de revue prévu.\n\n"
            "Cible : 90 % et plus — les connaissances restent à jour.\n"
            "En-dessous de 90 % — planifiez la revue des éléments obsolètes."
        ),
        'reports.help.monthly.throughput.title': 'Débit de validation',
        'reports.help.monthly.throughput.body': (
            "Délai moyen en jours entre la soumission d'un brouillon et sa publication.\n\n"
            "Plus c'est bas, mieux c'est — cycles de revue plus rapides.\n"
            "Au-dessus de 7 jours — investiguez les goulots de revue."
        ),
        'reports.help.monthly.retrieval_type.title': 'Temps médian de récupération par type',
        'reports.help.monthly.retrieval_type.body': (
            "Compare le temps de récupération entre types d'actifs :\n\n"
            "- Processus — généralement plus long (plus de contenu)\n"
            "- Décision — devrait être rapide\n"
            "- Article de connaissance — devrait être rapide\n\n"
            "Des différences importantes signalent des problèmes de métadonnées ou d'UI."
        ),
        'reports.help.monthly.ka_helpful.title': "Taux d'utilité des articles de connaissance",
        'reports.help.monthly.ka_helpful.body': (
            "Pourcentage d'articles marqués Utile vs Pas utile par les utilisateurs.\n\n"
            "Cible : 80 % et plus jugés utiles.\n"
            "Plus bas indique des problèmes de qualité ou de pertinence du contenu."
        ),
        'reports.help.monthly.recommendations.title': 'À propos des recommandations',
        'reports.help.monthly.recommendations.body': (
            "Les recommandations sont auto-générées selon des seuils de métriques :\n\n"
            "- Métriques sous la cible → suggestions d'amélioration\n"
            "- Anomalies de schéma → invitations à investiguer\n"
            "- Écarts de conformité → rappels pour le dossier de preuves\n\n"
            "Utilisez-les comme points de départ, pas comme injonctions. Cliquez "
            "sur chaque recommandation pour aller à l'action correspondante."
        ),
        'reports.help.monthly.coverage.title': 'Couverture des données',
        'reports.help.monthly.coverage.body': (
            "Les métriques sont calculées à partir des données disponibles dans le système.\n\n"
            "Si les comptes sont très faibles, les métriques peuvent ne pas être "
            "statistiquement fiables. Encouragez l'usage par l'équipe pour améliorer "
            "la qualité des données."
        ),
        'reports.help.monthly.coverage.body_fmt': (
            "Les métriques sont calculées à partir des données disponibles :\n\n"
            "- Réponses de recherche (30 j) : {r} — interactions de recherche enregistrées\n"
            "- Échantillons de récupération (30 j) : {q} — éléments ouverts mesurés\n"
            "- Retours d'articles (30 j) : {k} — soumissions de retours\n\n"
            "Si les comptes sont très faibles, les métriques peuvent ne pas être "
            "statistiquement fiables. Encouragez l'usage par l'équipe pour améliorer "
            "la qualité des données."
        ),
        'reports.help.monthly.coverage.tooltip': 'Cliquez pour voir les détails des données qui alimentent ces métriques.',
        # PARTIE 3 : onglet Analysis
        'reports.help.analysis.heatmap.title': 'Lecture de la carte de chaleur',
        'reports.help.analysis.heatmap.body': (
            "Cette carte de chaleur montre combien de fois le travail passe d'une "
            "personne (ligne) à une autre (colonne).\n\n"
            "Comment la lire :\n"
            "- Couleur plus foncée = plus de transferts\n"
            "- Cellules diagonales = boucles internes (même personne sur étapes consécutives)\n"
            "- Cellules vides = aucun transfert entre ces personnes\n\n"
            "Ce qu'il faut chercher :\n"
            "- Ligne brillante = personne qui distribue à beaucoup d'autres (coordinateur)\n"
            "- Colonne brillante = personne qui reçoit beaucoup (goulot potentiel)\n"
            "- Diagonales denses = flux isolés\n"
            "- Schémas dispersés = collaboration saine"
        ),
        'reports.help.analysis.pairs.title': "À propos des paires d'interactions",
        'reports.help.analysis.pairs.body': (
            "Paires de personnes qui s'échangent fréquemment du travail dans les "
            "mêmes processus.\n\n"
            "Des comptes élevés indiquent :\n"
            "- Coordination étroite — généralement positif\n"
            "- Dépendance unique — risqué si l'une part\n"
            "- Équipes spécialisées — vérifiez si les transferts apportent de la valeur\n\n"
            "Cliquez sur 'Exemples' pour voir quels processus génèrent ces transferts."
        ),
        # PARTIE 4 : onglet KPI Dashboard
        'reports.help.kpi_dashboard.title': 'À propos du tableau de bord KPI',
        'reports.help.kpi_dashboard.body': (
            "Suivez les indicateurs de performance (KPI) dans le temps. Chaque "
            "ligne affiche le relevé d'une période pour une métrique.\n\n"
            "Flux de travail :\n"
            "1. Définissez les KPI dans la page Stratégie (onglet Cibles d'indicateurs)\n"
            "2. Enregistrez les relevés ici à chaque période de revue\n"
            "3. La colonne Écart montre la distance à la cible — négative = sous la cible\n\n"
            "Code couleur :\n"
            "- Lignes rouges : significativement sous la cible\n"
            "- Lignes blanches : à ou près de la cible\n"
            "- Lignes vertes : au-dessus de la cible"
        ),
        'reports.help.kpi_dashboard.filter_period.title': 'Filtre de période',
        'reports.help.kpi_dashboard.filter_period.body': (
            "Sélectionnez une période de reporting pour filtrer le tableau. "
            "Les périodes suivent le format AAAA-MM."
        ),
        'reports.help.kpi_dashboard.filter_metric.title': 'Filtre de métrique',
        'reports.help.kpi_dashboard.filter_metric.body': (
            "Filtre pour ne montrer que les relevés d'une métrique spécifique. "
            "Utile pour l'analyse de tendance."
        ),
        'reports.help.kpi_dashboard.record_button.title': 'Enregistrer un indicateur',
        'reports.help.kpi_dashboard.record_button.body': (
            "Ouvre un formulaire pour enregistrer un nouveau relevé KPI. Vous "
            "aurez besoin de : période, métrique, valeur réelle, et notes optionnelles."
        ),
        # PARTIE 5 : onglet Review Log
        'reports.help.review_log.title': 'À propos du journal des revues',
        'reports.help.review_log.body': (
            "Documente les revues de gouvernance périodiques tenues par l'équipe KM.\n\n"
            "Quoi enregistrer :\n"
            "- Revues trimestrielles de stratégie KM\n"
            "- Revues mensuelles des KPI\n"
            "- Audits de connaissances par département\n"
            "- Réunions de revue spéciales\n\n"
            "Pour chaque entrée, capturez : période, périmètre, réviseur, principaux constats.\n\n"
            "Ce journal fournit la traçabilité pour les audits et montre que la "
            "gouvernance est active."
        ),
        'reports.help.review_log.new_button.title': 'Nouvelle revue',
        'reports.help.review_log.new_button.body': (
            "Créez une nouvelle entrée dans le journal de revue. Il vous sera "
            "demandé : période, périmètre, principaux constats et actions issues "
            "de la revue."
        ),
        # PARTIE 6 : onglet Evidence Pack — vue d'ensemble
        'reports.help.evp.overview.title': 'À propos du dossier de preuves',
        'reports.help.evp.overview.body': (
            "Ceci est votre liste de contrôle de préparation à l'audit pour la "
            "conformité ISO 30401 (gestion des connaissances).\n\n"
            "Chaque exigence représente une preuve recherchée par les auditeurs. "
            "Cochez chaque élément à mesure qu'il est complété, et liez les "
            "documents justificatifs.\n\n"
            "Quand les 11 exigences sont satisfaites, votre système KM est prêt "
            "pour l'audit.\n\n"
            "Sauvegardez régulièrement votre progression — les éléments sont "
            "cochés un à un, pas tous en bloc."
        ),
        # PARTIE 6 : aide détaillée par exigence
        'reports.help.evp.scope_objectives.title': 'Périmètre et objectifs KM approuvés',
        'reports.help.evp.scope_objectives.body': (
            "Preuve requise : Documentation montrant que la direction a "
            "formellement approuvé votre stratégie KM, son périmètre et ses "
            "résultats cibles.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Document de stratégie KM signé\n"
            "- Procès-verbaux de conseil ou comité de pilotage approuvant la stratégie\n"
            "- Approbation par courriel de la direction\n"
            "- Document de stratégie avec signatures d'approbation\n\n"
            "Où trouver cela : page Stratégie → onglet Éditeur de stratégie → Activer la stratégie."
        ),
        'reports.help.evp.governance_raci.title': 'Rôles de gouvernance / matrice RACI + procès-verbaux',
        'reports.help.evp.governance_raci.body': (
            "Preuve requise : Une matrice RACI (Responsable, Approbateur, "
            "Consulté, Informé) pour les activités KM, plus les procès-verbaux "
            "d'au moins une revue de gouvernance récente.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Tableur de matrice RACI pour les activités KM\n"
            "- Procès-verbaux du comité de gouvernance\n"
            "- Organigramme avec rôles KM attribués\n"
            "- Responsabilités documentées des stewards / curateurs KM\n\n"
            "Où trouver cela : page Revue et approbation → onglet Réunions de gouvernance."
        ),
        'reports.help.evp.strategy.title': 'Stratégie KM avec objectifs mesurables et KPI',
        'reports.help.evp.strategy.body': (
            "Preuve requise : Une stratégie KM active avec au moins un objectif "
            "mesurable et un KPI par axe prioritaire.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Document de stratégie KM avec objectifs SMART\n"
            "- Liste des cibles d'indicateurs (avec valeurs cibles et dates)\n"
            "- Plan KM annuel avec résultats mesurables\n\n"
            "Où trouver cela : page Stratégie → onglet Cibles d'indicateurs."
        ),
        'reports.help.evp.inventory.title': 'Inventaire / registre des actifs de connaissance',
        'reports.help.evp.inventory.body': (
            "Preuve requise : Un registre ou une cartographie à jour des actifs "
            "de connaissance indiquant le type, le propriétaire, le statut et la "
            "cadence de revue.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Tableur ou base d'inventaire des connaissances\n"
            "- Carte / mind map des domaines de connaissance\n"
            "- Registre d'actifs avec métadonnées (type, propriétaire, sensibilité, date de revue)\n\n"
            "Où trouver cela : page Audit des connaissances ou liste des Actifs de connaissance."
        ),
        'reports.help.evp.bpmn_sop.title': 'Au moins un processus documenté (BPMN / SOP)',
        'reports.help.evp.bpmn_sop.body': (
            "Preuve requise : Au moins un processus métier documenté en BPMN ou "
            "SOP, avec tâches et acteurs cartographiés.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Diagramme de processus au format BPMN\n"
            "- Procédure opératoire standardisée (SOP)\n"
            "- Flux de travail étape par étape avec rôles attribués\n\n"
            "Où trouver cela : page Modèle → Assistant Processus ou page Visualisations."
        ),
        'reports.help.evp.capture.title': 'Capture de connaissances en cours',
        'reports.help.evp.capture.body': (
            "Preuve requise : Utilisation active de modèles de capture ou de "
            "l'assistant de capture, avec au moins un brouillon récent comme preuve.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Brouillons créés dans l'Assistant de Capture\n"
            "- Modèles d'articles de connaissance remplis\n"
            "- Modèles de revue après-action avec contenu\n\n"
            "Où trouver cela : Assistant de Capture ou Mes tâches → onglet Brouillons."
        ),
        'reports.help.evp.published.title': 'Au moins un actif de connaissance publié',
        'reports.help.evp.published.body': (
            "Preuve requise : Au moins un actif publié quel que soit son type — "
            "Article de connaissance, Décision d'architecture (ADR), SOP, FAQ, "
            "Revue après-action (AAR) ou Checklist.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Article de connaissance publié visible en recherche\n"
            "- ADR approuvé dans la bibliothèque de décisions\n"
            "- Checklist publiée dans la liste des actifs\n\n"
            "Où trouver cela : liste des Actifs de connaissance → filtre par statut 'Publié'."
        ),
        'reports.help.evp.validation.title': 'Preuves du flux de revue et validation',
        'reports.help.evp.validation.body': (
            "Preuve requise : Enregistrements montrant que les réviseurs ont été "
            "affectés, les revues complétées, et les résultats de validation "
            "captés pour au moins un actif.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Affectations de réviseurs visibles dans la file de validation\n"
            "- Décisions d'approbation / refus sur les actifs soumis\n"
            "- Commentaires et retours enregistrés durant la revue\n\n"
            "Où trouver cela : page Revue et approbation → onglet File de validation."
        ),
        'reports.help.evp.search.title': 'Preuves de recherche et de récupération',
        'reports.help.evp.search.body': (
            "Preuve requise : Journaux montrant que les utilisateurs cherchent et "
            "ouvrent des actifs, idéalement avec des retours d'utilité.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Entrées de journal de requêtes de recherche\n"
            "- Événements de clic depuis les résultats\n"
            "- Retours d'utilité (👍 / 👎) sur les articles de connaissance\n\n"
            "Où trouver cela : activité de la page Recherche et Reports & Evidence → "
            "Monthly Review (Taux de succès, Temps médian de récupération)."
        ),
        'reports.help.evp.kpi_actuals.title': 'KPI réels enregistrés contre les cibles',
        'reports.help.evp.kpi_actuals.body': (
            "Preuve requise : KPI réels enregistrés pour au moins une période, "
            "avec les cibles correspondantes.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Tableau des KPI réels avec période, cible et valeurs réelles\n"
            "- Relevés périodiques pour chaque métrique stratégique\n"
            "- Analyse des écarts entre réel et cible\n\n"
            "Où trouver cela : page Reports & Evidence → onglet Tableau de bord KPI."
        ),
        'reports.help.evp.monthly_review.title': 'Revue mensuelle complétée et consignée',
        'reports.help.evp.monthly_review.body': (
            "Preuve requise : Une entrée de revue mensuelle de gouvernance / KM "
            "complétée couvrant le périmètre, les décisions, les actions "
            "d'amélioration et les risques.\n\n"
            "Exemples de preuves acceptables :\n"
            "- Entrée du journal des revues avec périmètre et constats\n"
            "- Décisions et actions d'amélioration enregistrées\n"
            "- Risques et escalades documentés\n\n"
            "Où trouver cela : page Reports & Evidence → onglet Journal des revues → "
            "Nouvelle revue."
        ),
        # Evidence Pack — Traçabilité des éliminations (auto-vérifié)
        'reports.v2.evp.group.retention_disposal': 'Conservation et élimination (Annexe E)',
        'reports.v2.evp.disposal.title': 'Traçabilité des éliminations',
        'reports.v2.evp.disposal.action.view_register': 'Voir le registre des éliminations',
        'reports.v2.evp.disposal.help.tooltip': 'Ce que cette exigence couvre',
        'reports.v2.evp.disposal.badge.met': '✓ Satisfait',
        'reports.v2.evp.disposal.badge.partial': '△ Partiel',
        'reports.v2.evp.disposal.badge.missing': '✗ Manquant',
        'reports.v2.evp.disposal.detail.met_recent': '{recent} élimination(s) durant les 12 derniers mois · {audit} événement(s) DISPOSE dans le journal',
        'reports.v2.evp.disposal.detail.met_audit_only': 'Aucune entrée récente dans le registre, mais {audit} événement(s) DISPOSE enregistré(s) au journal',
        'reports.v2.evp.disposal.detail.partial': '{total} élimination(s) historique(s) ; aucune dans les 12 derniers mois — la pratique active a cessé',
        'reports.v2.evp.disposal.detail.missing': 'Aucune élimination trouvée dans le registre ni dans le journal d’audit',
        'reports.v2.evp.disposal.source_note': 'Auto-vérifié depuis la table disposal_register et le journal d’audit (action=DISPOSE).',
        'reports.help.evp.disposal_traceability.title': 'Traçabilité des éliminations',
        'reports.help.evp.disposal_traceability.body': (
            "L’élimination de documents publics doit être auditable, conformément "
            "à l’Annexe E et à la norme ISO 27001 §A.8.10. L’Evidence Pack vérifie "
            "que le registre des éliminations est utilisé activement (entrées "
            "dans les 12 derniers mois) et que les éliminations sont enregistrées "
            "dans le journal d’audit.\n\n"
            "Logique du statut :\n"
            "- Satisfait — au moins une entrée dans le registre des éliminations "
            "durant les 12 derniers mois OU au moins un événement DISPOSE dans le "
            "journal d’audit.\n"
            "- Partiel — des éliminations historiques existent mais aucune dans "
            "les 12 derniers mois (la pratique active a cessé).\n"
            "- Manquant — aucun enregistrement d’élimination nulle part.\n\n"
            "Sources de données :\n"
            "- Table disposal_register (enregistrements formels d’élimination "
            "avec approbateur et motif)\n"
            "- audit_log filtré par action='DISPOSE' (chaque élimination émet "
            "une entrée DISPOSE dans le journal d’audit)\n\n"
            "Où trouver cela : Administration → onglet Registre des éliminations."
        ),
        'sharing.intro.title': 'Partage et culture',
        'sharing.intro.subtitle': "Construisez une culture de partage des connaissances. Gérez l'intégration, les routines de contribution, les communautés de pratique, les retours et la reconnaissance.",
        'governance.intro.title': 'Revue et approbation',
        'governance.intro.subtitle': 'Examinez les éléments soumis, approuvez les publications, suivez les revues périodiques et enregistrez les décisions de gouvernance.',
        'governance.validation.empty': 'Aucun élément en attente de revue. Toutes les soumissions ont été traitées.',
        'governance.review.empty': 'Aucune revue périodique planifiée. Les éléments publiés avec des fréquences de revue apparaîtront ici.',
        'governance.decisions.empty': 'Aucune décision de gouvernance enregistrée. Enregistrez les décisions pour maintenir une traçabilité.',
        'governance.meetings.empty': 'Aucune réunion de gouvernance enregistrée.',
        'governance.raci.intro': 'La matrice RACI définit qui est Responsable, Approbateur, Consulté et Informé pour chaque activité KM.',
        'admin.intro.title': 'Administration',
        'admin.intro.subtitle': "Gérez les membres de l'équipe, consultez l'activité du système, configurez les paramètres, suivez l'élimination des actifs et surveillez la sécurité.",
        'admin.audit.empty': "Aucune activité enregistrée. Les actions système apparaîtront ici au fur et à mesure de l'utilisation.",
        'admin.disposal.empty': 'Aucune élimination enregistrée. Lorsque des actifs retirés seront éliminés, les enregistrements apparaîtront ici.',
        'admin.security.access_log.empty': "Aucun événement d'accès enregistré. L'accès aux éléments confidentiels et restreints est enregistré automatiquement.",
        'admin.security.legal.empty': 'Aucune décision juridique enregistrée. Les décisions de publication et de communication apparaîtront ici.',
        'admin.employees.intro': "Gérez les membres de l'équipe, attribuez les rôles et configurez les groupes d'accès.",
        'strategy.intro.title': 'Stratégie KM',
        'strategy.intro.subtitle': 'Définissez les objectifs, priorisez les domaines de connaissance, planifiez votre feuille de route et suivez les cibles de performance.',
        'framework.badge.info': 'Info',
        'framework.badge.good': 'Bon',
        'framework.badge.warning': 'Alerte',
        'framework.badge.action': 'Action requise',
        'framework.needs_attention': 'Point de vigilance : —',
        'framework.recommendation': 'Recommandation : —',
        'framework.action.open': 'Ouvrir',
        'framework.action.secondary': 'Action 2',
        'framework.action.open_relevant': 'Ouvrir la page associée',
        'home.link.open_knowledge_assets': 'Ouvrir les actifs de connaissance',
        'home.link.open_process_form': 'Ouvrir Modélisation → Formulaire de processus',
        'home.link.open_sharing': 'Ouvrir Partage et culture',
        'common.action.save': 'Enregistrer',
        'common.action.cancel': 'Annuler',
        'common.action.add': 'Ajouter',
        'common.action.update': 'Mettre à jour',
        'common.action.delete': 'Supprimer',
        'common.action.refresh': 'Actualiser',
        'common.action.close': 'Fermer',
        'common.yes': 'Oui',
        'common.no': 'Non',
        'common.label.resolution': 'Résolution',
        'common.error.admin_only': 'Seuls les administrateurs peuvent effectuer cette action.',
        'common.dialog.validation_title': 'Validation',
        'common.dialog.input_title': 'Saisie',
        'common.dialog.confirm_title': 'Confirmation',
        'common.dialog.warning_title': 'Avertissement',
        'common.dialog.info_title': 'Information',
        'common.dialog.error_title': 'Erreur',
        'common.weekday.short.mo': 'Lu',
        'common.weekday.short.tu': 'Ma',
        'common.weekday.short.we': 'Me',
        'common.weekday.short.th': 'Je',
        'common.weekday.short.fr': 'Ve',
        'common.weekday.short.sa': 'Sa',
        'common.weekday.short.su': 'Di',
        'common.msg.request_access_group': "Contactez l’administrateur pour vous ajouter au groupe d’accès : {group}",
        'common.field.name': 'Nom',
        'common.field.name_colon': 'Nom :',
        'common.field.position': 'Fonction',
        'common.field.position_colon': 'Fonction :',
        'common.field.role': 'Rôle',
        'common.field.role_colon': 'Rôle :',
        'process.field.department_plain': 'Département',
        'process.field.institution_plain': 'Institution',
        'process.field.status': 'État :',
        'process.field.version': 'Version :',
        'process.field.owner': 'Propriétaire :',
        'process.field.validator': 'Validateur :',
        'process.field.effective_date': "Date d'effet (AAAA-MM-JJ) :",
        'process.field.review_frequency': 'Fréquence de revue (mois) :',
        'process.field.next_review_date': 'Date de prochaine révision :',
        'process.field.institution': 'Institution :',
        'process.field.department': 'Département :',
        'process.field.classification': 'Classification :',
        'process.field.access_group': "Groupe d'accès :",
        'employees.title': 'Employés',
        'employees.details': "Détails de l'employé",
        'employees.access_groups': "Groupes d'accès (séparés par des virgules) :",
        'employees.permission.add': 'Seul un administrateur peut ajouter des employés.',
        'employees.permission.update': 'Seul un administrateur peut modifier des employés.',
        'employees.permission.delete': 'Seul un administrateur peut supprimer des employés.',
        'employees.validation.name_required': 'Le nom est requis.',
        'employees.confirm.delete': "Supprimer l'employé ?",
        'task_editor.title.edit': 'Modifier la tâche',
        'task_editor.title.add': 'Ajouter une tâche',
        'task_editor.field.employee': 'Employé :',
        'task_editor.field.category': 'Catégorie :',
        'task_editor.field.subtype': 'Sous-type :',
        'task_editor.field.classification': 'Classification :',
        'task_editor.field.access_group': "Groupe d'accès :",
        'task_editor.field.label': 'Libellé :',
        'task_editor.validation.label_required': 'Le libellé de la tâche est requis.',
        'task_editor.validation.access_group_required': "Le groupe d'accès est requis pour Confidentiel/Restreint.",
        'common.msg.action_unavailable': "Cette action n'est pas disponible actuellement.",
        'common.msg.action_unavailable_with_name': 'L’action « {action} » est indisponible. {detail}',
        'common.msg.stale_action': 'L’action « {action} » est indisponible car cet élément a changé. Actualisez et réessayez.',
        'common.msg.item_missing': "{kind} #{entity_id} n'est plus disponible. Actualisez et réessayez.",
        'common.msg.access_denied_detail': "Vous n'avez pas accès à cet élément.",
        'common.msg.access_denied': 'Accès refusé. {detail}',
        'user_guide.title': "Guide d'utilisation",
        'user_guide.subtitle': "Guide intégré selon le rôle pour comprendre le système, le cycle de vie et les prochaines actions.",
        'user_guide.refresh': 'Actualiser le guide',
        'user_guide.section1.title': "1) Ce qu'est cette application",
        'user_guide.section1.p1': "Cette application est un espace gouverné de gestion des connaissances et des processus.",
        'user_guide.section1.p2': "Elle relie la rédaction, la gouvernance, la consultation et la traçabilité.",
        'user_guide.section1.p3': 'Vous agissez actuellement en tant que {role}, ce guide met donc en avant les actions liées à ce rôle.',
        'user_guide.section2.title': '2) Votre rôle actuel',
        'user_guide.section2.current_role': 'Rôle actif actuel : {role}',
        'user_guide.section3.title': '3) Ce que vous pouvez faire (et ne pas faire)',
        'user_guide.section3.can': 'Vous pouvez',
        'user_guide.section3.cannot': 'Vous ne pouvez pas',
        'user_guide.section4.title': '4) Pages disponibles et signification',
        'user_guide.section4.intro': 'Voici les pages de premier niveau disponibles pour votre rôle actif.',
        'user_guide.section5.title': '5) Fonctionnement du workflow principal',
        'user_guide.section5.intro': 'Cycle principal : Brouillon → En validation → Publié, avec boucles de corrections et de nouvelle version.',
        'user_guide.section5.role_emphasis': 'Point de focus workflow pour {role} :',
        'user_guide.section6.title': '6) Concepts importants',
        'user_guide.section7.title': '7) Guide pratique pour votre rôle',
        'user_guide.section7.queues': 'Files et surfaces à surveiller en priorité :',
        'user_guide.section7.steps': 'Étapes pratiques :',
        'user_guide.section8.title': '8) Où commencer — actions recommandées',
        'user_guide.section8.intro': 'Utilisez ces liens rapides pour ouvrir les pages pertinentes pour votre rôle.',
        'user_guide.page.home': "Vue d'ensemble opérationnelle avec indicateurs, alertes et actions rapides.",
        'user_guide.page.framework': 'Carte du cycle de vie capture/gouvernance/usage/revue/amélioration.',
        'user_guide.page.user_guide': 'Guide contextuel et explications de cycle de vie.',
        'user_guide.page.knowledge_audit': 'Analyse des écarts et recommandations de gouvernance.',
        'user_guide.page.my_work': 'Files de travail et handoffs selon le rôle.',
        'user_guide.page.model': 'Espace de modélisation et maintenance du contenu.',
        'user_guide.page.visualize': 'Vues de lecture des contenus publiés.',
        'user_guide.page.insights': 'Rapports analytiques qualité/usage/gouvernance.',
        'user_guide.page.search': 'Espace de recherche des éléments accessibles.',
        'user_guide.page.governance': 'Validation et revues périodiques.',
        'user_guide.page.admin': 'Pilotage des preuves d’audit et des paramètres.',
        'user_guide.page.strategy': 'Planification stratégique KM et feuille de route.',
        'user_guide.page.sharing': 'Partage, onboarding, routines et reconnaissance.',
        'user_guide.page.generic': 'Cette page prend en charge des opérations de cycle de vie selon le rôle.',
        'user_guide.lifecycle.1.name': 'Brouillon', 'user_guide.lifecycle.1.desc': 'Contenu en cours avant décision de gouvernance.',
        'user_guide.lifecycle.2.name': 'En validation', 'user_guide.lifecycle.2.desc': 'Validation par le reviewer avant publication.',
        'user_guide.lifecycle.3.name': 'Publié', 'user_guide.lifecycle.3.desc': 'Référence approuvée pour usage opérationnel.',
        'user_guide.lifecycle.4.name': 'Demande de corrections', 'user_guide.lifecycle.4.desc': 'Boucle de retour pour corriger et resoumettre.',
        'user_guide.lifecycle.5.name': 'Nouvelle version / révision', 'user_guide.lifecycle.5.desc': 'Amélioration contrôlée d’une base publiée.',
        'user_guide.lifecycle.6.name': 'Revue périodique', 'user_guide.lifecycle.6.desc': 'Contrôle planifié de fraîcheur du contenu publié.',
        'user_guide.concept.1.name': 'Processus', 'user_guide.concept.1.desc': 'Workflow opérationnel structuré avec métadonnées.',
        'user_guide.concept.2.name': 'Actif de connaissance', 'user_guide.concept.2.desc': 'Contenu de connaissance réutilisable.',
        'user_guide.concept.3.name': 'File de validation', 'user_guide.concept.3.desc': 'Éléments en attente de décision pré-publication.',
        'user_guide.concept.4.name': 'Calendrier de revue', 'user_guide.concept.4.desc': 'File de revue périodique des contenus publiés.',
        'user_guide.concept.5.name': 'Mon travail', 'user_guide.concept.5.desc': 'Files d’actions personnalisées par rôle.',
        'user_guide.concept.6.name': 'Favoris', 'user_guide.concept.6.desc': 'Accès rapide aux éléments consultés souvent.',
        'user_guide.concept.7.name': 'Preuves / Chronologie', 'user_guide.concept.7.desc': 'Traçabilité des actions du cycle de vie.',
        'user_guide.concept.8.name': "Restrictions d'accès", 'user_guide.concept.8.desc': 'Contrôles de visibilité et d’actions.',
        'user_guide.concept.9.name': 'Qui agit ensuite', 'user_guide.concept.9.desc': 'Rôle attendu pour la prochaine action.',
        'user_guide.concept.10.name': 'Pourquoi cette page', 'user_guide.concept.10.desc': 'Rend les décisions explicables et auditables.',
        'user_guide.role.viewer.intro': 'En tant que Lecteur, votre mission est de trouver la connaissance approuvée et de l’utiliser en sécurité.',
        'user_guide.role.viewer.can_do.1': 'Rechercher et ouvrir le contenu publié accessible.',
        'user_guide.role.viewer.can_do.2': 'Utiliser Visualisation pour comprendre flux et dépendances.',
        'user_guide.role.viewer.can_do.3': 'Utiliser Mon travail pour les favoris et éléments récents.',
        'user_guide.role.viewer.can_do.4': 'Utiliser Analyse pour les tendances globales.',
        'user_guide.role.viewer.cannot_do.1': 'Créer ou modifier des brouillons.',
        'user_guide.role.viewer.cannot_do.2': 'Approuver la publication ou demander des changements de gouvernance.',
        'user_guide.role.viewer.cannot_do.3': 'Accéder aux paramètres administrateur.',
        'user_guide.role.viewer.workflows.1': 'Consulter les références publiées et vérifier leur utilité opérationnelle.',
        'user_guide.role.viewer.workflows.2': 'Escalader les informations manquantes/obsolètes vers Éditeurs ou Validateurs.',
        'user_guide.role.viewer.queues.1': 'Résultats de recherche et vues de lecture Visualisation.',
        'user_guide.role.viewer.queues.2': 'Favoris et récents dans Mon travail.',
        'user_guide.role.viewer.queues.3': 'Rapports Analyse pour le contexte de consultation.',
        'user_guide.role.viewer.how_to.1': 'Commencez dans Recherche avec des termes liés à la tâche.',
        'user_guide.role.viewer.how_to.2': 'Ouvrez les vues de lecture pour comprendre la séquence et les responsabilités.',
        'user_guide.role.viewer.how_to.3': 'Ajoutez les éléments fréquents en favoris pour gagner du temps.',
        'user_guide.role.viewer.next_links.1.label': 'Ouvrir Recherche',
        'user_guide.role.viewer.next_links.1.page': 'Search',
        'user_guide.role.viewer.next_links.1.tab': '',
        'user_guide.role.viewer.next_links.2.label': 'Ouvrir Visualisation',
        'user_guide.role.viewer.next_links.2.page': 'Visualize',
        'user_guide.role.viewer.next_links.2.tab': 'Process Read',
        'user_guide.role.viewer.next_links.3.label': 'Ouvrir Mon travail',
        'user_guide.role.viewer.next_links.3.page': 'My Work',
        'user_guide.role.viewer.next_links.3.tab': '',
        'user_guide.role.editor.intro': 'En tant qu’Éditeur, votre mission est de rédiger des brouillons et de les amener à un état prêt pour la révision.',
        'user_guide.role.editor.can_do.1': 'Créer et modifier des brouillons de Processus, RAD et Actifs de connaissances.',
        'user_guide.role.editor.can_do.2': 'Soumettre les brouillons pour révision lorsqu’ils satisfont aux critères de qualité.',
        'user_guide.role.editor.can_do.3': 'Traiter les changements demandés par les Validateurs.',
        'user_guide.role.editor.can_do.4': 'Utiliser les Assistants de capture et de processus pour accélérer la rédaction.',
        'user_guide.role.editor.cannot_do.1': 'Approuver ou publier du contenu (responsabilité du Validateur).',
        'user_guide.role.editor.cannot_do.2': 'Marquer des éléments comme périodiquement révisés.',
        'user_guide.role.editor.cannot_do.3': 'Accéder aux paramètres administrateur ou aux contrôles de déploiement.',
        'user_guide.role.editor.how_to.1': 'Ouvrir Mon travail pour voir les brouillons qui vous sont assignés.',
        'user_guide.role.editor.how_to.2': 'Utiliser le Formulaire de processus pour renseigner les métadonnées, puis soumettre pour révision.',
        'user_guide.role.editor.how_to.3': 'Traiter d’abord les éléments avec changements demandés pour débloquer les Validateurs.',
        'user_guide.role.editor.queues.1': 'Mes brouillons et éléments avec changements demandés.',
        'user_guide.role.editor.queues.2': 'Assistants de capture et de processus pour nouveau contenu.',
        'user_guide.role.editor.queues.3': 'Santé du cadre pour surveiller la qualité des brouillons.',
        'user_guide.role.editor.workflows.1': 'Brouillon → combler les lacunes de métadonnées → soumettre pour révision.',
        'user_guide.role.editor.workflows.2': 'Traiter rapidement les changements demandés pour maintenir le flux.',
        'user_guide.role.editor.next_links.1.label': 'Ouvrir Mon travail',
        'user_guide.role.editor.next_links.1.page': 'My Work',
        'user_guide.role.editor.next_links.1.tab': '',
        'user_guide.role.editor.next_links.2.label': 'Ouvrir Formulaire de processus',
        'user_guide.role.editor.next_links.2.page': 'Model',
        'user_guide.role.editor.next_links.2.tab': 'Process Form',
        'user_guide.role.editor.next_links.3.label': 'Ouvrir l’Assistant de capture',
        'user_guide.role.editor.next_links.3.page': 'Model',
        'user_guide.role.editor.next_links.3.tab': 'Capture Wizard',
        'user_guide.role.reviewer.intro': 'En tant que Validateur, votre mission est de valider la qualité et de gouverner la publication du contenu.',
        'user_guide.role.reviewer.can_do.1': 'Approuver ou publier les brouillons satisfaisant aux critères de qualité.',
        'user_guide.role.reviewer.can_do.2': 'Demander des modifications lorsque les brouillons nécessitent une révision.',
        'user_guide.role.reviewer.can_do.3': 'Marquer les éléments publiés comme périodiquement révisés.',
        'user_guide.role.reviewer.can_do.4': 'Inspecter les preuves et les chronologies de cycle de vie pour la traçabilité.',
        'user_guide.role.reviewer.cannot_do.1': 'Rédiger des brouillons de zéro (responsabilité de l’Éditeur).',
        'user_guide.role.reviewer.cannot_do.2': 'Modifier les attributions de rôles ou les paramètres administrateur.',
        'user_guide.role.reviewer.cannot_do.3': 'Gérer les déploiements.',
        'user_guide.role.reviewer.how_to.1': 'Ouvrir Réviser & Approuver pour trier la file de validation.',
        'user_guide.role.reviewer.how_to.2': 'Approuver, demander des modifications ou publier selon les critères de qualité.',
        'user_guide.role.reviewer.how_to.3': 'Utiliser le calendrier de révision pour rattraper les éléments en retard.',
        'user_guide.role.reviewer.queues.1': 'File de validation dans Réviser & Approuver.',
        'user_guide.role.reviewer.queues.2': 'Calendrier de révision périodique pour les éléments publiés.',
        'user_guide.role.reviewer.queues.3': 'Santé du cadre pour les signaux de gouvernance.',
        'user_guide.role.reviewer.workflows.1': 'Valider les métadonnées, la portée et la qualité du contenu avant la publication.',
        'user_guide.role.reviewer.workflows.2': 'Planifier et compléter les révisions périodiques pour maintenir des références à jour.',
        'user_guide.role.reviewer.next_links.1.label': 'Ouvrir Réviser & Approuver',
        'user_guide.role.reviewer.next_links.1.page': 'Governance',
        'user_guide.role.reviewer.next_links.1.tab': '',
        'user_guide.role.reviewer.next_links.2.label': 'Ouvrir Santé du cadre',
        'user_guide.role.reviewer.next_links.2.page': 'Framework Health',
        'user_guide.role.reviewer.next_links.2.tab': '',
        'user_guide.role.reviewer.next_links.3.label': 'Ouvrir Mon travail',
        'user_guide.role.reviewer.next_links.3.page': 'My Work',
        'user_guide.role.reviewer.next_links.3.tab': '',
        'user_guide.role.admin.intro': 'En tant qu’Administrateur, votre mission est de configurer le système et de maintenir la gouvernance en bon ordre.',
        'user_guide.role.admin.can_do.1': 'Gérer les utilisateurs, rôles et politiques d’accès.',
        'user_guide.role.admin.can_do.2': 'Configurer les paramètres système et le déploiement.',
        'user_guide.role.admin.can_do.3': 'Auditer les connaissances et consulter tous les signaux de gouvernance.',
        'user_guide.role.admin.can_do.4': 'Remplacer ou débloquer des éléments lorsque la politique le permet.',
        'user_guide.role.admin.cannot_do.1': 'Contourner les pistes d’audit basées sur les rôles.',
        'user_guide.role.admin.cannot_do.2': 'Sauter les états de cycle de vie pour les entités gouvernées.',
        'user_guide.role.admin.cannot_do.3': 'Modifier du contenu sans laisser de trace.',
        'user_guide.role.admin.how_to.1': 'Ouvrir Administration pour gérer les utilisateurs et rôles.',
        'user_guide.role.admin.how_to.2': 'Utiliser Déploiement pour gérer les environnements et versions.',
        'user_guide.role.admin.how_to.3': 'Exécuter l’Audit des connaissances régulièrement pour repérer les angles morts.',
        'user_guide.role.admin.queues.1': 'Page Administration pour la gestion des utilisateurs, rôles et politiques.',
        'user_guide.role.admin.queues.2': 'Déploiement pour les contrôles d’environnement et de version.',
        'user_guide.role.admin.queues.3': 'Audit des connaissances et Santé du cadre pour les signaux système globaux.',
        'user_guide.role.admin.workflows.1': 'Maintenir les correspondances utilisateurs/rôles et les politiques d’accès.',
        'user_guide.role.admin.workflows.2': 'Surveiller la santé du cadre et débloquer les problèmes systémiques.',
        'user_guide.role.admin.next_links.1.label': 'Ouvrir Administration',
        'user_guide.role.admin.next_links.1.page': 'Admin',
        'user_guide.role.admin.next_links.1.tab': '',
        'user_guide.role.admin.next_links.2.label': 'Ouvrir Déploiement',
        'user_guide.role.admin.next_links.2.page': 'Deployment',
        'user_guide.role.admin.next_links.2.tab': '',
        'user_guide.role.admin.next_links.3.label': 'Ouvrir Audit des connaissances',
        'user_guide.role.admin.next_links.3.page': 'Knowledge Audit',
        'user_guide.role.admin.next_links.3.tab': '',
        'user_guide.v2.title': "Guide d'utilisation",
        'user_guide.v2.subtitle': 'Tout ce qu’il vous faut pour utiliser ProcessKMS efficacement.',
        'user_guide.v2.welcome.title': '\U0001F4D6  Bienvenue dans ProcessKMS',
        'user_guide.v2.welcome.p1': "ProcessKMS aide votre organisation à capturer, organiser et partager les connaissances institutionnelles pour qu'elles ne restent pas enfermées dans la tête des gens, dans des emails dispersés ou des archives papier.",
        'user_guide.v2.welcome.p2': "Que vous documentiez un processus, enregistriez une décision ou partagiez des retours d'expérience — cette application vous guide étape par étape.",
        'user_guide.v2.welcome.p3': "Pas besoin d'être expert en gestion des connaissances. L'application gère la structure ; vous vous concentrez sur le contenu.",
        'user_guide.v2.lifecycle.title': '\U0001F504  Le cycle de vie des connaissances',
        'user_guide.v2.lifecycle.intro': "ProcessKMS suit un cycle en six étapes. C'est le parcours que les connaissances de votre organisation parcourent, depuis leur identification jusqu'à leur amélioration continue.",
        'user_guide.v2.lifecycle.step.1.icon': '\U0001F50E',
        'user_guide.v2.lifecycle.step.1.name': 'Audit des connaissances',
        'user_guide.v2.lifecycle.step.1.desc': "D'abord, vous évaluez ce que votre organisation sait — et ce qu'elle ignore. L'audit identifie les connaissances critiques, les lacunes existantes et les risques liés à la dépendance envers quelques personnes clés.",
        'user_guide.v2.lifecycle.step.2.icon': '\U0001F3AF',
        'user_guide.v2.lifecycle.step.2.name': 'Stratégie',
        'user_guide.v2.lifecycle.step.2.desc': "Ensuite, vous fixez la direction. Quelles connaissances comptent le plus ? Qui est responsable ? Quelle est la feuille de route ? La stratégie transforme les conclusions de l'audit en plan d'action.",
        'user_guide.v2.lifecycle.step.3.icon': '✏️',
        'user_guide.v2.lifecycle.step.3.name': 'Capture',
        'user_guide.v2.lifecycle.step.3.desc': "C'est ici que la connaissance devient tangible. Vous documentez les procédures, rédigez les fiches de décision, capturez les retours d'expérience. Le savoir-faire tacite devient un actif explicite et réutilisable.",
        'user_guide.v2.lifecycle.step.4.icon': '\U0001F4C2',
        'user_guide.v2.lifecycle.step.4.name': 'Répertoire',
        'user_guide.v2.lifecycle.step.4.desc': 'Les connaissances capturées doivent être trouvables. Le répertoire organise tout avec métadonnées, classification et recherche — pour que les gens trouvent ce dont ils ont besoin en quelques secondes, pas en quelques heures.',
        'user_guide.v2.lifecycle.step.5.icon': '\U0001F91D',
        'user_guide.v2.lifecycle.step.5.name': 'Partage',
        'user_guide.v2.lifecycle.step.5.desc': "La connaissance n'a de valeur que lorsqu'elle est utilisée. Les communautés de pratique, les routines d'intégration et les mécanismes de reconnaissance font du partage une part naturelle du travail quotidien.",
        'user_guide.v2.lifecycle.step.6.icon': '\U0001F4C8',
        'user_guide.v2.lifecycle.step.6.name': 'Amélioration',
        'user_guide.v2.lifecycle.step.6.desc': "Enfin, vous mesurez ce qui fonctionne, identifiez ce qui ne fonctionne pas et améliorez en continu. Les indicateurs de performance et les cycles de revue maintiennent le système en bonne santé dans le temps.",
        'user_guide.v2.role.title': '\U0001F464  Votre rôle dans le système',
        'user_guide.v2.role.viewer.banner': 'Vous êtes Lecteur',
        'user_guide.v2.role.viewer.can_title': 'En tant que Lecteur, vous pouvez :',
        'user_guide.v2.role.viewer.can.1': '✓ Parcourir et rechercher les connaissances publiées',
        'user_guide.v2.role.viewer.can.2': '✓ Consulter les processus, articles, décisions et procédures',
        'user_guide.v2.role.viewer.can.3': '✓ Mettre en favori les éléments pour un accès rapide',
        'user_guide.v2.role.viewer.can.4': '✓ Donner votre avis sur ce qui est utile',
        'user_guide.v2.role.viewer.cannot_title': 'Vous ne pouvez pas :',
        'user_guide.v2.role.viewer.cannot.1': '✗ Créer ou modifier du contenu',
        'user_guide.v2.role.viewer.cannot.2': '✗ Approuver les publications',
        'user_guide.v2.role.viewer.cannot.3': "✗ Accéder aux fonctions de gouvernance ou d'administration",
        'user_guide.v2.role.viewer.start': 'Meilleur point de départ : Cliquez sur « Recherche » dans la barre latérale pour trouver ce dont vous avez besoin.',
        'user_guide.v2.role.editor.banner': 'Vous êtes Éditeur',
        'user_guide.v2.role.editor.can_title': "En tant qu'Éditeur, vous pouvez :",
        'user_guide.v2.role.editor.can.1': '✓ Créer de nouveaux processus et actifs de connaissance',
        'user_guide.v2.role.editor.can.2': '✓ Modifier vos propres brouillons',
        'user_guide.v2.role.editor.can.3': '✓ Soumettre votre travail pour validation',
        'user_guide.v2.role.editor.can.4': "✓ Utiliser l'Assistant de capture et l'Assistant processus",
        'user_guide.v2.role.editor.can.5': '✓ Parcourir tout le contenu publié',
        'user_guide.v2.role.editor.can.6': '✓ Voir votre travail dans Mes Tâches',
        'user_guide.v2.role.editor.cannot_title': 'Vous ne pouvez pas :',
        'user_guide.v2.role.editor.cannot.1': '✗ Approuver les publications (seuls les Validateurs/Administrateurs le peuvent)',
        'user_guide.v2.role.editor.cannot.2': '✗ Retirer ou supprimer des éléments publiés',
        'user_guide.v2.role.editor.cannot.3': '✗ Gérer les utilisateurs ou les paramètres système',
        'user_guide.v2.role.editor.start': "Meilleur point de départ : Essayez l'« Assistant de capture » pour créer votre premier article.",
        'user_guide.v2.role.reviewer.banner': 'Vous êtes Validateur',
        'user_guide.v2.role.reviewer.can_title': 'En tant que Validateur, vous pouvez :',
        'user_guide.v2.role.reviewer.can.1': "✓ Tout ce qu'un Éditeur peut faire",
        'user_guide.v2.role.reviewer.can.2': '✓ Approuver ou rejeter les éléments soumis',
        'user_guide.v2.role.reviewer.can.3': '✓ Demander des modifications avec commentaires',
        'user_guide.v2.role.reviewer.can.4': '✓ Effectuer des revues périodiques du contenu publié',
        'user_guide.v2.role.reviewer.can.5': "✓ Accéder à l'Audit des connaissances",
        'user_guide.v2.role.reviewer.can.6': '✓ Enregistrer les décisions de gouvernance et les réunions',
        'user_guide.v2.role.reviewer.cannot_title': 'Vous ne pouvez pas :',
        'user_guide.v2.role.reviewer.cannot.1': '✗ Gérer les utilisateurs ou les paramètres système',
        'user_guide.v2.role.reviewer.cannot.2': '✗ Supprimer définitivement des enregistrements',
        'user_guide.v2.role.reviewer.start': 'Meilleur point de départ : Cliquez sur « Valider et approuver » pour voir les éléments en attente de votre décision.',
        'user_guide.v2.role.admin.banner': 'Vous êtes Administrateur',
        'user_guide.v2.role.admin.can_title': "En tant qu'Administrateur, vous avez un accès complet :",
        'user_guide.v2.role.admin.can.1': "✓ Toutes les capacités d'Éditeur et de Validateur",
        'user_guide.v2.role.admin.can.2': "✓ Gérer les membres d'équipe et les groupes d'accès",
        'user_guide.v2.role.admin.can.3': "✓ Consulter les journaux d'audit système",
        'user_guide.v2.role.admin.can.4': "✓ Configurer les paramètres de l'application",
        'user_guide.v2.role.admin.can.5': "✓ Suivre la mise au rebut des actifs et l'accès de sécurité",
        'user_guide.v2.role.admin.can.6': '✓ Surveiller le déploiement et la maturité',
        'user_guide.v2.role.admin.start': "Meilleur point de départ : Configurez votre équipe dans « Administration → Employés ».",
        'user_guide.v2.quickstart.title': '\U0001F680  Démarrage rapide — Tâches courantes',
        'user_guide.v2.quickstart.task.find.title': '\U0001F50D  Trouver un article de connaissance',
        'user_guide.v2.quickstart.task.find.step.1': '1. Cliquez sur « Recherche » dans la barre latérale',
        'user_guide.v2.quickstart.task.find.step.2': '2. Saisissez un mot-clé lié à ce que vous cherchez',
        'user_guide.v2.quickstart.task.find.step.3': "3. Cliquez sur un résultat pour l'ouvrir",
        'user_guide.v2.quickstart.task.find.step.4': "4. Indiquez s'il est utile ou non pour aider les autres",
        'user_guide.v2.quickstart.task.process.title': '⚙️  Créer votre premier processus',
        'user_guide.v2.quickstart.task.process.step.1': '1. Cliquez sur « Assistant processus » dans la barre latérale',
        'user_guide.v2.quickstart.task.process.step.2': '2. Étape 1 — Bases : saisissez le nom, la description et la catégorie',
        'user_guide.v2.quickstart.task.process.step.3': "3. Étape 2 — Gouvernance : attribuez le propriétaire, le validateur et la date d'effet",
        'user_guide.v2.quickstart.task.process.step.4': "4. Étape 3 — Tâches : ajoutez chaque étape du processus avec l'acteur responsable",
        'user_guide.v2.quickstart.task.process.step.5': "5. Étape 4 — Contrôle qualité : vérifiez l'exhaustivité",
        'user_guide.v2.quickstart.task.process.step.6': '6. Étape 5 — Confirmer : enregistrez en brouillon, puis cliquez sur « Enregistrer et soumettre » quand vous êtes prêt',
        'user_guide.v2.quickstart.task.capture.title': '\U0001F4DD  Capturer un actif de connaissance',
        'user_guide.v2.quickstart.task.capture.step.1': '1. Cliquez sur « Assistant de capture »',
        'user_guide.v2.quickstart.task.capture.step.2': '2. Choisissez le type qui correspond à votre contenu :',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.1': '• Article de connaissance — informations générales',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.2': '• Fiche de décision — choix importants et justifications',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.3': '• Procédure standard — modes opératoires étape par étape',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.4': '• FAQ — questions et réponses courantes',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.5': '• Liste de contrôle — listes de vérification ou de conformité',
        'user_guide.v2.quickstart.task.capture.step.2.bullet.6': "• Retours d'expérience — enseignements après action",
        'user_guide.v2.quickstart.task.capture.step.3': '3. Remplissez les champs titre et contenu',
        'user_guide.v2.quickstart.task.capture.step.4': '4. Définissez la gouvernance : propriétaire, validateur, classification',
        'user_guide.v2.quickstart.task.capture.step.5': '5. Soumettez une fois terminé',
        'user_guide.v2.quickstart.task.review.title': '✅  Valider et approuver les éléments',
        'user_guide.v2.quickstart.task.review.step.1': '1. Cliquez sur « Valider et approuver » dans la barre latérale',
        'user_guide.v2.quickstart.task.review.step.2': "2. Ouvrez l'onglet « File de validation »",
        'user_guide.v2.quickstart.task.review.step.3': '3. Cliquez sur un élément pour voir ses détails',
        'user_guide.v2.quickstart.task.review.step.4': '4. Cliquez sur « Approuver la publication » si prêt, ou « Demander des modifications » avec commentaires',
        'user_guide.v2.quickstart.task.track.title': "\U0001F4CA  Suivre la performance de l'équipe",
        'user_guide.v2.quickstart.task.track.step.1': '1. Cliquez sur « Rapports » dans la barre latérale',
        'user_guide.v2.quickstart.task.track.step.2': '2. Consultez le tableau de bord KPI pour les chiffres actuels',
        'user_guide.v2.quickstart.task.track.step.3': '3. Consultez la revue mensuelle pour les tendances et recommandations',
        'user_guide.v2.quickstart.task.track.step.4': '4. Ouvrez le dossier de preuves pour voir la préparation à un audit',
        'user_guide.v2.status.title': '\U0001F4CB  Comprendre les statuts et le cycle de vie',
        'user_guide.v2.status.intro': "Chaque processus et actif de connaissance passe par quatre états. Comprendre ces états vous aide à savoir ce que vous pouvez faire à chaque étape.",
        'user_guide.v2.status.draft.name': 'Brouillon',
        'user_guide.v2.status.draft.desc': "L'auteur travaille encore dessus. Les éditeurs peuvent modifier leurs propres brouillons. Les autres utilisateurs ne voient pas les brouillons qu'ils ne possèdent pas.",
        'user_guide.v2.status.under_review.name': 'En validation',
        'user_guide.v2.status.under_review.desc': "L'auteur a soumis l'élément pour validation. Le Validateur assigné doit l'approuver ou demander des modifications. L'auteur ne peut pas le modifier pendant la revue.",
        'user_guide.v2.status.published.name': 'Publié',
        'user_guide.v2.status.published.desc': "L'élément est officiellement disponible. Tous ceux qui y ont accès peuvent le lire. Pour le modifier, créez une nouvelle version. La revue périodique le maintient à jour.",
        'user_guide.v2.status.retired.name': 'Retiré',
        'user_guide.v2.status.retired.desc': "L'élément est archivé et en lecture seule. Il est conservé pour audit et traçabilité mais ne doit plus être utilisé comme référence active.",
        'user_guide.v2.status.banner': "Pourquoi est-ce important ? Le système de statuts garantit que seules les connaissances validées et approuvées deviennent officielles. Cela protège votre organisation contre les informations obsolètes ou incorrectes.",
        'user_guide.v2.glossary.title': '\U0001F4DA  Glossaire',
        'user_guide.v2.glossary.intro': "Définitions rapides pour les termes que vous rencontrerez dans l'application.",
        'user_guide.v2.glossary.cat.asset_types.title': "Types d'actifs",
        'user_guide.v2.glossary.cat.roles.title': 'Rôles',
        'user_guide.v2.glossary.cat.classification.title': 'Classification',
        'user_guide.v2.glossary.cat.governance.title': 'Gouvernance',
        'user_guide.v2.glossary.term.knowledge_article.name': 'Article de connaissance',
        'user_guide.v2.glossary.term.knowledge_article.def': 'Document informatif général couvrant un sujet.',
        'user_guide.v2.glossary.term.decision_record.name': 'Fiche de décision',
        'user_guide.v2.glossary.term.decision_record.def': "Enregistrement formel d'un choix important et du raisonnement derrière.",
        'user_guide.v2.glossary.term.standard_procedure.name': 'Procédure standard',
        'user_guide.v2.glossary.term.standard_procedure.def': 'Instructions étape par étape pour une tâche courante (aussi appelée SOP).',
        'user_guide.v2.glossary.term.faq.name': 'FAQ',
        'user_guide.v2.glossary.term.faq.def': 'Questions fréquemment posées avec leurs réponses.',
        'user_guide.v2.glossary.term.checklist.name': 'Liste de contrôle',
        'user_guide.v2.glossary.term.checklist.def': "Liste de vérification ou de conformité d'éléments à confirmer.",
        'user_guide.v2.glossary.term.lessons_learned.name': "Retour d'expérience",
        'user_guide.v2.glossary.term.lessons_learned.def': "Enseignements tirés après un événement ou projet.",
        'user_guide.v2.glossary.term.owner.name': 'Propriétaire',
        'user_guide.v2.glossary.term.owner.def': 'La personne responsable de maintenir un élément de connaissance exact et à jour.',
        'user_guide.v2.glossary.term.validator.name': 'Validateur',
        'user_guide.v2.glossary.term.validator.def': "La personne qui examine et approuve un élément avant publication.",
        'user_guide.v2.glossary.term.reviewer.name': 'Validateur (rôle)',
        'user_guide.v2.glossary.term.reviewer.def': "Un rôle utilisateur ayant la permission d'approuver les éléments soumis.",
        'user_guide.v2.glossary.term.editor.name': 'Éditeur',
        'user_guide.v2.glossary.term.editor.def': 'Un rôle utilisateur qui peut créer et modifier des brouillons de contenu.',
        'user_guide.v2.glossary.term.public.name': 'Public',
        'user_guide.v2.glossary.term.public.def': "Information visible par tous, même hors de l'organisation.",
        'user_guide.v2.glossary.term.internal.name': 'Interne',
        'user_guide.v2.glossary.term.internal.def': 'Information réservée au personnel.',
        'user_guide.v2.glossary.term.confidential.name': 'Confidentiel',
        'user_guide.v2.glossary.term.confidential.def': "Information sensible nécessitant l'appartenance à un groupe d'accès.",
        'user_guide.v2.glossary.term.restricted.name': 'Restreint',
        'user_guide.v2.glossary.term.restricted.def': "Information très sensible avec contrôle d'accès strict.",
        'user_guide.v2.glossary.term.access_group.name': "Groupe d'accès",
        'user_guide.v2.glossary.term.access_group.def': "Groupe défini d'utilisateurs autorisés à voir le contenu confidentiel ou restreint.",
        'user_guide.v2.glossary.term.raci.name': 'Matrice RACI',
        'user_guide.v2.glossary.term.raci.def': 'Tableau définissant qui est Responsable, Approbateur, Consulté et Informé pour chaque activité KM.',
        'user_guide.v2.glossary.term.evidence_pack.name': 'Dossier de preuves',
        'user_guide.v2.glossary.term.evidence_pack.def': "Collection d'artefacts prouvant que le système KM est opérationnel et audité.",
        'user_guide.v2.glossary.term.kpi.name': 'KPI',
        'user_guide.v2.glossary.term.kpi.def': 'Indicateur clé de performance — métrique mesurable utilisée pour suivre la progression.',
        'user_guide.v2.glossary.term.maturity_level.name': 'Niveau de maturité',
        'user_guide.v2.glossary.term.maturity_level.def': 'Un score de 0 à 4 (aligné CMM) indiquant à quel point la pratique KM est institutionnalisée. Niveaux : 0 - Initial / Ad hoc, 1 - Reproductible, 2 - Défini, 3 - Maîtrisé, 4 - Optimisé. Évalué périodiquement sur la page Déploiement.',
        'user_guide.v2.next.title': '\U0001F3AF  Où aller ensuite',
        'user_guide.v2.next.viewer.try': "Essayez ceci : Cliquez sur « Recherche » et explorez ce qui est déjà publié. Si quelque chose vous aide dans votre travail, mettez-le en favori depuis le résultat.",
        'user_guide.v2.next.editor.try': "Essayez ceci : Cliquez sur « Assistant de capture » pour créer votre premier article. Choisissez une FAQ — elles sont rapides et immédiatement utiles pour votre équipe.",
        'user_guide.v2.next.reviewer.try': "Essayez ceci : Cliquez sur « Revue et approbation » pour voir si des éléments attendent votre validation. Puis consultez « Audit des connaissances » pour voir où votre équipe a besoin d'aide.",
        'user_guide.v2.next.admin.try': "Essayez ceci : Commencez par « Administration → Employés » pour ajouter votre équipe. Puis allez dans « Déploiement » pour suivre votre progression dans la liste de contrôle par phases.",
        'user_guide.v2.next.advice': "Au fur et à mesure de votre utilisation, le Tableau de bord vous montrera ce qui requiert attention, et la Santé du cadre vous montrera comment chaque étape du cycle KM se porte. Consultez-les régulièrement — ils sont conçus pour vous orienter vers ce qui compte ensuite.",
        # User Guide v2 — TOC, recherche, dernière mise à jour, aide page (CHUNK 1)
        'user_guide.v2.toc.heading': 'Sur cette page',
        'user_guide.v2.toc.welcome': 'Bienvenue',
        'user_guide.v2.toc.lifecycle': 'Cycle de la connaissance',
        'user_guide.v2.toc.role': 'Votre rôle',
        'user_guide.v2.toc.quickstart': 'Démarrage rapide',
        'user_guide.v2.toc.status': 'Statuts et cycle de vie',
        'user_guide.v2.toc.glossary': 'Glossaire',
        'user_guide.v2.toc.next': 'Où aller ensuite',
        'user_guide.v2.search.placeholder': 'Rechercher dans le guide...',
        'user_guide.v2.search.matches_format': '{count} résultats dans {sections} sections',
        'user_guide.v2.search.no_matches': 'Aucun résultat',
        'user_guide.v2.search.next': 'Résultat suivant',
        'user_guide.v2.search.previous': 'Résultat précédent',
        'user_guide.v2.search.clear': 'Effacer la recherche',
        'user_guide.v2.last_updated': 'Dernière mise à jour :',
        'user_guide.v2.last_updated_date': '2026-05-04',
        'user_guide.v2.help.close': 'Fermer',
        'user_guide.v2.help.page.title': "À propos du guide d'utilisation",
        'user_guide.v2.help.page.body': (
            "Il s'agit de la référence complète pour ProcessKMS.\n\n"
            "Comment l'utiliser :\n"
            "- Utilisez la navigation « Sur cette page » en haut pour atteindre n'importe quelle section\n"
            "- Utilisez la barre de recherche pour trouver des termes ou sujets spécifiques\n"
            "- La plupart des pages disposent aussi de boutons d'aide « ? » en haut à droite qui expliquent les détails spécifiques au contexte\n"
            "- Mettez cette page en favori (ou l'entrée Guide d'utilisation de la barre latérale) pour y revenir facilement\n\n"
            "Ce qui est couvert :\n"
            "- Bienvenue — ce qu'est ProcessKMS et pourquoi il existe\n"
            "- Cycle de la connaissance — le cycle KM en six étapes implémenté par l'application\n"
            "- Votre rôle — ce que votre rôle peut faire dans le système\n"
            "- Démarrage rapide — pas-à-pas pour les tâches courantes\n"
            "- Statuts et cycle de vie — comment les éléments passent de Brouillon à Publié puis Retiré\n"
            "- Glossaire — définitions de chaque terme clé\n"
            "- Où aller ensuite — conseils sur ce qu'il faut explorer en premier\n\n"
            "Si vous ne trouvez pas ce dont vous avez besoin, cherchez les icônes d'aide en page (petits boutons « ? ») — elles expliquent souvent les concepts spécifiques à la page de manière plus détaillée."
        ),
        # User Guide v2 — nouvelles sections du Glossaire (CHUNK 1)
        'user_guide.v2.glossary.cat.culture.title': 'Culture et partage',
        'user_guide.v2.glossary.cat.audit.title': 'Audit et qualité',
        'user_guide.v2.glossary.cat.deployment.title': 'Déploiement',
        # User Guide v2 — nouveaux termes du Glossaire — Rôles (CHUNK 1)
        'user_guide.v2.glossary.term.sponsor.name': 'Sponsor',
        'user_guide.v2.glossary.term.sponsor.def': "Un dirigeant senior formellement responsable du programme KM. Approuve la stratégie, sécurise les ressources et constitue le point d'escalade final pour les décisions de gouvernance.",
        'user_guide.v2.glossary.term.km_lead.name': 'Responsable KM',
        'user_guide.v2.glossary.term.km_lead.def': "Le responsable opérationnel du programme KM. Gère le cadre au quotidien, anime les réunions de gouvernance et porte les cycles Stratégie et Audit.",
        'user_guide.v2.glossary.term.process_owner.name': 'Propriétaire de processus',
        'user_guide.v2.glossary.term.process_owner.def': "L'acteur responsable de maintenir un processus particulier exact et à jour. Indiqué dans le champ Propriétaire de chaque Processus.",
        'user_guide.v2.glossary.term.repo_admin.name': 'Administrateur du référentiel',
        'user_guide.v2.glossary.term.repo_admin.def': "L'acteur responsable de l'hygiène du référentiel : standards de métadonnées, conventions de nommage, règles de rétention.",
        # User Guide v2 — nouveaux termes du Glossaire — Gouvernance (CHUNK 1)
        'user_guide.v2.glossary.term.validation_queue.name': 'File de validation',
        'user_guide.v2.glossary.term.validation_queue.def': "La liste des éléments soumis pour relecture pré-publication. Les Validateurs approuvent, demandent des modifications ou signalent des exceptions.",
        'user_guide.v2.glossary.term.review_calendar.name': 'Calendrier des revues',
        'user_guide.v2.glossary.term.review_calendar.def': "Revues périodiques post-publication. Chaque élément Publié possède une Date de prochaine revue ; le calendrier fait remonter les revues en retard et à venir.",
        'user_guide.v2.glossary.term.periodic_review.name': 'Revue périodique',
        'user_guide.v2.glossary.term.periodic_review.def': "Une re-validation planifiée d'un élément Publié pour s'assurer qu'il reste à jour. À distinguer de la Validation initiale.",
        'user_guide.v2.glossary.term.decision_governance.name': 'Décision (Gouvernance)',
        'user_guide.v2.glossary.term.decision_governance.def': "Une décision formelle de gouvernance enregistrée avec résumé, propriétaire, échéance et statut. Fournit la traçabilité d'audit pour les choix de pilotage.",
        'user_guide.v2.glossary.term.meeting_governance.name': 'Réunion (Gouvernance)',
        'user_guide.v2.glossary.term.meeting_governance.def': "Une réunion de gouvernance journalisée (triage hebdomadaire / revue KPI mensuelle / évaluation trimestrielle de maturité). Le rythme opérationnel du Comité KM.",
        'user_guide.v2.glossary.term.disposal_register.name': 'Registre des mises au rebut',
        'user_guide.v2.glossary.term.disposal_register.def': "La traçabilité d'audit des mises au rebut formelles d'actifs (éléments retirés/remplacés) avec motif et approbateur.",
        'user_guide.v2.glossary.term.audit_log.name': "Journal d'audit",
        'user_guide.v2.glossary.term.audit_log.def': "Le journal système de chaque événement CREATE / STATUS / ITEM_EVENT / DISPOSE / DELETE, utilisé comme preuve ISO 27001.",
        'user_guide.v2.glossary.term.bookmark.name': 'Favori',
        'user_guide.v2.glossary.term.bookmark.def': "Un raccourci personnel vers un Processus ou un Actif de connaissance pour un accès rapide. Visible uniquement par la personne qui a créé le favori.",
        'user_guide.v2.glossary.term.acting_as.name': 'Agir en tant que',
        'user_guide.v2.glossary.term.acting_as.def': "La fonction d'imitation (en haut de chaque page) qui permet à un administrateur de voir l'application comme un autre utilisateur, utile pour le support et la vérification.",
        # User Guide v2 — nouveaux termes du Glossaire — Culture et partage (CHUNK 1)
        'user_guide.v2.glossary.term.community_of_practice.name': 'Communauté de pratique (CoP)',
        'user_guide.v2.glossary.term.community_of_practice.def': "Un groupe de pairs volontaire autour d'un domaine partagé (ex. Réseau de connaissances IT). Les membres apprennent les uns des autres au-delà des frontières organisationnelles.",
        'user_guide.v2.glossary.term.contribution_routine.name': 'Routine de contribution',
        'user_guide.v2.glossary.term.contribution_routine.def': "Un rythme récurrent qui institutionnalise le partage (Q&R hebdomadaire, session de capture mensuelle, revue post-action trimestrielle).",
        'user_guide.v2.glossary.term.onboarding_item.name': "Étape d'intégration",
        'user_guide.v2.glossary.term.onboarding_item.def': "Une étape d'orientation adaptée au rôle que les nouveaux collaborateurs accomplissent (lire le guide d'utilisation, suivre l'introduction au cadre, etc.).",
        'user_guide.v2.glossary.term.recognition_entry.name': 'Entrée de reconnaissance',
        'user_guide.v2.glossary.term.recognition_entry.def': "Une reconnaissance journalisée du travail d'un contributeur, soutenant la couche de reconnaissance du cadre.",
        'user_guide.v2.glossary.term.feedback_entry.name': 'Entrée de retour',
        'user_guide.v2.glossary.term.feedback_entry.def': "Une suggestion, un signalement de bogue, une question ou un compliment soumis par un utilisateur à propos du système KM lui-même. Suivi de Ouvert à Résolu ou Rejeté.",
        'user_guide.v2.glossary.term.feedback_candidate.name': 'Candidat retour',
        'user_guide.v2.glossary.term.feedback_candidate.def': "Une entrée de retour examinée au niveau audit pour intégration dans la prochaine version de la Stratégie.",
        'user_guide.v2.glossary.term.promoted_feedback.name': 'Retour promu',
        'user_guide.v2.glossary.term.promoted_feedback.def': "Une entrée de retour promue du suivi opérationnel au suivi audit parce qu'elle révèle un schéma systémique.",
        # User Guide v2 — nouveaux termes du Glossaire — Audit et qualité (CHUNK 1)
        'user_guide.v2.glossary.term.knowledge_audit.name': 'Audit des connaissances',
        'user_guide.v2.glossary.term.knowledge_audit.def': "Le moteur de diagnostic qui évalue la santé du système de connaissances selon plusieurs dimensions (Couverture / Revues / Dépendances / Recherche / Gouvernance).",
        'user_guide.v2.glossary.term.knowledge_health_score.name': 'Score de santé des connaissances',
        'user_guide.v2.glossary.term.knowledge_health_score.def': 'Score heuristique de 0 à 100 points. Pénalités de 5 par processus insuffisamment couvert, 5 par revue en retard ou sans date et 3 par élément présentant une anomalie de gouvernance.',
        'user_guide.v2.glossary.term.coverage_gap.name': 'Écart de couverture',
        'user_guide.v2.glossary.term.coverage_gap.def': "Un processus dépourvu d'Article de connaissance ou de Fiche de décision. Indique une dette documentaire.",
        'user_guide.v2.glossary.term.dependency_risk.name': 'Risque de dépendance',
        'user_guide.v2.glossary.term.dependency_risk.def': "Un acteur concentrant des rôles de processus ou des transmissions (candidat point unique de défaillance). Indique un risque de résilience.",
        'user_guide.v2.glossary.term.search_supply_gap.name': "Écart recherche-offre",
        'user_guide.v2.glossary.term.search_supply_gap.def': "Une requête de recherche utilisateur avec un faible taux de réussite ou aucun actif correspondant. Indique des écarts de retrouvabilité ou de contenu.",
        'user_guide.v2.glossary.term.governance_integrity.name': 'Intégrité de gouvernance',
        'user_guide.v2.glossary.term.governance_integrity.def': "Éléments présentant des problèmes de métadonnées, de flux ou de nommage. Indique des écarts de discipline qualité.",
        'user_guide.v2.glossary.term.knowledge_map.name': 'Carte des connaissances',
        'user_guide.v2.glossary.term.knowledge_map.def': "L'inventaire canonique de qui détient quelle connaissance, lié aux processus, avec criticité et état actuel.",
        'user_guide.v2.glossary.term.risk_register.name': 'Registre des risques',
        'user_guide.v2.glossary.term.risk_register.def': "Risques de connaissance identifiés (Perte de connaissance / Écart de conformité / Incohérence / Doublon / Échec d'accès) avec probabilité, impact, statut.",
        'user_guide.v2.glossary.term.audit_questionnaire.name': "Questionnaire d'audit",
        'user_guide.v2.glossary.term.audit_questionnaire.def': "Un instrument d'auto-évaluation notant les dimensions de maturité KM sur une échelle de 0 à 5.",
        # User Guide v2 — nouveaux termes du Glossaire — Déploiement (CHUNK 1)
        'user_guide.v2.glossary.term.deployment_phase.name': 'Phase de déploiement',
        'user_guide.v2.glossary.term.deployment_phase.def': "L'une des quatre phases : Phase 0 Préparation / Phase 1 Pilote / Phase 2 Expansion / Phase 3 Optimisation. Chacune possède sa propre liste d'éléments.",
        'user_guide.v2.glossary.term.deployment_checklist.name': 'Liste de déploiement',
        'user_guide.v2.glossary.term.deployment_checklist.def': "La liste opérationnelle par phase des éléments de déploiement, chacun avec Preuves et Notes pour la traçabilité d'audit.",
        'user_guide.v2.glossary.term.maturity_assessment.name': 'Évaluation de maturité',
        'user_guide.v2.glossary.term.maturity_assessment.def': "Un instantané périodique de la maturité KM organisationnelle selon l'Annexe G, capturant le niveau atteint, les preuves, les risques et la prochaine priorité.",
        # User Guide v2 — encadrés « Pourquoi est-ce important ? » (CHUNK 2)
        'user_guide.v2.why_matter.welcome.title': 'Pourquoi est-ce important ?',
        'user_guide.v2.why_matter.welcome.body': (
            "Les connaissances qui ne vivent que dans la tête des personnes "
            "sont fragiles — quand quelqu'un part, prend sa retraite ou "
            "oublie simplement, l'organisation perd ce qu'il savait. "
            "ProcessKMS transforme le savoir-faire tacite en connaissances "
            "structurées, gouvernées et retrouvables — protégeant la mémoire "
            "institutionnelle et accélérant l'intégration des nouveaux "
            "collaborateurs."
        ),
        'user_guide.v2.why_matter.lifecycle.title': 'Pourquoi est-ce important ?',
        'user_guide.v2.why_matter.lifecycle.body': (
            "Ces six étapes ne sont pas une cérémonie optionnelle — elles "
            "implémentent ce qu'ISO 30401 (la norme internationale de "
            "gestion des connaissances) exige pour un système KM crédible "
            "et auditable. Sauter une étape affaiblit le système : sauter "
            "l'Audit signifie que vous ignorez ce qui manque ; sauter la "
            "Stratégie signifie que les efforts vont au mauvais endroit ; "
            "sauter le Répertoire signifie que les connaissances ne sont "
            "pas trouvables ; sauter le Partage signifie qu'elles ne sont "
            "pas utilisées ; sauter l'Amélioration signifie qu'elles "
            "deviennent obsolètes."
        ),
        'user_guide.v2.why_matter.quick_start.title': 'Pourquoi est-ce important ?',
        'user_guide.v2.why_matter.quick_start.body': (
            "Ces flux sont le cœur quotidien du système. Passer 15 minutes "
            "à pratiquer chacun rendra le reste de l'application évident. "
            "Si vous n'avez le temps que pour un seul, commencez par "
            "« Trouver un article de connaissance » — c'est ainsi que la "
            "plupart des utilisateurs interagiront en premier avec le "
            "système, et confirmer que la recherche fonctionne renforce la "
            "confiance dans le reste."
        ),
        # User Guide v2 — Restructuration de la section « Votre rôle » (CHUNK 2)
        'user_guide.v2.role.your_access': 'Votre accès',
        'user_guide.v2.role.your_responsibilities': 'Vos responsabilités',
        'user_guide.v2.role.common_tasks': 'Tâches courantes',
        # Lecteur — responsabilités et tâches courantes
        'user_guide.v2.role.viewer.responsibility.1': '• Utilisez la Recherche pour trouver ce dont vous avez besoin avant de demander aux collègues',
        'user_guide.v2.role.viewer.responsibility.2': '• Mettez en favori les éléments fréquemment utilisés pour un accès rapide',
        'user_guide.v2.role.viewer.responsibility.3': '• Soumettez un retour quand le contenu est peu clair ou manquant',
        'user_guide.v2.role.viewer.task.search': 'Rechercher dans le référentiel',
        'user_guide.v2.role.viewer.task.dashboard': 'Voir le tableau de bord',
        # Éditeur — responsabilités et tâches courantes
        'user_guide.v2.role.editor.responsibility.1': '• Capturez les nouveaux processus et actifs de connaissance dans votre domaine',
        'user_guide.v2.role.editor.responsibility.2': '• Faites avancer vos brouillons — soumettez à la validation dans les 2 semaines',
        'user_guide.v2.role.editor.responsibility.3': '• Répondez rapidement aux retours « Demander des modifications »',
        'user_guide.v2.role.editor.task.capture': 'Capturer un nouvel actif de connaissance',
        'user_guide.v2.role.editor.task.process': 'Documenter un nouveau processus',
        'user_guide.v2.role.editor.task.drafts': 'Voir vos brouillons',
        # Validateur — responsabilités et tâches courantes
        'user_guide.v2.role.reviewer.responsibility.1': '• Traitez votre file de validation au moins chaque semaine',
        'user_guide.v2.role.reviewer.responsibility.2': '• Consultez le calendrier des revues chaque semaine pour les revues périodiques dues',
        'user_guide.v2.role.reviewer.responsibility.3': '• Donnez des retours constructifs lors des demandes de modification',
        'user_guide.v2.role.reviewer.task.queue': 'Traiter votre file de validation',
        'user_guide.v2.role.reviewer.task.overdue': 'Vérifier les revues périodiques en retard',
        # Administrateur — responsabilités et tâches courantes
        'user_guide.v2.role.admin.responsibility.1': "• Examinez le journal d'audit chaque mois pour repérer toute activité inhabituelle",
        'user_guide.v2.role.admin.responsibility.2': '• Lancez une évaluation de maturité chaque trimestre',
        'user_guide.v2.role.admin.responsibility.3': '• Mettez à jour la stratégie chaque année',
        'user_guide.v2.role.admin.responsibility.4': "• Maintenez les groupes d'accès des employés au fil des changements d'équipe",
        'user_guide.v2.role.admin.task.team': 'Configurer votre équipe',
        'user_guide.v2.role.admin.task.access_groups': "Configurer les groupes d'accès",
        'user_guide.v2.role.admin.task.audit': "Examiner le journal d'audit",
        'user_guide.v2.role.admin.task.maturity': 'Lancer une évaluation de maturité',
        'user_guide.v2.role.admin.task.settings': "Configurer les paramètres de l'application",
        # User Guide v2 — section « Nouveautés » (CHUNK 2)
        'user_guide.v2.whats_new.heading': 'Nouveautés',
        'user_guide.v2.whats_new.subtext': 'Améliorations récentes de ProcessKMS. Mis à jour à chaque version.',
        'user_guide.v2.whats_new.entry.maturity_unified': "Échelle d'évaluation de maturité unifiée à 0-4 (alignée CMM)",
        'user_guide.v2.whats_new.entry.audit_health': "Page Audit des connaissances : Score de santé, Registre des risques, Carte des connaissances",
        'user_guide.v2.whats_new.entry.sharing_feedback': "Page Partage et culture : onglet Retours / Amélioration implémenté ; cartes de métriques ajoutées",
        'user_guide.v2.whats_new.entry.strategy_redesign': "Page Stratégie : aperçu repensé avec cartes de métriques ; identifiants d'acteurs résolus en noms",
        'user_guide.v2.whats_new.entry.visualizations_help': "Page Visualisations : popups d'aide par onglet, légendes de diagramme, export PNG",
        'user_guide.v2.whats_new.entry.reports_help': "Rapports et preuves : popups d'aide complètes sur 5 onglets",
        'user_guide.v2.whats_new.entry.framework_health': "Santé du cadre : 6 étapes du cycle de vie avec badges de statut et exploration",
        'user_guide.v2.whats_new.entry.dashboard_role': "Tableau de bord : métriques adaptées au rôle, accueil, actions rapides",
        'user_guide.v2.whats_new.entry.fr_localization': 'Localisation française (~2624 clés EN/FR)',
        'user_guide.v2.whats_new.entry.design_system': "Système de design personnalisé avec badges de statut, cartes de métriques, états vides",
        'user_guide.v2.whats_new.entry.sidebar_groups': 'Barre latérale restructurée : 5 sections groupées (TRAVAIL / CRÉER / SUIVRE / GOUVERNER / ADMIN)',
        # User Guide v2 — lien profond « Copier le lien de la section » (CHUNK 2)
        'user_guide.v2.copy_link.button': 'Copier le lien de la section',
        'user_guide.v2.copy_link.toast': 'Lien de la section copié',
        # User Guide v2 — Impression / Export PDF (CHUNK 2)
        'user_guide.v2.export.button': 'Exporter en PDF',
        'user_guide.v2.export.default_filename': 'Guide_Utilisation_ProcessKMS_{date}.pdf',
        'user_guide.v2.export.success_toast': 'Enregistré dans {filepath}',
        'user_guide.v2.export.printed_header': "Guide d'utilisation ProcessKMS — imprimé {date}",
        # User Guide v2 — références croisées du Glossaire (CHUNK 2)
        'user_guide.v2.glossary.see_also': 'Voir aussi :',
        # User Guide v2 — TOC / entrée Nouveautés (CHUNK 2)
        'user_guide.v2.toc.whats_new': 'Nouveautés',
        'framework.capture.counts': 'Processus en brouillon : {draft_proc}\nFiches de décision en brouillon : {draft_adr}\nArticles de connaissance en brouillon : {draft_ka}\nMétadonnées manquantes : {missing_meta}\nDemandes de correction en attente : {requested}',
        'framework.capture.flag.stale': '{count} brouillons inactifs nécessitent une action',
        'framework.capture.flag.requested': '{count} brouillons ont des corrections demandées',
        'framework.capture.no_issues': 'Aucun écart critique',
        'framework.capture.recommendation': 'Recommandation : renforcer la complétude des brouillons et la qualité des métadonnées.',
        'framework.capture.action.primary': 'Nouveau processus (assistant)',
        'framework.capture.action.secondary': 'Nouvel actif de connaissance (assistant)',
        'framework.capture.action.relevant': 'Accéder à Modèle → Formulaire de processus',
        'framework.strategy.counts': 'Stratégie active : {title}\nObjectifs réalisés : {done}/{total}\nObjectifs en retard : {overdue}\nCibles d\'indicateurs de performance définies : {kpi}\nProchaine revue stratégique : {next_review}',
        'framework.strategy.needs.none': 'Aucun signal de risque actif',
        'framework.strategy.needs.overdue': '{count} objectifs en retard',
        'framework.strategy.recommendation': 'Recommandation : aligner la feuille de route et les cibles d\'indicateurs de performance avec les revues de gouvernance.',
        'framework.strategy.none': 'Aucune stratégie KM active.',
        'framework.strategy.needs.define': 'Point de vigilance : définir et activer une stratégie KM institutionnelle.',
        'framework.strategy.recommendation.create': 'Recommandation : créer un brouillon de stratégie et le soumettre à validation.',
        'framework.strategy.action.primary': 'Accéder à la stratégie',
        'framework.strategy.action.secondary': 'Accéder à l’analyse',
        'framework.strategy.action.relevant': 'Accéder à la page Stratégie',
        'framework.validate.action.primary': 'Ouvrir la file de validation',
        'framework.validate.action.secondary': 'Approuver / demander des corrections',
        'framework.validate.action.relevant': 'Ouvrir Gouvernance → File de validation',
        'framework.validate.counts': 'Processus en validation : {proc}\nADR en validation : {adr}\nKA en validation : {ka}\nAssignés à moi : {assigned}\nPrérequis bloqués : {blocked}',
        'framework.validate.needs.queue_healthy': 'File de validation saine',
        'framework.validate.needs.oldest_blocked': 'Élément le plus ancien en attente depuis {oldest_days} jours ; bloqués={blocked}',
        'framework.validate.recommendation': 'Recommandation : traiter en priorité les éléments les plus anciens et lever les prérequis de publication.',
        'framework.validate.recommendation.reviewer': 'Recommandation : focus validateur — résorber la file de validation et les éléments vieillissants.',
        'framework.publish.action.primary': 'Ouvrir les éléments publiés',
        'framework.publish.action.secondary': 'Créer une nouvelle version',
        'framework.publish.action.relevant': 'Ouvrir Recherche',
        'framework.publish.counts': 'Processus publiés : {proc}\nADR publiés : {adr}\nKA publiés : {ka}\nNouveaux publiés ce mois : {new_month}',
        'framework.publish.needs.none': 'Aucune lacune d’hygiène de publication',
        'framework.publish.needs.gaps': 'Jamais revus={never_reviewed} ; calendrier de révision manquant={missing_schedule}',
        'framework.publish.recommendation': 'Recommandation : définir les calendriers de révision et compléter les premiers cycles de revue.',
        'framework.use.action.primary': 'Ouvrir Recherche',
        'framework.use.action.secondary': 'Ouvrir la revue mensuelle',
        'framework.use.action.relevant': 'Ouvrir Recherche',
        'framework.use.counts': 'Recherches sur 30 j : {searches}\nTaux de succès recherche : {success}\nTemps médian de récupération : {retrieval}\nTaux d\'utilité des articles de connaissance : {helpful}\nType le plus consulté : {most_type}',
        'framework.use.flag.low_success': 'Faible succès de recherche',
        'framework.use.flag.low_helpful': 'Faible taux d’utilité',
        'framework.use.flag.high_retrieval': 'Temps de récupération élevé',
        'framework.use.needs.healthy': 'Indicateurs de performance d’usage sains',
        'framework.use.recommendation': 'Recommandation : analyser les écarts d’intention de recherche et clarifier les actifs.',
        'framework.share.action.primary': 'Ouvrir Partage et culture',
        'framework.share.action.secondary': 'Ouvrir Analyse',
        'framework.share.action.relevant': 'Ouvrir la page Partage et culture',
        'framework.share.counts': 'Intégration finalisée : {onboarding_completed}/{onboarding_total}\nRoutines actives : {active_routines} (participants : {routine_participants})\nCommunautés actives : {active_communities} (adhésions : {community_memberships})\nRetours ouverts/résolus : {feedback_open}/{feedback_resolved}\nEntrées de reconnaissance : {recognition_entries}',
        'framework.share.flag.no_onboarding': 'Aucune intégration finalisée',
        'framework.share.flag.no_routines': 'Aucune routine active',
        'framework.share.flag.feedback_backlog': 'Backlog de retours en augmentation',
        'framework.share.needs.active': 'Cadence de partage active',
        'framework.share.recommendation': 'Recommandation : utiliser les communautés et routines pour normaliser la contribution et la réutilisation.',
        'framework.review.action.primary': 'Ouvrir le calendrier de revue',
        'framework.review.action.secondary': 'Marquer comme revu',
        'framework.review.action.relevant': 'Ouvrir Gouvernance → File de validation',
        'framework.review.counts': 'Revues en retard : {overdue}\nÀ échéance dans 30 jours : {due_30}\nRevues effectuées ce mois : {reviewed_month}\nRetards assignés à moi : {assigned_overdue}',
        'framework.review.needs.on_track': 'Cadence de revue maîtrisée',
        'framework.review.needs.overdue': 'Retards={overdue} ; retards répétés={repeat_overdue}',
        'framework.review.recommendation': 'Recommandation : prioriser les retards par validateur/propriétaire.',
        'framework.review.recommendation.reviewer': 'Recommandation : focus validateur — réduire le backlog de retards par propriétaire/validateur.',
        'framework.improve.action.primary': 'Ouvrir Analyse',
        'framework.improve.action.secondary': 'Ouvrir Analyse détaillée',
        'framework.improve.action.relevant': 'Ouvrir Analyse → Revue mensuelle',
        'framework.improve.counts': 'Acteur goulot principal : {top_actor}\nKA le moins utile : {not_helpful}\nCorrections demandées répétées : {repeat_changes}\nBrouillons trop longs : {long_drafts}\nRecommandations générées : {recommendations}',
        'framework.improve.flag.low_freshness': 'Faible fraîcheur',
        'framework.improve.flag.high_throughput': 'Délais de traitement élevés',
        'framework.improve.flag.poor_search': 'Faible succès de recherche',
        'framework.improve.flag.repeat_failures': 'Échecs de revue répétés',
        'framework.improve.needs.none': 'Aucun risque systémique',
        'framework.improve.recommendation': 'Recommandation : exploiter rapports et analyses pour réduire les frictions de cycle.',
        'framework.capture.recommendation.editor': 'Recommandation : focus éditeur — clôturer les boucles de brouillon et traiter les corrections demandées.',
        'framework.stage.capture.title': 'Capture',
        'framework.stage.capture.desc': 'La connaissance est en cours de création ou de formalisation.',
        'framework.stage.strategy.title': 'Stratégie',
        'framework.stage.strategy.desc': 'Objectifs, priorités et gouvernance de la feuille de route de la stratégie KM.',
        'framework.stage.validate.title': 'Valider',
        'framework.stage.validate.desc': 'Les éléments sont en revue formelle avant publication.',
        'framework.stage.publish.title': 'Publier',
        'framework.stage.publish.desc': 'La connaissance publiée constitue la base de référence approuvée et utilisable.',
        'framework.stage.use.title': 'Utiliser',
        'framework.stage.use.desc': 'La connaissance publiée est trouvée et utilisée.',
        'framework.stage.share.title': 'Partager',
        'framework.stage.share.desc': 'L’intégration, les routines, les communautés et la reconnaissance rendent la contribution KM normale.',
        'framework.stage.review.title': 'Revoir',
        'framework.stage.review.desc': 'La connaissance publiée est régulièrement revue pour maintenir sa fraîcheur.',
        'framework.stage.improve.title': 'Améliorer',
        'framework.stage.improve.desc': 'Les preuves et les retours sont utilisés pour améliorer la qualité des connaissances et des flux de travail.',
        'framework.unassigned': 'Non attribué',
        'framework.asset_type.process': 'Processus',
        'framework.asset_type.adr': 'Fiche de décision',
        'framework.asset_type.ka': 'Article de connaissance',
        'admin.settings.title': 'Centre de contrôle des paramètres',
        'admin.settings.categories': 'Catégories',
        'admin.settings.category.theme_and_color': 'Thème et couleurs',
        'admin.settings.category.typography': 'Typographie',
        'admin.settings.category.tables': 'Tableaux',
        'admin.settings.category.layout': 'Mise en page',
        'admin.settings.category.advanced': 'Avancé',
        'admin.settings.preview.live': 'Aperçu en direct',
        'admin.settings.preview.live_help': 'Les changements se reflètent immédiatement dans cette zone d’aperçu.',
        'admin.settings.preview.heading': "Texte d’en-tête d’aperçu",
        'admin.settings.preview.heading_with_mode': "Texte d’en-tête d’aperçu ({mode})",
        'admin.settings.preview.body': 'Texte de corps d’aperçu avec la typographie et l’espacement actuels.',
        'admin.settings.preview.theme_accent': 'Thème : {theme}  •  Accent : {accent}',
        'admin.settings.preview.code': 'Exemple de code : render_pipeline()',
        'admin.settings.preview.sample_card': 'Carte exemple',
        'admin.settings.preview.sample_body': 'Texte d’aperçu du corps de carte.',
        'admin.settings.preview.btn_enabled': 'Activé',
        'admin.settings.preview.btn_primary': 'Primaire',
        'admin.settings.preview.btn_danger': 'Danger',
        'admin.settings.preview.btn_disabled': 'Désactivé',
        'admin.settings.preview.grid.on': 'Quadrillage : activé',
        'admin.settings.preview.grid.off': 'Quadrillage : désactivé',
        'admin.settings.preview.row1': 'Ligne 1',
        'admin.settings.preview.row2': 'Ligne 2',
        'admin.settings.preview.row3': 'Ligne 3',
        'admin.settings.action.apply': 'Appliquer',
        'admin.settings.action.reset_defaults': 'Réinitialiser les valeurs par défaut',
        'admin.settings.action.revert': 'Annuler les modifications',
        'admin.settings.status.applied': 'Appliqué',
        'admin.settings.status.reverted': 'Modifications annulées',
        'admin.settings.field.mode': 'Mode',
        'admin.settings.mode.light': 'Clair',
        'admin.settings.mode.dark': 'Sombre',
        'admin.settings.field.bootstrap_theme': 'Thème Bootstrap',
        'admin.settings.field.accent': 'Accent',
        'admin.settings.field.high_contrast': 'Contraste élevé',
        'admin.settings.dialog.readability_title': 'Lisibilité',
        'admin.settings.dialog.readability_msg': 'La taille de police de base a été ajustée au minimum lisible.',
        'admin.settings.dialog.reset_title': 'Réinitialiser les paramètres',
        'admin.settings.dialog.reset_msg': 'Réinitialiser tous les paramètres UI aux valeurs par défaut ?',
        'model.tab.process_form': 'Formulaire de processus',
        'model.tab.knowledge_assets': 'Actifs de connaissance',
        'model.tab.capture_wizard': 'Assistant de capture',
        'model.tab.process_wizard': 'Assistant de processus',
        'visualize.tab.bpmn': 'Flux de processus',
        'visualize.tab.process_flow': 'Flux de processus',
        'visualize.tab.interactions': 'Interactions',
        'visualize.tab.institution': "Carte de l'institution",
        'visualize.tab.departments': 'Carte des départements',
        'visualize.tab.system_map': "Vue d'ensemble du système",
        'visualize.tab.process_read': 'Consultation du processus',
        'visualize.tab.knowledge_asset_read': "Consultation de l'actif",
        'insights.tab.reports': 'Rapports',
        'insights.tab.monthly_review': 'Revue mensuelle',
        'insights.tab.analysis': 'Analyse',
        'insights.tab.kpi_dashboard': 'Tableau de bord des indicateurs de performance',
        'insights.tab.review_log': 'Journal de revue',
        'insights.tab.evidence_pack': 'Dossier de preuves',
        'insights.dialog.monthly_review_title': 'Revue mensuelle',
        'insights.dialog.csv_exported_to': 'CSV exporté vers :\n{path}',
        'insights.dialog.queue_export_title': 'Export de file',
        'insights.dialog.export_failed': 'Échec de l’export\n{error}',
        'insights.dialog.queue_exported_to': 'Rapport de file exporté vers\n{path}',
        'insights.dialog.governance_snapshot_title': 'Instantané de gouvernance',
        'insights.dialog.governance_snapshot_exported_to': 'Instantané exporté vers\n{path}\n\nPubliés : {published}\nEn retard : {overdue}\nRetournés : {returned}',
        'insights.dialog.unified_snapshot_title': 'Instantané unifié',
        'insights.dialog.unified_snapshot_exported_to': 'Instantané unifié de gouvernance exporté vers\n{path}',
        'insights.dialog.framework_summary_title': 'Synthèse du cadre',
        'insights.dialog.framework_summary_exported_to': 'Synthèse de mise en œuvre du cadre exportée vers\n{path}',
        'insights.dialog.top_pair_title': 'Paire d’interaction principale',
        'insights.dialog.top_pair_detail': 'De : {src}\nVers : {dst}\nNombre : {count}\nExemples : {examples}',
        'visualize.dialog.access_title': 'Accès',
        'visualize.dialog.open_title': 'Ouvrir',
        'visualize.dialog.restricted_request_access': 'Accès restreint. Demandez l’accès à l’administrateur. {reason}',
        'visualize.dialog.process_unavailable': 'Le processus #{id} est indisponible ou hors de votre périmètre d’accès.',
        'visualize.dialog.asset_unavailable': 'L’actif #{id} est indisponible ou hors de votre périmètre d’accès.',
        'sharing.dialog.denied_title': 'Refusé',
        'sharing.dialog.feedback_title': 'Retour',
        'sharing.dialog.required_title': 'Obligatoire',
        'sharing.dialog.promotion_title': 'Promotion',
        'sharing.dialog.invalid_title': 'Invalide',
        'sharing.dialog.improvement_title': 'Amélioration',
        'sharing.dialog.audit_input_title': 'Entrée d’audit',
        'sharing.dialog.export_title': 'Export',
        'sharing.dialog.exported_title': 'Exporté',
        'sharing.dialog.select_feedback_first': 'Sélectionnez d’abord une ligne de retour.',
        'sharing.dialog.rationale_required': 'La justification est requise pour la promotion.',
        'sharing.dialog.select_promotion_first': 'Sélectionnez d’abord une ligne de promotion.',
        'sharing.dialog.decision_invalid': "La décision doit être « approve » ou « reject ».",
        'sharing.dialog.select_improvement_first': 'Sélectionnez d’abord une action d’amélioration.',
        'sharing.dialog.no_audit_input_linked': 'Aucune entrée d’audit exécutée liée à la promotion sélectionnée.',
        'sharing.dialog.select_feedback_or_promotion_first': 'Sélectionnez d’abord une ligne de retour (ou une promotion liée).',
        'sharing.dialog.dossier_exported_to': 'Dossier exporté vers :\n{path}',
        'sharing.prompt.field.title': 'Titre :',
        'sharing.prompt.field.description': 'Description :',
        'sharing.prompt.field.description_title': 'Description',
        'sharing.prompt.field.summary': 'Résumé :',
        'sharing.prompt.field.summary_title': 'Résumé',
        'sharing.prompt.field.date_ymd': 'Date AAAA-MM-JJ :',
        'sharing.prompt.onboarding.title_title': 'Intégration',
        'sharing.prompt.onboarding.linked_target_title': 'Intégration',
        'sharing.prompt.onboarding.target_roles_title': 'Intégration',
        'sharing.prompt.onboarding.display_order_title': 'Intégration',
        'sharing.prompt.onboarding.linked_target': 'Page/fonction liée (ex. Stratégie, Recherche) :',
        'sharing.prompt.onboarding.target_roles': 'Rôles cibles, séparés par des virgules (vide=tous) :',
        'sharing.prompt.onboarding.display_order': 'Ordre d’affichage :',
        'sharing.prompt.routine.title_title': 'Routine',
        'sharing.prompt.routine.scope_type_title': 'Routine',
        'sharing.prompt.routine.scope_value_title': 'Routine',
        'sharing.prompt.routine.start_date_title': 'Routine',
        'sharing.prompt.routine.due_date_title': 'Routine',
        'sharing.prompt.routine.scope_type': 'Type de périmètre (All/Role/Domain) :',
        'sharing.prompt.routine.scope_value': 'Valeur du périmètre (rôle/domaine optionnel) :',
        'sharing.prompt.routine.start_date': 'Date de début AAAA-MM-JJ :',
        'sharing.prompt.routine.due_date': 'Date d’échéance AAAA-MM-JJ :',
        'sharing.prompt.community.title_title': 'Communauté',
        'sharing.prompt.community.domain_title': 'Communauté',
        'sharing.prompt.community.purpose_title': 'Communauté',
        'sharing.prompt.community.title': 'Titre de la communauté :',
        'sharing.prompt.community.domain_theme': 'Domaine / thème :',
        'sharing.prompt.community.purpose': 'Objectif :',
        'sharing.prompt.highlight.title_title': 'Mise en avant',
        'sharing.prompt.highlight.summary_title': 'Mise en avant',
        'sharing.prompt.highlight.date_title': 'Mise en avant',
        'sharing.prompt.highlight.title': 'Titre de la mise en avant :',
        'sharing.prompt.feedback.title_title': 'Retour',
        'sharing.prompt.feedback.category_title': 'Retour',
        'sharing.prompt.feedback.linked_type_title': 'Retour',
        'sharing.prompt.feedback.linked_id_title': 'Retour',
        'sharing.prompt.feedback.title': 'Titre du retour :',
        'sharing.prompt.feedback.category': 'Catégorie (findability/content quality/workflow/training/other) :',
        'sharing.prompt.feedback.linked_item_type': 'Type d’élément lié (optionnel) :',
        'sharing.prompt.feedback.linked_item_id': 'ID d’élément lié (optionnel) :',
        'sharing.prompt.resolution.title_title': 'Résolution',
        'sharing.prompt.resolution.notes': 'Notes de résolution :',
        'sharing.prompt.promotion_rationale.title_title': 'Justification de promotion',
        'sharing.prompt.promotion_rationale.for_type': 'Justification pour {promotion_type} :',
        'sharing.prompt.assign_reviewer.title_title': 'Assigner un validateur',
        'sharing.prompt.assign_reviewer.actor_id': 'ID acteur du validateur (optionnel) :',
        'sharing.prompt.decision.title_title': 'Décision',
        'sharing.prompt.decision.approve_reject': 'Décision (approve/reject) :',
        'sharing.prompt.review_notes.title_title': 'Notes de revue',
        'sharing.prompt.review_notes.decision_notes': 'Notes de décision :',
        'sharing.prompt.improvement.title_title': 'Titre amélioration',
        'sharing.prompt.improvement.action_title': 'Titre de l’action :',
        'sharing.prompt.improvement.action_description': 'Description de l’action :',
        'sharing.prompt.owner.title_title': 'Propriétaire',
        'sharing.prompt.owner.actor_id': 'ID acteur du propriétaire :',
        'sharing.prompt.owner.actor_id_optional': 'ID acteur du propriétaire (optionnel) :',
        'sharing.prompt.due_date.title_title': 'Date d’échéance',
        'sharing.prompt.due_date.ymd_optional': 'Date d’échéance AAAA-MM-JJ (optionnel) :',
        'sharing.prompt.candidate.title_title': 'Titre du candidat',
        'sharing.prompt.candidate.strategy_candidate_title': 'Titre du candidat stratégique :',
        'sharing.prompt.candidate.summary': 'Résumé du candidat :',
        'sharing.prompt.strategy_id.title_title': 'ID Stratégie',
        'sharing.prompt.strategy_id.existing_optional': 'ID de stratégie existante (optionnel) :',
        'sharing.prompt.domain_id.title_title': 'ID Domaine',
        'sharing.prompt.domain_id.linked_optional': 'ID du domaine stratégique lié (optionnel) :',
        'sharing.prompt.objective_id.title_title': 'ID Objectif',
        'sharing.prompt.objective_id.linked_optional': 'ID de l’objectif stratégique lié (optionnel) :',
        'sharing.prompt.disposition_rationale.title_title': 'Justification de disposition',
        'sharing.prompt.disposition_rationale.optional_initial': 'Justification initiale optionnelle :',
        'sharing.prompt.audit_signal.title_title': 'Titre du signal d’audit',
        'sharing.prompt.audit_signal.audit_input_signal_title': 'Titre du signal de saisie audit :',
        'sharing.prompt.audit_signal.summary_title': 'Signal d’audit',
        'sharing.prompt.audit_signal.signal_summary': 'Résumé du signal :',
        'sharing.prompt.closure_notes.title_title': 'Notes de clôture',
        'sharing.prompt.closure_notes.notes': 'Notes de clôture :',
        'sharing.prompt.closure_category.title_title': 'Catégorie de clôture',
        'sharing.prompt.closure_category.values': 'Catégorie de clôture (resolved/merged/cancelled/deferred) :',
        'sharing.prompt.disposition.title_title': 'Disposition',
        'sharing.prompt.disposition.values': 'Disposition :\nPending Review / Accepted into Audit Backlog / Merged with Existing Issue / Rejected / Not Applicable / Closed',
        'sharing.prompt.rationale.title_title': 'Justification',
        'sharing.prompt.rationale.disposition_comments': 'Justification/commentaires de disposition :',
        'sharing.prompt.recognition.title_title': 'Reconnaissance',
        'sharing.prompt.recognition.actor_id_to_recognize': 'ID acteur à reconnaître :',
        'sharing.prompt.recognition.reason': 'Motif :',
        'strategy.dialog.exported_title': 'Exporté',
        'strategy.dialog.strategy_exported_to': 'Preuves de stratégie exportées vers :\n{path}',
        'strategy.dialog.candidate_disposition_denied': 'Seul le validateur assigné ou l’administrateur peut définir la disposition du candidat.',
        'governance.dialog.process_not_in_view': 'Le processus #{id} n’est pas disponible dans la vue courante.',
        'governance.dialog.asset_not_in_view': 'L’actif #{id} n’est pas disponible dans la vue courante.',
        'governance.dialog.request_changes_min_chars': 'Veuillez saisir au moins 5 caractères.',
        'governance.dialog.evidence_sheet_title': 'Fiche de preuve',
        'governance.dialog.export_evidence_title': 'Exporter la fiche de preuve',
        'governance.dialog.select_item_first': 'Sélectionnez d’abord un élément Processus/ADR/KA.',
        'governance.dialog.evidence_sheet_build_failed': 'Impossible de générer la fiche de preuve\n{error}',
        'governance.dialog.export_failed': 'Échec de l’export\n{error}',
        'governance.dialog.evidence_exported_to': 'Preuve exportée vers\n{path}',
        'model.process.debug.current_user': 'Utilisateur actuel : {name} ({role})',
        'model.process.debug.selected_process': 'Processus sélectionné : {name} | version={v} | statut={s} | classification={c}',
        'model.process.debug.editable': 'Modifiable : {value} — {reason}',
        'model.process.debug.publishable': 'Publiable : {value} — {reason}',
        'model.process.dialog.discard_draft_title': 'Ignorer le brouillon',
        'model.process.dialog.discard_unsaved': 'Ignorer le brouillon non enregistré actuel ?',
        'model.process.dialog.discard_and_open_selected': 'Ignorer le brouillon non enregistré actuel et ouvrir le processus sélectionné ?',
        'model.process.dialog.process_title': 'Processus',
        'model.process.dialog.no_process_available': 'Aucun processus disponible. Cliquez sur Nouveau pour en créer un.',
        'model.process.dialog.task_filter_cleared_title': 'Filtre des tâches réinitialisé',
        'model.process.dialog.task_filter_cleared_msg': 'La tâche ajoutée/mise à jour ne correspondait pas au filtre actuel. Le filtre a été réinitialisé pour afficher toutes les tâches.',
        'model.process.dialog.owner_validator_required': 'Le propriétaire et le validateur sont requis pour publier.',
        'model.process.dialog.effective_date_required': 'La date d’effet est requise pour publier.',
        'model.process.dialog.selected_process_missing': 'Le processus sélectionné n’existe plus.',
        'model.process.calendar.select_effective_date': 'Sélectionner la date d’effet',
        'model.process.calendar.select_adr_effective_date': 'Sélectionner la date d’effet de l’ADR',
        'model.process.calendar.day_mo': 'Lu',
        'model.process.calendar.day_tu': 'Ma',
        'model.process.calendar.day_we': 'Me',
        'model.process.calendar.day_th': 'Je',
        'model.process.calendar.day_fr': 'Ve',
        'model.process.calendar.day_sa': 'Sa',
        'model.process.calendar.day_su': 'Di',
        'model.process.dialog.review_title': 'Revue',
        'model.process.dialog.review_timestamp_updated': 'Horodatage de revue mis à jour.',
        'model.process.dialog.workflow_title': 'Workflow',
        'impact.title': 'Analyse des impacts',
        'impact.inbox': 'Corrections ({count})',
        'impact.owner': 'Mes corrections demandées',
        'impact.owner_hint': 'Ouvrez la fiche concernée. Modifiez le brouillon ou créez une nouvelle version, corrigez le contenu et actualisez le lien avec la procédure. Soumettez la fiche pour approbation. Le réviseur vérifiera la correction publiée.',
        'impact.waiting': 'La vérification exige un contenu corrigé et approuvé, lié à la procédure de remplacement.',
        'impact.withdrawn': 'La procédure a été retirée. Supprimez le lien et publiez le contenu corrigé avant vérification.',
        'impact.correction': 'Correction approuvée n° {id} · {version}',
        'impact.open_correction': 'Ouvrir la correction',
        'impact.deleted': 'Fiche supprimée n° {id}',
        'impact.request': 'Modification demandée',
        'impact.legacy': 'Décision manuelle antérieure sans identifiant de correction enregistré.',
        'impact.button': 'Analyses d’impact ({count})',
        'impact.hint': 'Examinez chaque fiche concernée par une révision ou un retrait. Justifiez le maintien du lien historique ou demandez une révision et vérifiez ensuite le nouveau contenu. Cette décision ne modifie pas la fiche et ne la republie pas.',
        'impact.asset': 'Fiche de connaissance',
        'impact.source': 'Procédure initiale',
        'impact.target': 'Remplacement',
        'impact.created': 'Ouverture',
        'impact.state': 'Statut',
        'impact.pending': 'En attente',
        'impact.revise': 'Révision requise',
        'impact.reviewed': 'Examinée',
        'impact.keep': 'Conserver le lien historique',
        'impact.done': 'Révision vérifiée',
        'impact.history': 'Inclure les analyses terminées',
        'impact.open': 'Ouvrir la fiche',
        'impact.reason': 'Motif ou preuve de vérification (obligatoire)',
        'impact.empty': 'Aucune analyse d’impact disponible.',
        'impact.required': 'Indiquez le motif ou les éléments vérifiés.',
        'impact.unavailable': 'Cette analyse n’est plus disponible. Vérifiez votre affectation et actualisez.',
        'impact.close': 'Fermer',
        'process.v2.lifecycle.superseded': 'Remplacé',
        'process.v2.filter.option.superseded': 'Remplacés uniquement',
        'model.process.dialog.confirm_retire': 'Retirer ce processus ? Les liens existants seront conservés. Les fiches actives liées à la version en vigueur seront signalées pour examen.',
        'model.process.dialog.retire_denied': 'Seul un administrateur peut retirer une procédure publiée ou remplacée.',
        'model.process.dialog.referenced': 'Ce brouillon est encore lié à d’autres enregistrements. Examinez ces liens avant sa suppression.',
        'model.process.dialog.pending': 'Terminez ou abandonnez d’abord la révision en cours.',
        'model.process.dialog.refresh': 'Cette procédure ou vos droits ont changé. Actualisez et réessayez.',
        'model.process.dialog.delete_denied': 'Seuls le rédacteur responsable ou un administrateur peuvent supprimer ce brouillon.',
        'model.process.dialog.restricted_request_access': 'Accès restreint. Demandez l’accès à l’administrateur. {reason}',
        'model.process.dialog.delete_only_draft': 'Seuls les brouillons peuvent être supprimés. Un administrateur peut retirer un processus publié ou remplacé.',
        'model.process.dialog.confirm_delete_process': 'Supprimer le processus ?',
        'model.process.dialog.delete_failed_title': 'Échec de suppression',
        'model.process.dialog.delete_failed_msg': 'Impossible de supprimer le processus brouillon #{id} : {error}',
        'model.process.dialog.confirm_discard_title': 'Confirmer l’annulation',
        'model.process.dialog.confirm_discard_msg': 'Ignorer ce brouillon vide sans titre ? Cette action est irréversible.',
        'model.process.dialog.select_effective_date_title': "Sélectionner la date d'effet",
        'model.ka.dialog.select_effective_date_title': "Sélectionner la date d'effet de la fiche de décision",
        'model.process.designer_title': 'Concepteur de processus',
        'model.process.designer_subtitle': 'Créer et modifier les définitions de processus et la séquence de tâches.',
        'model.process.search_label': 'Rechercher :',
        'model.process.filter.include_draft': 'Inclure Brouillon',
        'model.process.filter.include_under_review': 'Inclure En validation',
        'model.process.selected_id_template': 'ID du processus sélectionné : {value}',
        'model.process.field.name': 'Nom :',
        'model.process.field.desc': 'Desc. :',
        'model.process.filter_tasks_label': 'Filtrer les tâches :',
        'model.process.debug.current_user_default': 'Utilisateur actuel : —',
        'model.process.debug.selected_process_default': 'Processus sélectionné : —',
        'model.process.debug.editable_default': 'Modifiable : —',
        'model.process.debug.publishable_default': 'Publiable : —',
        'model.process.action_help_hint': "Aide sur les actions : survolez un bouton pour voir pourquoi il est activé/désactivé.",
        'model.process.no_process_selected': 'Aucun processus sélectionné',
        'model.process.section.details': 'Détails du processus',
        'model.process.section.governance': 'Gouvernance',
        'model.process.section.tasks': 'Tâches',
        'model.process.section.explain': 'Explication',
        'model.process.heading.id': 'ID',
        'model.process.heading.process_name': 'Nom du processus',
        'model.process.heading.employee': 'Employé',
        'model.process.heading.category': 'Catégorie',
        'model.process.heading.subtype': 'Sous-type',
        'model.process.heading.classification': 'Classification',
        'model.process.heading.group': 'Groupe',
        'model.process.heading.task_label': 'Libellé de tâche',
        'model.process.button.new': '🆕 Nouveau',
        'model.process.button.bookmark': '☆ Favori',
        'model.process.button.view_feedback': 'Voir les retours',
        'model.process.button.add_task': '➕ Ajouter une tâche',
        'model.process.button.edit_task': '✏️ Modifier la tâche',
        'model.process.button.delete_task': '🗑️ Supprimer la tâche',
        'model.process.button.move_up': '↑ Monter',
        'model.process.button.move_down': '↓ Descendre',
        'model.process.button.save': '💾 Enregistrer',
        'model.process.button.submit_review': 'Soumettre à validation',
        'model.process.button.approve_publish': 'Approuver et publier',
        'model.process.button.create_version': 'Créer une nouvelle version',
        'model.process.button.retire': 'Retirer',
        'model.process.button.mark_reviewed': 'Marquer comme revu',
        'model.process.button.delete': '🗑️ Supprimer',
        'model.process.button.discard_draft': 'Ignorer le brouillon',
        'model.process.button.request_access': "Demander l'accès",
        'model.process.menu.edit_task': 'Modifier la tâche',
        'model.process.menu.delete_task': 'Supprimer la tâche',
        'model.process.tooltip.save': 'Enregistrer les modifications du brouillon',
        'model.process.tooltip.delete': 'Supprimer le brouillon sans liens (rédacteur responsable ou administrateur)',
        'model.process.tooltip.discard': 'Ignorer le brouillon vide sans titre',
        'model.process.tooltip.add_task': 'Ajouter une tâche',
        'model.process.tooltip.edit_task': 'Modifier la tâche sélectionnée',
        'model.process.tooltip.delete_task': 'Supprimer la tâche sélectionnée',
        'model.process.tooltip.move_up': 'Monter la tâche sélectionnée',
        'model.process.tooltip.move_down': 'Descendre la tâche sélectionnée',
        'model.process.tooltip.submit_review': 'Soumettre le brouillon à validation',
        'model.process.tooltip.approve_publish': 'Approuver et publier',
        'model.process.tooltip.create_version': 'Créer la prochaine version mineure à partir du processus publié',
        'model.process.tooltip.retire': 'Retirer le processus',
        'model.process.tooltip.mark_reviewed': 'Marquer la revue terminée pour un processus publié',
        'model.process.tooltip.date_picker': 'Choisir une date dans le calendrier',
        'model.process.tooltip.request_access': "Contactez l'administrateur pour demander l'accès.",
        'model.process.tooltip.bookmark': 'Enregistrer cet élément dans Mon travail.',
        'model.ka.dialog.admin_editor_required': 'Administrateur/Éditeur requis pour enregistrer un brouillon de fiche de décision.',
        'model.ka.dialog.delete_only_draft_admin': 'Suppression autorisée uniquement pour fiche de décision en brouillon par administrateur.',
        'strategy.tab.overview': "Vue d'ensemble",
        'strategy.tab.editor': 'Éditeur de stratégie',
        'strategy.tab.objectives': 'Objectifs',
        'strategy.tab.domains': 'Domaines prioritaires',
        'strategy.tab.roadmap': 'Feuille de route',
        'strategy.tab.kpi': 'Cibles d\'indicateurs de performance',
        'strategy.tab.review': 'Revue / décisions',
        'strategy.tab.candidates': 'Candidats issus des retours',
        'strategy.overview.none': 'Aucune stratégie active.',
        'strategy.overview.title': 'Vue d’ensemble de la stratégie KM',
        'strategy.editor.strategy': 'Stratégie',
        'sharing.tab.onboarding': 'Intégration',
        'sharing.tab.routines': 'Routines de contribution',
        'sharing.tab.communities': 'Communautés',
        'sharing.tab.feedback': 'Retours / amélioration',
        'sharing.tab.recognition': 'Reconnaissance',
        'sharing.metrics': 'Intégration finalisée : {onboarding_completed}/{onboarding_total} | Routines actives : {active_routines} | Communautés : {active_communities} | Retours ouverts/résolus : {feedback_open}/{feedback_resolved} | Promotions : {feedback_promotions_total} | Actions d’amélioration ouvertes/en retard : {improvement_actions_open}/{improvement_actions_overdue} | Entrées de reconnaissance : {recognition_entries}',
        'search.bookmark.off': '☆ Favori',
        'search.bookmark.on': '⭐ En favori',
        'search.ask.label': 'Question :',
        'search.ask.placeholder': 'Saisissez votre question...',
        'search.ask.button': 'Rechercher',
        'search.explain': 'Recherche par nom de processus, description ou mot-clé de tâche.',
        'search.results.summary': 'Résultats : 0',
        'search.feedback.solved': 'Résolu ✅',
        'search.feedback.not_solved': 'Non résolu ❌',
        'search.feedback.helpful': 'Utile ✅',
        'search.feedback.not_helpful': 'Peu utile ❌',
        'search.hint.run_ask': 'Lancez d’abord une recherche',
        'search.hint.save_to_my_work': 'Enregistrer cet élément dans Mon travail.',
        'search.hint.select_process_first': 'Sélectionnez d’abord un processus.',
        'search.hint.open_saved_asset_first': 'Ouvrez d’abord un actif enregistré.',
        'search.dialog.bookmark_unavailable_title': 'Favori indisponible',
        'search.bookmark.unavailable_restricted': 'Favori indisponible (accès restreint)',
        'search.bookmark.remove': 'Retirer le favori',
        'search.bookmark.add': 'Ajouter aux favoris',
        'search.hint.open_ka_first': 'Ouvrez d’abord un résultat d’article de connaissance',
        'search.action.open_selected': 'Ouvrir la sélection',
        'search.hint.select_result_first': 'Sélectionnez d’abord une ligne de résultat',
        'search.hint.open_selected_result': 'Ouvrir le résultat sélectionné',
        'search.hint.double_click': 'Astuce : double-cliquez un résultat pour l’ouvrir.',
        'search.empty.no_results': 'Aucun résultat correspondant. Essayez un autre mot-clé ou une formulation plus large.',
        'search.hint.log_solved': 'Enregistrer « résolu » pour cette requête',
        'search.hint.log_not_solved': 'Enregistrer « non résolu » pour cette requête',
        'search.feedback.recorded': 'Retour enregistré',
        'search.hint.submit_new_query': 'Soumettez une nouvelle requête pour envoyer un autre retour',
        'search.dialog.access_restricted_title': 'Accès restreint',
        'search.hint.log_ka_helpful': 'Enregistrer un retour utile sur un article de connaissance',
        'search.hint.log_ka_not_helpful': 'Enregistrer un retour peu utile sur un article de connaissance',
        'search.feedback.ka_recorded': 'Retour sur article de connaissance enregistré',
        'search.v2.help.icon': '?',
        'search.v2.help.tooltip': 'Comment fonctionne la recherche',
        'search.v2.help.title': 'Comment fonctionne la recherche',
        'search.v2.help.body': "La recherche utilise une correspondance par mots-clés sur :\n\n  • Les noms et descriptions des processus\n  • Les titres et contenus des actifs de connaissance\n  • Les étiquettes et catégories\n\nAstuces :\n  • Utilisez des mots-clés simples (ex. « intégration » plutôt que « comment intégrer »)\n  • Essayez des synonymes si vous ne trouvez pas\n  • Utilisez les filtres pour affiner par type ou statut\n  • Seuls les éléments que vous pouvez consulter apparaissent dans les résultats.",
        'search.v2.help.close': 'Fermer',
        'search.v2.search.placeholder': "Essayez : « calcul taxes », « processus d’intégration », « réponse incident »",
        'search.v2.search.button': '\U0001f50d  Rechercher',
        'search.v2.search.icon': '\U0001f50d',
        'search.v2.filter.type.label': 'Type :',
        'search.v2.filter.status.label': 'Statut :',
        'search.v2.filter.type.all': 'Tous les types',
        'search.v2.filter.type.processes': 'Processus',
        'search.v2.filter.type.knowledge_articles': 'Articles de connaissance',
        'search.v2.filter.type.decision_records': 'Fiches de décision',
        'search.v2.filter.type.procedures': 'Procédures',
        'search.v2.filter.type.faqs': 'FAQ',
        'search.v2.filter.type.checklists': 'Listes de contrôle',
        'search.v2.filter.type.lessons_learned': 'Leçons apprises',
        'search.v2.filter.status.all': 'Tous les statuts',
        'search.v2.filter.status.published': 'Publié',
        'search.v2.filter.status.under_review': 'En revue',
        'search.v2.filter.status.draft': 'Brouillon',
        'search.v2.results.count_fmt': 'Résultats : {count} trouvé(s)',
        'search.v2.results.count_zero': '0 résultat',
        'search.v2.results.count_filtered_fmt': 'Résultats : {shown} affichés ({total} au total)',
        'search.v2.empty.initial.title': 'Saisissez votre question ci-dessus pour commencer la recherche',
        'search.v2.empty.initial.subtitle': 'Recherchez parmi tous les processus et actifs de connaissance auxquels vous avez accès.',
        'search.v2.empty.no_results.title': "Aucun résultat pour '{query}'",
        'search.v2.empty.no_results.subtitle': "Essayez d'autres mots-clés ou vérifiez l'orthographe.",
        'search.v2.preview.empty': 'Sélectionnez un résultat pour voir les détails',
        'search.v2.preview.summary_label': 'Résumé',
        'search.v2.preview.owner_label': 'Propriétaire',
        'search.v2.preview.updated_label': 'Dernière mise à jour',
        'search.v2.preview.tags_label': 'Étiquettes',
        'search.v2.preview.action.open': 'Ouvrir',
        'search.v2.preview.action.bookmark': '☆ Favori',
        'search.v2.preview.action.bookmarked': '⭐ En favori',
        'search.v2.preview.restricted_message': "Vous n'avez pas accès au contenu de cet élément. Contactez le propriétaire pour demander l'accès.",
        'search.v2.preview.no_excerpt': 'Aucun aperçu disponible.',
        'search.v2.preview.unknown_owner': '—',
        'search.v2.preview.unknown_date': '—',
        'search.v2.preview.no_tags': '—',
        'search.v2.feedback.context_label': 'Ce résultat vous a-t-il été utile ? Dites-le nous :',
        'search.v2.feedback.toast': 'Merci pour votre retour !',
        'search.v2.feedback.help.icon': '?',
        'search.v2.feedback.help.tooltip': 'À propos des retours',
        'search.v2.feedback.help.title': 'À propos des retours',
        'search.v2.feedback.help.body': 'Vos retours aident à améliorer la base de connaissances.\n\n  • Résolu / Non résolu — pour les procédures, FAQs et articles. Indiquez si cette ressource a résolu votre problème.\n\n  • Utile / Peu utile — pour l’utilité générale. Indiquez si le contenu correspondait à votre besoin.\n\nVos retours sont anonymes et permettent aux propriétaires d’identifier les manques et d’améliorer le contenu.',
        'search.v2.lock.tooltip': "Vous n'avez pas accès au contenu de cet élément. Contactez le propriétaire pour demander l'accès.",
        'search.v2.type_badge.process': 'Processus',
        'search.v2.type_badge.knowledge_article': 'Article de connaissance',
        'search.v2.type_badge.decision_record': 'Fiche de décision',
        'search.v2.type_badge.procedure': 'Procédure',
        'search.v2.type_badge.faq': 'FAQ',
        'search.v2.type_badge.checklist': 'Checklist',
        'search.v2.type_badge.lessons_learned': 'Leçons apprises',
        'my_work.title': 'Espace de travail adaptatif par rôle',
        'my_work.role_summary': 'Rôle actif : {role}. Les onglets reflètent les actions et capacités autorisées.',
        'my_work.action.refresh': 'Actualiser',
        'my_work.action.open': 'Ouvrir',
        'my_work.table.type': 'Type',
        'my_work.table.id': 'ID',
        'my_work.table.title': 'Titre',
        'my_work.table.status': 'Statut',
        'my_work.table.why_here': 'Pourquoi cet élément apparaît',
        'my_work.table.next_actor': 'Qui agit ensuite',
        'my_work.table.when': 'Échéance / date utile',
        'my_work.table.action': 'Action principale',
        'my_work.hint.select_row_open': 'Sélectionnez une ligne pour l’ouvrir.',
        'my_work.empty.default': 'Aucun élément à afficher.',
        'my_work.hint.select_item': 'Sélectionnez un élément pour continuer.',
        'my_work.hint.read_only': 'Accès en lecture seule : vous pouvez ouvrir cet élément, mais les actions workflow ne sont pas disponibles.',
        'my_work.dialog.open_title': 'Ouverture',
        'my_work.dialog.item_not_openable': 'Cet élément ne peut pas être ouvert.',
        'my_work.dialog.action_unavailable_title': 'Action indisponible',
        'knowledge_audit.filters.status': 'Statut',
        'knowledge_audit.action.open_process': 'Ouvrir le processus',
        'knowledge_audit.action.create_ka': 'Créer un article de connaissance',
        'knowledge_audit.action.create_adr': 'Créer une fiche de décision',
        'knowledge_audit.action.open_item': 'Ouvrir l’élément',
        'knowledge_audit.action.open_review_calendar': 'Ouvrir le calendrier de revue',
        'knowledge_audit.action.open_governance': 'Ouvrir Gouvernance',
        'knowledge_audit.action.create_ka_from_query': 'Créer un article de connaissance depuis la requête',
        'knowledge_audit.action.open_search': 'Ouvrir Recherche',
        'knowledge_audit.action.open_strategy': 'Ouvrir Stratégie',
        'knowledge_audit.action.open_validation_queue': 'Ouvrir la file de validation',
        'knowledge_audit.action.open_admin': 'Ouvrir Administration',
        'knowledge_audit.filters.title': 'Filtres d’audit',
        'knowledge_audit.filters.scope': 'Périmètre',
        'knowledge_audit.filters.institution': 'Institution',
        'knowledge_audit.filters.department': 'Département',
        'knowledge_audit.filters.type': 'Type',
        'knowledge_audit.filters.refresh': 'Actualiser',
        'knowledge_audit.summary.title': "Synthèse de l’audit des connaissances",
        'governance.validation.title': 'File de validation',
        'governance.validation.subtitle': 'Éléments en attente de décision pré-publication par le validateur assigné.',
        'governance.review.title': 'Calendrier de revue',
        'governance.review.subtitle': 'Éléments publiés qui vous sont assignés pour la revue périodique (post-publication).',
        'governance.filter.type': 'Type',
        'governance.filter.status': 'Statut',
        'governance.filter.classification': 'Classification',
        'governance.filter.only_mine': 'Uniquement les éléments qui me sont assignés',
        'governance.review.filter.range': 'Période',
        'governance.review.filter.from': 'Du',
        'governance.review.filter.to': 'Au',
        'governance.review.filter.only_mine': 'Uniquement assignés à moi',
        'governance.action.export_queue': 'Exporter la file',
        'governance.action.export_review_calendar': 'Exporter le calendrier',
        'governance.action.export_overdue': 'Exporter les retards',
        'governance.action.export_returned': 'Exporter les retours pour corrections',
        'governance.action.export_stuck': 'Exporter les cas bloqués/exception',
        'governance.action.refresh': 'Actualiser',
        'governance.action.open': 'Ouvrir',
        'governance.action.approve_publish': 'Approuver la publication',
        'governance.action.request_changes': 'Demander des modifications',
        'governance.action.mark_reviewed': 'Marquer comme revu',
        'governance.action.mark_reviewed_periodic': 'Marquer comme revu (périodique)',
        'governance.actions.title': 'Actions',
        'governance.status.ready': 'Prêt',
        'governance.review.section.overdue': 'Revues en retard',
        'governance.review.section.upcoming': 'Revues à venir',
        'governance.hint.select_validation_item': 'Sélectionnez un élément pour continuer. Les actions de validation s’appliquent aux éléments en revue.',
        'governance.hint.select_review_row': 'Sélectionnez une ligne pour agir. Le calendrier de revue prend en charge uniquement les actions de revue périodique.',
        'governance.dialog.select_review_start': 'Sélectionner le début de période',
        'governance.dialog.select_review_end': 'Sélectionner la fin de période',
        'governance.dialog.action_unavailable': 'Action indisponible',
        'governance.dialog.open_title': 'Ouverture',
        'governance.dialog.feedback_title': 'Retour',
        'governance.dialog.no_feedback': 'Aucun retour trouvé pour cet élément.',
        'governance.table.type': 'Type',
        'governance.table.title': 'Titre',
        'governance.table.status': 'Statut',
        'governance.table.classification': 'Classification',
        'governance.table.access_group': 'Groupe d’accès',
        'governance.table.owner': 'Propriétaire',
        'governance.table.validator': 'Validateur',
        'governance.table.effective_date': 'Date d’effet',
        'governance.table.next_review_date': 'Date de prochaine révision',
        'governance.table.age_days': 'Âge (jours)',
        'governance.table.due_date': 'Date d’échéance',
        'knowledge_audit.card.coverage.title': 'Lacunes de couverture',
        'knowledge_audit.card.coverage.subtitle': 'Liens KA/ADR manquants',
        'knowledge_audit.audit.reco.coverage_one': 'Compléter les liens publiés manquants pour {count} processus.',
        'knowledge_audit.audit.reco.overdue_one': 'Revoir {count} élément publié en retard et fixer sa prochaine échéance.',
        'knowledge_audit.audit.reco.missing_schedule': 'Fixer les dates de revue manquantes pour {count} éléments publiés.',
        'knowledge_audit.audit.reco.missing_schedule_one': 'Fixer la date de revue manquante pour {count} élément publié.',
        'knowledge_audit.audit.reco.missing_validator_one': 'Désigner un validateur pour {count} élément publié.',
        'knowledge_audit.audit.reco.dependency_one': 'Réexaminer la charge de {count} acteur aux responsabilités concentrées.',
        'knowledge_audit.audit.reco.unsolved_one': 'Créer un article pour répondre à {count} requête récurrente non résolue.',
        'knowledge_audit.audit.reco.low_help_one': 'Améliorer {count} article jugé peu utile.',
        'knowledge_audit.audit.reco.slow_topics_one': 'Analyser la lenteur de recherche pour {count} requête fréquente.',
        'knowledge_audit.card.review.detail': 'Retards {overdue} · Sans date {dates} · Sans validateur {validators}',
        'knowledge_audit.audit.health.unavailable': 'Score indisponible. La sélection ne contient aucun processus publié.',
        'knowledge_audit.audit.health.details': '{day} · H = max(0, 100 − 5C − 5O − 5S − 3G)\nC (couverture) = {c} · O (retards) = {o} · S (sans date) = {s} · G (éléments concernés) = {g}\nScore heuristique. Les limites et exclusions figurent dans l’aide.',
        'knowledge_audit.filters.all': 'Tous',
        'knowledge_audit.filters.global': 'Global',
        'knowledge_audit.column.pid': 'ID du processus',
        'knowledge_audit.column.process': 'Processus',
        'knowledge_audit.column.department': 'Département',
        'knowledge_audit.column.has_ka': 'Article publié',
        'knowledge_audit.column.has_adr': 'Décision publiée',
        'knowledge_audit.column.status': 'Statut',
        'knowledge_audit.column.type': 'Type',
        'knowledge_audit.column.id': 'ID',
        'knowledge_audit.column.title': 'Titre',
        'knowledge_audit.column.owner': 'Propriétaire',
        'knowledge_audit.column.validator': 'Validateur',
        'knowledge_audit.column.next_review': 'Prochaine revue',
        'knowledge_audit.column.gap': 'Type de lacune',
        'knowledge_audit.column.actor': 'Acteur',
        'knowledge_audit.column.process_count': 'Processus',
        'knowledge_audit.column.task_count': 'Tâches',
        'knowledge_audit.column.in': 'Transferts entrants',
        'knowledge_audit.column.out': 'Transferts sortants',
        'knowledge_audit.column.risk': 'Risque',
        'knowledge_audit.column.query': 'Requête',
        'knowledge_audit.column.count': 'Recherches',
        'knowledge_audit.column.success': 'Taux de réussite',
        'knowledge_audit.column.matches': 'Actifs trouvés',
        'knowledge_audit.column.signal': 'Signal',
        'knowledge_audit.column.age': 'Ancienneté',
        'knowledge_audit.column.assigned': 'Attribution',
        'knowledge_audit.column.feedback_id': 'ID du retour',
        'knowledge_audit.column.category': 'Catégorie',
        'knowledge_audit.column.promotion_status': 'Statut de promotion',
        'knowledge_audit.column.disposition': 'Décision d’audit',
        'knowledge_audit.column.assigned_to': 'Responsable',
        'knowledge_audit.column.rationale': 'Justification',
        'knowledge_audit.column.created': 'Création',
        'knowledge_audit.column.updated': 'Mise à jour',
        'knowledge_audit.card.review.title': 'Lacunes de revue',
        'knowledge_audit.card.review.subtitle': 'Retards, dates ou validateurs manquants',
        'knowledge_audit.card.dependency.title': 'Risques de dépendance',
        'knowledge_audit.card.dependency.subtitle': 'Concentration des acteurs et goulots',
        'knowledge_audit.card.search.title': 'Écarts recherche-offre',
        'knowledge_audit.card.search.subtitle': 'Demande non couverte ou non résolue',
        'knowledge_audit.card.governance.title': 'Intégrité de gouvernance',
        'knowledge_audit.card.governance.subtitle': 'Problèmes de cohérence métadonnées/workflow',
        'knowledge_audit.section.coverage': 'Lacunes de couverture',
        'knowledge_audit.section.review': 'Lacunes de revue',
        'knowledge_audit.section.dependency': 'Risque de dépendance',
        'knowledge_audit.section.search': 'Demande de recherche vs offre de connaissances',
        'knowledge_audit.section.governance': 'Lacunes de gouvernance',
        'knowledge_audit.section.promoted_feedback': 'Retours promus',
        'knowledge_audit.section.recommendations': 'Recommandations',
        'search.table.type': 'Type',
        'search.table.name': 'Nom',
        'search.table.status': 'Statut',
        'search.table.version': 'Version',
        'search.table.classification': 'Classification',
        'search.restricted.process': '[Accès refusé] processus #{id}',
        'search.restricted.asset': '[Accès refusé] actif #{id}',
        'search.restricted.status': 'Accès refusé',
        'search.common.none': '—',
        'strategy.field.title': 'Titre',
        'strategy.field.summary': 'Résumé',
        'strategy.field.context_problem': 'Contexte/Problème',
        'strategy.field.scope': 'Périmètre',
        'strategy.field.version': 'Version',
        'strategy.field.owner_actor_id': 'ID acteur propriétaire',
        'strategy.field.reviewer_actor_id': 'ID acteur validateur',
        'strategy.field.effective_date': 'Date d’effet (AAAA-MM-JJ)',
        'strategy.field.review_frequency': 'Fréquence de révision',
        'strategy.field.next_review_date': 'Date de prochaine révision (AAAA-MM-JJ)',
        'strategy.field.notes': 'Notes',
        'strategy.action.new_draft': 'Nouveau brouillon',
        'strategy.action.save': 'Enregistrer',
        'strategy.action.submit': 'Soumettre',
        'strategy.action.request_changes': 'Demander des modifications',
        'strategy.action.activate': 'Activer',
        'strategy.action.archive': 'Archiver',
        'strategy.action.export_evidence': 'Exporter les preuves',
        'strategy.action.add': 'Ajouter',
        'strategy.action.delete_selected': 'Supprimer la sélection',
        'strategy.candidate.action.mark_incorporated': 'Marquer incorporé',
        'strategy.candidate.action.keep_pending': 'Garder en attente',
        'strategy.candidate.action.reject': 'Rejeter le candidat',
        'strategy.candidate.action.superseded': 'Marquer remplacé/obsolète',
        'strategy.overview.none_yet': 'Aucune stratégie active pour le moment.',
        'strategy.dialog.denied_title': 'Refusé',
        'strategy.dialog.only_editor_admin': 'Seuls Éditeur/Admin peuvent créer des brouillons de stratégie.',
        'strategy.dialog.request_changes_title': 'Demander des modifications',
        'strategy.dialog.comments_for_editor': 'Commentaires pour l’éditeur :',
        'strategy.dialog.changes_requested': 'Modifications demandées',
        'strategy.dialog.exported_title': 'Exporté',
        'strategy.dialog.exported_body': 'Preuves de stratégie exportées vers :\n{path}',
        'strategy.new.default_title': 'Nouvelle stratégie KM',
        'strategy.event.submitted_for_review': 'Soumis pour revue stratégique',
        'strategy.event.approved_activated': 'Approuvé et activé',
        'strategy.event.archived_by_admin': 'Archivé par l’administrateur',
        'sharing.common.yes': 'Oui',
        'sharing.common.no': 'Non',
        'sharing.common.none': '—',
        'sharing.common.all': 'Tous',
        'sharing.common.apply': 'Appliquer',
        'sharing.community.unassigned': 'Non assigné',
        'sharing.status.active': 'Actif',
        'sharing.status.inactive': 'Inactif',
        'sharing.status.overdue_fmt': '{status} (En retard)',
        'sharing.feedback.fallback_title': 'Retour #{id}',
        'sharing.feedback.heading': 'Suggestions / Amélioration',
        'sharing.routines.heading': 'Routines de contribution',
        'sharing.communities.heading': 'Communautés de pratique',
        'sharing.recognition.heading': 'Journal de reconnaissance',
        'sharing.onboarding.title': 'Checklist d’intégration adaptée au rôle',
        'sharing.onboarding.action.mark_completed': 'Marquer la sélection comme complétée',
        'sharing.onboarding.action.add_item': 'Ajouter un élément d’intégration',
        'sharing.routine.action.create': 'Créer une routine',
        'sharing.community.action.create': 'Créer une communauté',
        'sharing.community.action.join_selected': 'Rejoindre la sélection',
        'sharing.community.action.add_highlight': 'Ajouter un point saillant',
        'sharing.community.highlights': 'Points saillants de la communauté',
        'sharing.feedback.filter.category': 'Catégorie',
        'sharing.feedback.filter.status': 'Statut',
        'sharing.feedback.action.submit': 'Soumettre un retour',
        'sharing.feedback.action.resolve_selected': 'Résoudre la sélection',
        'sharing.feedback.action.promote_audit': 'Promouvoir → entrée audit',
        'sharing.feedback.action.promote_strategy': 'Promouvoir → candidat stratégie',
        'sharing.feedback.action.promote_improvement': 'Promouvoir → action d’amélioration',
        'sharing.feedback.action.review_promotion': 'Revoir la promotion sélectionnée',
        'sharing.feedback.action.set_audit_disposition': 'Définir la disposition entrée audit',
        'sharing.feedback.action.export_dossier': 'Exporter le dossier de retours',
        'sharing.feedback.linked_promotions': 'Promotions liées',
        'sharing.improvement.title': 'Actions d’amélioration',
        'sharing.improvement.action.set_in_progress': 'Passer à En cours',
        'sharing.improvement.action.set_closed': 'Passer à Clôturé',
        'sharing.recognition.action.issue': 'Attribuer une reconnaissance',
        'my_work.action.view_feedback': 'Voir les retours',
        'my_work.action.submit_for_review': 'Soumettre pour revue',
        'my_work.action.open_for_revision': 'Ouvrir pour révision',
        'my_work.action.review': 'Revoir',
        'my_work.action.approve_publish': 'Approuver la publication',
        'my_work.action.request_changes': 'Demander des modifications',
        'my_work.action.mark_reviewed': 'Marquer comme revu',
        'my_work.action.fix': 'Corriger',
        'my_work.tab.recent_items.title': 'Éléments récents',
        'my_work.tab.recent_items.subtitle': 'Connaissances consultées récemment.',
        'my_work.tab.saved_items.title': 'Éléments enregistrés',
        'my_work.tab.saved_items.subtitle': 'Enregistrés pour un accès rapide.',
        'my_work.tab.accessible_published.title': 'Éléments publiés accessibles',
        'my_work.tab.accessible_published.subtitle': 'Connaissances actuellement disponibles pour vous.',
        'my_work.tab.my_drafts.title': 'Mes brouillons',
        'my_work.tab.my_drafts.subtitle': 'Brouillons dont vous êtes responsable.',
        'my_work.tab.returned_changes.title': 'Retournés pour modifications',
        'my_work.tab.returned_changes.subtitle': 'Éléments renvoyés avec retours du validateur.',
        'my_work.tab.submission_fixes.title': 'En attente de corrections de soumission',
        'my_work.tab.submission_fixes.subtitle': 'Brouillons qui ne peuvent pas encore être soumis à validation.',
        'my_work.tab.submitted_waiting.title': 'En attente du validateur',
        'my_work.tab.submitted_waiting.subtitle': 'Éléments soumis en attente de validation.',
        'my_work.tab.published_due_revision.title': 'Éléments publiés à réviser',
        'my_work.tab.published_due_revision.subtitle': 'Éléments publiés dont vous êtes propriétaire et qui peuvent nécessiter une mise à jour de contenu.',
        'my_work.tab.validation_assigned.title': 'File de validation qui m’est assignée',
        'my_work.tab.validation_assigned.subtitle': 'Éléments en attente de votre décision de validation (pré-publication).',
        'my_work.tab.periodic_assigned.title': 'Revues périodiques qui me sont assignées',
        'my_work.tab.periodic_assigned.subtitle': 'Éléments publiés qui vous sont assignés pour revue périodique.',
        'my_work.tab.overdue_assigned.title': 'Revues en retard qui me sont assignées',
        'my_work.tab.overdue_assigned.subtitle': 'Éléments publiés assignés à vous et en retard de revue périodique.',
        'my_work.tab.recently_reviewed.title': 'Récemment revus par moi',
        'my_work.tab.recently_reviewed.subtitle': 'Votre activité récente de revue périodique.',
        'my_work.tab.returned_sent_back.title': 'Décisions retournées / renvoyées',
        'my_work.tab.returned_sent_back.subtitle': 'Éléments que vous avez renvoyés avec demande de modifications.',
        'my_work.tab.stuck_items.title': 'Éléments bloqués',
        'my_work.tab.stuck_items.subtitle': 'Éléments bloqués dans le workflow et nécessitant une intervention.',
        'my_work.tab.broken_governance.title': 'Gouvernance orpheline / défaillante',
        'my_work.tab.broken_governance.subtitle': 'Éléments présentant des problèmes d’intégrité de gouvernance.',
        'my_work.tab.overdue_issues.title': 'Problèmes de gouvernance en retard',
        'my_work.tab.overdue_issues.subtitle': 'Éléments publiés avec échéances de revue dépassées.',
        'my_work.tab.exception_queue.title': 'File des exceptions',
        'my_work.tab.exception_queue.subtitle': 'Cas exceptionnels nécessitant supervision.',
        'my_work.tab.global_snapshot.title': 'Vue globale',
        'my_work.tab.global_snapshot.subtitle': 'Charge de travail de gouvernance à haut niveau.',
        'my_work.empty.my_drafts': 'Aucun brouillon ne vous est assigné actuellement.',
        'my_work.empty.returned_changes': 'Aucun élément n’attend actuellement vos mises à jour demandées.',
        'my_work.empty.validation_assigned': 'Aucun élément n’attend actuellement votre décision de validation.',
        'my_work.empty.periodic_assigned': 'Aucun élément publié ne vous est actuellement assigné pour revue périodique.',
        'my_work.empty.overdue_assigned': 'Bonne nouvelle : aucune revue périodique assignée n’est actuellement en retard.',
        'my_work.empty.accessible_published': 'Aucun élément publié n’est actuellement disponible dans votre périmètre d’accès.',
        'my_work.empty.exception_queue': 'Aucune exception de gouvernance ne nécessite d’intervention pour le moment.',
        # Mes tâches – bandeau adapté au rôle, libellés courts d’onglets, popups d’aide, états vides
        'my_tasks.banner.admin': "Vous consultez les problèmes de gouvernance à l’échelle du système. Ce sont des problèmes nécessitant l’attention d’un administrateur pour maintenir la base de connaissances en bonne santé.",
        'my_tasks.banner.editor': "Voici vos brouillons, les retours de validateur à traiter et les éléments publiés dont vous êtes responsable et qui peuvent nécessiter une mise à jour.",
        'my_tasks.banner.reviewer': "Voici les éléments en attente de vos décisions de validation et les revues périodiques qui vous sont assignées.",
        'my_tasks.banner.viewer': "Suivez vos favoris, les éléments récemment consultés et ceux auxquels vous êtes abonné.",
        'my_tasks.tab.stuck_items': 'Éléments bloqués',
        'my_tasks.tab.broken_governance': 'Éléments orphelins',
        'my_tasks.tab.overdue_issues': 'En retard',
        'my_tasks.tab.exception_queue': 'Exceptions',
        'my_tasks.tab.global_snapshot': 'Vue globale',
        'my_tasks.tab.my_drafts': 'Mes brouillons',
        'my_tasks.tab.returned_changes': 'Retournés vers moi',
        'my_tasks.tab.submission_fixes': 'À corriger',
        'my_tasks.tab.submitted_waiting': 'Chez le validateur',
        'my_tasks.tab.published_due_revision': 'À réviser',
        'my_tasks.tab.validation_assigned': 'File de validation',
        'my_tasks.tab.periodic_assigned': 'Revues périodiques',
        'my_tasks.tab.overdue_assigned': 'En retard',
        'my_tasks.tab.recently_reviewed': 'Récemment revus',
        'my_tasks.tab.returned_sent_back': 'Renvoyés',
        'my_tasks.tab.recent_items': 'Éléments récents',
        'my_tasks.tab.saved_items': 'Éléments enregistrés',
        'my_tasks.tab.accessible_published': 'Éléments accessibles',
        'my_tasks.subtitle.stuck_items': 'Éléments bloqués dans le workflow nécessitant votre intervention.',
        'my_tasks.subtitle.broken_governance': 'Éléments auxquels il manque des métadonnées de gouvernance critiques.',
        'my_tasks.subtitle.overdue_issues': 'Éléments publiés avec des échéances de revue dépassées.',
        'my_tasks.subtitle.exception_queue': 'Cas exceptionnels nécessitant la supervision de l’administrateur.',
        'my_tasks.subtitle.global_snapshot': 'Vue d’ensemble de la charge de travail de gouvernance.',
        'my_tasks.subtitle.my_drafts': 'Éléments en cours d’élaboration que vous n’avez pas encore soumis.',
        'my_tasks.subtitle.returned_changes': 'Éléments que les validateurs vous ont renvoyés avec retours.',
        'my_tasks.subtitle.submission_fixes': 'Brouillons qui ne peuvent pas encore être soumis car il manque quelque chose.',
        'my_tasks.subtitle.submitted_waiting': 'Éléments soumis et actuellement en cours de revue.',
        'my_tasks.subtitle.published_due_revision': 'Éléments publiés dont vous êtes propriétaire et qui peuvent nécessiter une mise à jour.',
        'my_tasks.subtitle.validation_assigned': 'Éléments en attente de votre décision de validation initiale.',
        'my_tasks.subtitle.periodic_assigned': 'Éléments publiés que vous devez revoir périodiquement.',
        'my_tasks.subtitle.overdue_assigned': 'Revues périodiques qui vous sont assignées et dont l’échéance est dépassée.',
        'my_tasks.subtitle.recently_reviewed': 'Votre activité récente de revue périodique.',
        'my_tasks.subtitle.returned_sent_back': 'Éléments que vous avez renvoyés aux éditeurs avec demandes de modifications.',
        'my_tasks.subtitle.recent_items': 'Éléments que vous avez consultés récemment.',
        'my_tasks.subtitle.saved_items': 'Éléments que vous avez enregistrés pour un accès rapide.',
        'my_tasks.subtitle.accessible_published': 'Éléments publiés actuellement disponibles dans votre périmètre d’accès.',
        'my_tasks.help.title_fmt': 'À propos : {title}',
        'my_tasks.help.description_label': 'Description',
        'my_tasks.help.action_label': 'Que faire',
        'my_tasks.help.close': 'Fermer',
        'my_tasks.help_icon.tooltip': 'À quoi sert cet onglet ?',
        'my_tasks.help.stuck_items.description': "Ce sont des éléments bloqués dans le workflow qui nécessitent une intervention d'administrateur. Ils peuvent être bloqués parce que le validateur assigné est indisponible ou parce que le workflow a rencontré une erreur.",
        'my_tasks.help.stuck_items.action': "Ouvrez l'élément pour enquêter, puis débloquez-le ou réassignez-le si nécessaire.",
        'my_tasks.help.broken_governance.description': "Éléments à qui il manque des métadonnées de gouvernance critiques telles qu'un validateur ou un calendrier de revue. Ces éléments ne peuvent pas progresser tant que les informations manquantes ne sont pas ajoutées.",
        'my_tasks.help.broken_governance.action': "Ouvrez l'élément et renseignez les champs manquants.",
        'my_tasks.help.overdue_issues.description': "Éléments publiés dont l'échéance de revue périodique est passée sans avoir été revus.",
        'my_tasks.help.overdue_issues.action': "Ouvrez chaque élément et déclenchez une revue ou réassignez-le à un validateur actif.",
        'my_tasks.help.exception_queue.description': "Cas exceptionnels qui sortent des règles normales du workflow et nécessitent un jugement d'administrateur.",
        'my_tasks.help.exception_queue.action': "Étudiez l'exception, puis résolvez-la, écartez-la ou escaladez-la.",
        'my_tasks.help.global_snapshot.description': "Vue d'ensemble de la charge de gouvernance dans la base de connaissances.",
        'my_tasks.help.global_snapshot.action': "Utilisez cette vue pour repérer les goulots d'étranglement et redistribuer la charge.",
        'my_tasks.help.my_drafts.description': "Éléments sur lesquels vous travaillez actuellement mais que vous n'avez pas encore soumis pour revue. Vous pouvez les modifier, les enregistrer ou les soumettre à tout moment.",
        'my_tasks.help.my_drafts.action': "Cliquez sur un élément pour continuer à le modifier ou soumettez-le pour revue.",
        'my_tasks.help.returned_changes.description': "Éléments qu'un validateur vous a renvoyés avec des retours. Vous devez traiter les retours avant de soumettre à nouveau.",
        'my_tasks.help.returned_changes.action': "Ouvrez l'élément, lisez les retours, effectuez les modifications demandées, puis soumettez à nouveau.",
        'my_tasks.help.submission_fixes.description': "Brouillons qui ne respectent pas les exigences de soumission (champs obligatoires manquants, aucun validateur assigné, etc.). Le système a identifié ce qui empêche la soumission.",
        'my_tasks.help.submission_fixes.action': "Ouvrez l'élément pour voir ce qui doit être corrigé, complétez les exigences, puis soumettez pour revue.",
        'my_tasks.help.submitted_waiting.description': "Éléments que vous avez soumis et qui sont actuellement en cours de revue. Vous ne pouvez pas les modifier tant qu'ils sont en revue.",
        'my_tasks.help.submitted_waiting.action': "Attendez la décision du validateur. S'il l'approuve, l'élément devient Publié. S'il le renvoie, il apparaîtra dans « Retournés vers moi ».",
        'my_tasks.help.published_due_revision.description': "Éléments publiés dont vous êtes propriétaire et qui peuvent bénéficier d'une mise à jour de contenu en raison de leur ancienneté ou d'événements récents.",
        'my_tasks.help.published_due_revision.action': "Ouvrez l'élément pour mettre son contenu à jour, puis soumettez-le à nouveau via le flux normal.",
        'my_tasks.help.validation_assigned.description': "Éléments en attente de votre validation initiale avant publication. Vous devez revoir le contenu puis approuver, demander des modifications ou rejeter.",
        'my_tasks.help.validation_assigned.action': "Cliquez sur un élément, revoyez-le attentivement, puis choisissez : Approuver la publication, Demander des modifications ou Rejeter.",
        'my_tasks.help.periodic_assigned.description': "Éléments publiés que vous êtes chargé de revoir périodiquement pour vérifier qu'ils restent exacts et à jour. La fréquence est définie par élément.",
        'my_tasks.help.periodic_assigned.action': "Ouvrez chaque élément, vérifiez qu'il est toujours exact, puis cliquez sur « Marquer comme revu » pour confirmer ou « Demander des modifications » si une mise à jour est nécessaire.",
        'my_tasks.help.overdue_assigned.description': "Revues périodiques qui vous sont assignées et dont l'échéance est dépassée.",
        'my_tasks.help.overdue_assigned.action': 'Ouvrez chaque élément et terminez la revue dès que possible.',
        'my_tasks.help.recently_reviewed.description': "Votre activité récente de revue périodique. Cette vue est informative et permet de suivre votre travail.",
        'my_tasks.help.recently_reviewed.action': "Aucune action requise — ouvrez un élément pour voir son état actuel.",
        'my_tasks.help.returned_sent_back.description': "Éléments que vous avez renvoyés aux éditeurs avec demandes de modifications. Ils attendent que l'éditeur traite vos retours.",
        'my_tasks.help.returned_sent_back.action': "Aucune action requise — ces éléments sont chez les éditeurs.",
        'my_tasks.help.recent_items.description': 'Éléments que vous avez consultés récemment.',
        'my_tasks.help.recent_items.action': 'Cliquez sur un élément pour le rouvrir.',
        'my_tasks.help.saved_items.description': 'Éléments que vous avez enregistrés pour un accès rapide.',
        'my_tasks.help.saved_items.action': "Cliquez sur un élément pour l'ouvrir. Retirez le favori si vous n'en avez plus besoin ici.",
        'my_tasks.help.accessible_published.description': "Éléments publiés actuellement disponibles dans votre périmètre d'accès.",
        'my_tasks.help.accessible_published.action': "Cliquez sur un élément pour l'ouvrir et le lire.",
        'my_tasks.empty.message.all_clear': 'Rien ici. Tout est à jour !',
        'my_tasks.empty.message.my_drafts': "Aucun brouillon pour l'instant. Créez-en un pour commencer.",
        'my_tasks.empty.message.recent_items': "Aucune activité récente pour l'instant.",
        'my_tasks.empty.message.saved_items': "Aucun favori pour l'instant.",
        'my_tasks.empty.message.accessible_published': "Aucun élément publié n'est disponible dans votre périmètre d'accès.",
        'my_tasks.empty.action.new_asset': "Ouvrir l'assistant de capture",
        'my_tasks.empty.action.new_process': "Ouvrir l'assistant de processus",
        'my_tasks.tab_label_fmt': '{title} ({count})',
        'my_tasks.table.due_date': 'Échéance',
        'my_tasks.table.action': 'Action',
        'my_tasks.table.next_step': 'Prochaine étape',
        # Gouvernance – décisions / réunions / RACI
        'governance.dialog.access_denied': 'Accès refusé',
        'governance.dialog.error_title': 'Erreur',
        'governance.decisions.title': 'Décisions',
        'governance.decisions.action.new': 'Nouvelle décision',
        'governance.decisions.col.id': 'ID',
        'governance.decisions.col.date': 'Date',
        'governance.decisions.col.summary': 'Résumé',
        'governance.decisions.col.owner': 'Responsable',
        'governance.decisions.col.status': 'Statut',
        'governance.decisions.col.due_date': 'Échéance',
        'governance.decisions.dialog.new_title': 'Nouvelle décision',
        'governance.decisions.dialog.edit_title': 'Modifier la décision',
        'governance.decisions.dialog.view_title': 'Décision n°{id}',
        'governance.decisions.error.close_not_owner': 'Seul le propriétaire de la décision, les relecteurs ou les administrateurs peuvent clore cette décision.',
        'governance.decisions.status.selected': 'Décision sélectionnée n°{id}',
        'governance.decisions.field.date': 'Date',
        'governance.decisions.field.summary': 'Résumé',
        'governance.decisions.field.rationale': 'Justification',
        'governance.decisions.field.owner_actor_id': 'Responsable',
        'governance.decisions.field.status': 'Statut',
        'governance.decisions.field.due_date': 'Échéance',
        'governance.decisions.error.only_reviewer_admin': 'Seuls les Relecteurs et Administrateurs peuvent enregistrer les décisions.',
        'governance.decisions.validation.summary_required': 'Le résumé est obligatoire.',
        'governance.meetings.title': 'Réunions',
        'governance.meetings.action.record': 'Enregistrer une réunion',
        'governance.meetings.col.id': 'ID',
        'governance.meetings.col.type': 'Type',
        'governance.meetings.col.scheduled': 'Planifiée',
        'governance.meetings.col.actual': 'Tenue',
        'governance.meetings.col.summary': 'Résumé',
        'governance.meetings.dialog.record_title': 'Enregistrer la réunion',
        'governance.meetings.dialog.view_title': 'Réunion n°{id}',
        'governance.meetings.dialog.edit_title': 'Modifier la réunion n°{id}',
        'governance.meetings.status.selected': 'Réunion sélectionnée n°{id}',
        'governance.meetings.field.type': 'Type',
        'governance.meetings.field.scheduled': 'Date planifiée',
        'governance.meetings.field.actual': 'Date effective',
        'governance.meetings.field.attendees': 'Participants',
        'governance.meetings.field.summary': 'Résumé',
        'governance.meetings.field.decision_ids': 'IDs des décisions liées',
        'governance.meetings.error.only_reviewer_admin': 'Seuls les Relecteurs et Administrateurs peuvent enregistrer les réunions.',
        'governance.meetings.validation.type_required': 'Le type de réunion est obligatoire.',
        'governance.raci.title': 'Matrice de responsabilités RACI',
        'governance.raci.subtitle': 'Rôles et responsabilités pour les activités de gestion des connaissances.',
        'governance.raci.action.add_activity': 'Ajouter une activité',
        'governance.raci.col.activity': 'Activité',
        'governance.raci.dialog.add_activity_title': 'Ajouter une activité',
        'governance.raci.dialog.edit_activity_title': 'Modifier l’activité',
        'governance.raci.dialog.activity_name_prompt': 'Nom de l’activité',
        'governance.raci.dialog.remove_title': 'Supprimer l’activité',
        'governance.raci.dialog.remove_confirm': 'Supprimer l’activité « {name} » ? Cette opération est irréversible.',
        'governance.raci.error.only_admin': 'Seuls les Administrateurs peuvent modifier la matrice de responsabilités RACI.',
        'governance.raci.legend.responsible': 'R — Réalisateur',
        'governance.raci.legend.accountable': 'A — Approbateur',
        'governance.raci.legend.consulted': 'C — Consulté',
        'governance.raci.legend.informed': 'I — Informé',
        'governance.raci.validation.activity_required': 'Le nom de l’activité est obligatoire.',
        'governance.raci.role.sponsor': 'Sponsor',
        'governance.raci.role.gov_committee': 'Comité de gouvernance',
        'governance.raci.role.km_lead': 'Responsable KM',
        'governance.raci.role.process_owner': 'Propriétaire du processus',
        'governance.raci.role.knowledge_owner': 'Propriétaire de la connaissance',
        'governance.raci.role.validator': 'Validateur',
        'governance.raci.role.repo_admin': 'Administrateur du référentiel',
        'governance.raci.role.security': 'Sécurité',
        'governance.raci.role.quality': 'Qualité',
        'governance.tab.validation_queue': 'File de validation',
        'governance.tab.review_calendar': 'Calendrier de revue',
        'governance.tab.decisions': 'Décisions',
        'governance.tab.meetings': 'Réunions',
        'governance.tab.raci_matrix': 'Matrice de responsabilités RACI',
        'governance.status.select_row': 'Sélectionnez une ligne pour agir.',
        'governance.status.selected_row': '{type} #{id} sélectionné | Revue périodique : {reason}',
        'governance.status.items_count': '{count} éléments',
        'governance.badge.set_custom_dates': 'Définir les dates Du/Au personnalisées',
        'governance.badge.overdue_upcoming': 'En retard : {overdue} | À venir : {upcoming}',
        'governance.hint.no_assigned_reviews': 'Aucun élément publié ne vous est actuellement assigné pour la revue périodique.',
        'governance.hint.no_reviews_in_range': 'Aucun élément publié n’est à revoir dans la plage de dates sélectionnée.',
        'governance.asset.readonly_title': 'Actif en lecture seule #{id}',
        'governance.asset.meta.type': 'Type : {value}',
        'governance.asset.meta.title': 'Titre : {value}',
        'governance.asset.meta.status': 'Statut : {value}',
        'governance.asset.meta.classification': 'Classification : {value}',
        'governance.asset.meta.process_id': 'ID du processus : {value}',
        'governance.asset.meta.untitled': 'Sans titre',
        'governance.asset.no_details': 'Aucun détail supplémentaire disponible en lecture seule pour cet actif.',
        'governance.asset.field.asset_type': 'Type d’actif',
        'governance.asset.field.title': 'Titre',
        'governance.asset.field.status': 'Statut',
        'governance.asset.field.classification': 'Classification',
        'governance.asset.field.process_id': 'ID du processus',
        'governance.asset.field.owner_actor_id': 'Propriétaire',
        'governance.asset.field.validator_actor_id': 'Validateur',
        'governance.asset.field.effective_date': 'Date d’effet',
        'governance.asset.field.review_frequency_months': 'Fréquence de revue (mois)',
        'governance.asset.field.next_review_date': 'Date de prochaine revue',
        'governance.asset.field.tags': 'Étiquettes',
        'governance.asset.field.version': 'Version',
        'governance.dialog.request_changes_prompt': 'Rédigez les modifications demandées (visibles par le propriétaire/éditeur).',
        'governance.feedback.none': 'Aucun retour',
        'governance.feedback.open_requested': 'Ouvrir les modifications demandées',
        'governance.feedback.banner': 'Modifications demandées par {who} le {when}.',
        'governance.feedback.actor_placeholder': 'Acteur #{id}',
        'governance.feedback.reviewer_fallback': 'Relecteur',
        'governance.feedback.popup_title': 'Modifications demandées',
        'governance.timeline.panel_title': 'Historique de gouvernance',
        'governance.timeline.no_selection': 'Aucun élément sélectionné. Choisissez un processus, une fiche de décision ou un article de connaissance pour voir l’historique de gouvernance.',
        'governance.timeline.stats': 'Chronologie',
        'governance.timeline.empty_initial': 'Aucun événement de chronologie à afficher pour le moment.',
        'governance.timeline.empty_filtered': 'Aucun événement de chronologie ne correspond à ce filtre.',
        'governance.timeline.stats_count': 'Chronologie • {count} événements',
        'governance.timeline.system': 'Système',
        'governance.timeline.view_label': 'Vue',
        'governance.timeline.sort_label': 'Tri',
        'governance.timeline.snapshot': 'Statut : {status} | Version : {version} | Propriétaire : {owner} | Validateur : {validator} | Effet : {effective} | Prochaine revue : {next_review} | Dernière action : {latest} | Dernière mise à jour : {updated}',
        'governance.evidence.open_button': 'Fiche de preuve',
        'governance.evidence.export_button': 'Exporter la fiche de preuve',
        'governance.evidence.dialog_title': 'Fiche de preuve — {kind} #{id}',
        'governance.evidence.section.snapshot': 'Instantané de gouvernance actuel',
        'governance.evidence.section.identity': 'Identité',
        'governance.evidence.section.ownership': 'Responsabilités de gouvernance',
        'governance.evidence.section.dates': 'Dates de gouvernance',
        'governance.evidence.section.timeline': 'Chronologie / Historique',
        'governance.evidence.section.feedback': 'Preuves de revue / retour',
        'governance.evidence.section.version_lineage': 'Lignée de versions',
        'governance.evidence.helpful': 'Utile',
        'governance.evidence.not_helpful': 'Peu utile',
        'governance.evidence.unknown_actor': 'Inconnu',
        'governance.evidence.notes_prefix': 'Notes : {value}',
        'governance.evidence.filetype.markdown': 'Markdown',
        'governance.evidence.filetype.html': 'HTML',
        'governance.evidence.field.status': 'Statut',
        'governance.evidence.field.version': 'Version',
        'governance.evidence.field.owner': 'Propriétaire',
        'governance.evidence.field.validator': 'Validateur',
        'governance.evidence.field.effective_date': 'Date d’effet',
        'governance.evidence.field.next_review_date': 'Date de prochaine revue',
        'governance.evidence.field.review_frequency_months': 'Fréquence de revue (mois)',
        'governance.evidence.field.last_reviewed_at': 'Dernière revue le',
        'governance.evidence.field.approved_at': 'Approuvé le',
        'governance.evidence.field.created_at': 'Créé le',
        'governance.evidence.field.updated_at': 'Mis à jour le',
        'governance.evidence.field.supersedes_process_id': 'Remplace le processus (ID)',
        'governance.evidence.field.latest_action': 'Dernière action',
        'governance.evidence.field.latest_actor': 'Dernier acteur',
        'governance.evidence.field.latest_ts': 'Dernier horodatage',
        'governance.evidence.field.id': 'ID',
        'governance.evidence.field.asset_type': 'Type d’actif',
        'governance.evidence.field.title': 'Titre',
        'governance.evidence.field.classification': 'Classification',
        'governance.evidence.field.access_group_id': 'ID du groupe d’accès',
        'governance.evidence.field.institution': 'Institution',
        'governance.evidence.field.department': 'Département',
        'governance.decisions.status.all': 'Toutes',
        'governance.decisions.status.open': 'Ouverte',
        'governance.decisions.status.in_progress': 'En cours',
        'governance.decisions.status.closed': 'Fermée',
        'governance.meetings.type.all': 'Tous',
        'governance.meetings.type.weekly': 'Hebdomadaire',
        'governance.meetings.type.monthly': 'Mensuelle',
        'governance.meetings.type.quarterly': 'Trimestrielle',
        # Audit des connaissances – Cartographie, Risques, Questionnaire
        'knowledge_audit.dialog.access_denied': 'Accès refusé',
        'knowledge_audit.km_map.action.new_entry': 'Nouvelle entrée',
        'knowledge_audit.km_map.col.id': 'ID',
        'knowledge_audit.km_map.col.domain': 'Domaine',
        'knowledge_audit.km_map.col.process': 'Processus',
        'knowledge_audit.km_map.col.holder': 'Détenteur',
        'knowledge_audit.km_map.col.criticality': 'Criticité',
        'knowledge_audit.km_map.col.state': 'État actuel',
        'knowledge_audit.km_map.col.priority': 'Priorité de capture',
        'knowledge_audit.km_map.dialog.new_title': 'Nouvelle entrée de cartographie',
        'knowledge_audit.km_map.error.no_permission': 'Vous n’avez pas l’autorisation d’ajouter des entrées à la cartographie.',
        'knowledge_audit.km_map.field.capture_priority': 'Priorité de capture',
        'knowledge_audit.km_map.field.criticality': 'Criticité',
        'knowledge_audit.km_map.field.current_state': 'État actuel',
        'knowledge_audit.km_map.field.domain_required': 'Domaine',
        'knowledge_audit.km_map.field.gap_description': 'Description de l’écart',
        'knowledge_audit.km_map.field.holder': 'Détenteur',
        'knowledge_audit.km_map.field.notes': 'Notes',
        'knowledge_audit.km_map.field.process': 'Processus',
        'knowledge_audit.km_map.filter.criticality': 'Criticité :',
        'knowledge_audit.km_map.validation.domain_required': 'Le domaine est obligatoire.',
        'knowledge_audit.questionnaire.title': 'Questionnaire d’audit',
        'knowledge_audit.questionnaire.subtitle': 'Notez chaque énoncé de 0 (sans objet) à 5 (totalement en place).',
        'knowledge_audit.questionnaire.action.submit': 'Envoyer les réponses',
        'knowledge_audit.questionnaire.col.audit_date': 'Date d’audit',
        'knowledge_audit.questionnaire.col.avg_score': 'Moyenne',
        'knowledge_audit.questionnaire.col.respondent': 'Répondant',
        'knowledge_audit.questionnaire.col.responses': 'Réponses',
        'knowledge_audit.questionnaire.col.total_score': 'Score total',
        'knowledge_audit.questionnaire.error.no_permission': 'Vous n’avez pas l’autorisation d’envoyer des réponses.',
        'knowledge_audit.questionnaire.notes_label': 'Notes',
        'knowledge_audit.questionnaire.past_submissions': 'Soumissions passées',
        'knowledge_audit.questionnaire.score_label': 'Note',
        'knowledge_audit.questionnaire.submitted_title': 'Réponses enregistrées',
        'knowledge_audit.questionnaire.submitted_message': 'Les {count} réponses ont été enregistrées pour le {date}.',
        'knowledge_audit.questionnaire.km_q01': 'Votre organisation dispose-t-elle de processus documentés pour la capture des connaissances ?',
        'knowledge_audit.questionnaire.km_q02': 'Les leçons apprises sont-elles systématiquement consignées après les projets ou activités ?',
        'knowledge_audit.questionnaire.km_q03': 'Les connaissances critiques sont-elles cartographiées par personne clé et par rôle ?',
        'knowledge_audit.questionnaire.km_q04': 'Les détenteurs de connaissances sont-ils formés de manière croisée afin de réduire les risques de point de défaillance unique ?',
        'knowledge_audit.questionnaire.km_q05': 'Votre organisation dispose-t-elle d’une politique formelle de conservation des connaissances ?',
        'knowledge_audit.questionnaire.km_q06': 'Les actifs de connaissance sont-ils revus régulièrement et tenus à jour ?',
        'knowledge_audit.questionnaire.km_q07': 'Existe-t-il un référentiel des connaissances organisationnelles, accessible et interrogeable ?',
        'knowledge_audit.questionnaire.km_q08': 'Les nouveaux collaborateurs bénéficient-ils d’un accès structuré aux connaissances de l’organisation ?',
        'knowledge_audit.questionnaire.km_q09': 'La direction promeut-elle activement et encourage-t-elle le partage des connaissances ?',
        'knowledge_audit.questionnaire.km_q10': 'Existe-t-il un processus systématique pour identifier et traiter les écarts de connaissances ?',
        'knowledge_audit.risk.action.new': 'Nouveau risque',
        'knowledge_audit.risk.col.id': 'ID',
        'knowledge_audit.risk.col.domain': 'Domaine',
        'knowledge_audit.risk.col.description': 'Description',
        'knowledge_audit.risk.col.type': 'Type',
        'knowledge_audit.risk.col.likelihood': 'Probabilité',
        'knowledge_audit.risk.col.impact': 'Impact',
        'knowledge_audit.risk.col.status': 'Statut',
        'knowledge_audit.risk.dialog.new_title': 'Nouveau risque',
        'knowledge_audit.risk.error.no_permission': 'Vous n’avez pas l’autorisation d’ajouter des risques.',
        'knowledge_audit.risk.field.description_required': 'Description',
        'knowledge_audit.risk.field.domain_required': 'Domaine',
        'knowledge_audit.risk.field.impact': 'Impact',
        'knowledge_audit.risk.field.likelihood': 'Probabilité',
        'knowledge_audit.risk.field.linked_process': 'Processus lié',
        'knowledge_audit.risk.field.mitigation': 'Mesures d’atténuation',
        'knowledge_audit.risk.field.owner': 'Responsable',
        'knowledge_audit.risk.field.status': 'Statut',
        'knowledge_audit.risk.field.type': 'Type',
        'knowledge_audit.risk.filter.status': 'Statut :',
        'knowledge_audit.risk.validation.domain_and_description_required': 'Le domaine et la description sont obligatoires.',
        # Indicateurs – KPI, Revues, Dossier de preuves
        'insights.dialog.not_allowed_title': 'Action non autorisée',
        'insights.kpi.title': 'Tableau de bord des indicateurs de performance (KPI)',
        'insights.kpi.subtitle': 'Suivi des indicateurs de performance (KPI) de gouvernance et d’exploitation par période de revue.',
        'insights.kpi.action.record': 'Enregistrer un indicateur de performance',
        'insights.kpi.action.reset_filters': 'Réinitialiser les filtres',
        'insights.kpi.col.metric': 'Indicateur',
        'insights.kpi.col.period': 'Période',
        'insights.kpi.col.target': 'Cible',
        'insights.kpi.col.actual': 'Réalisé',
        'insights.kpi.col.unit': 'Unité',
        'insights.kpi.col.gap': 'Écart',
        'insights.kpi.col.notes': 'Notes',
        'insights.kpi.col.recorded_by': 'Enregistré par',
        'insights.kpi.filter.metric': 'Indicateur :',
        'insights.kpi.filter.period': 'Période :',
        'insights.kpi.dialog.record_title': 'Enregistrer un indicateur de performance',
        'insights.kpi.field.metric_name': 'Nom de l’indicateur',
        'insights.kpi.field.period': 'Période',
        'insights.kpi.field.target_value': 'Valeur cible',
        'insights.kpi.field.actual_value': 'Valeur réalisée',
        'insights.kpi.field.unit': 'Unité',
        'insights.kpi.field.notes': 'Notes',
        'insights.kpi.error.only_reviewer_admin': 'Seuls les Relecteurs et Administrateurs peuvent enregistrer des valeurs d\'indicateur de performance.',
        'insights.kpi.validation.period_metric_required': 'La période et le nom de l’indicateur sont obligatoires.',
        'insights.kpi.validation.numeric_values': 'Les valeurs cible et réalisée doivent être numériques.',
        'insights.review.title': 'Journal des revues',
        'insights.review.subtitle': 'Synthèses des revues périodiques de gouvernance.',
        'insights.review.action.new': 'Nouvelle revue',
        'insights.review.action.close': 'Fermer',
        'insights.review.col.period': 'Période',
        'insights.review.col.scope': 'Périmètre',
        'insights.review.col.reviewer': 'Relecteur',
        'insights.review.col.created_at': 'Création',
        'insights.review.dialog.new_title': 'Nouvelle revue',
        'insights.review.dialog.detail_title': 'Revue — {period}',
        'insights.review.detail.period': 'Période',
        'insights.review.detail.created_at': 'Création',
        'insights.review.detail.reviewed_by': 'Relecteur',
        'insights.review.error.only_reviewer_admin': 'Seuls les Relecteurs et Administrateurs peuvent enregistrer des revues.',
        'insights.review.field.period': 'Période',
        'insights.review.field.scope_covered': 'Périmètre couvert',
        'insights.review.field.top_kpi_results': 'Principaux résultats d\'indicateurs de performance',
        'insights.review.field.issues_observed': 'Problèmes constatés',
        'insights.review.field.decisions_taken': 'Décisions prises',
        'insights.review.field.risks_escalations': 'Risques / Escalades',
        'insights.review.field.assets_changes': 'Évolutions des actifs',
        'insights.review.field.improvement_actions': 'Actions d’amélioration',
        'insights.review.validation.period_required': 'La période est obligatoire.',
        'insights.evp.title': 'Dossier de preuves',
        'insights.evp.subtitle': 'Suivi des éléments de preuve des engagements de gouvernance.',
        'insights.evp.action.save': 'Enregistrer le dossier',
        'insights.evp.col.check_item': 'Exigence',
        'insights.evp.col.evidence_reference': 'Référence de preuve',
        'insights.evp.col.notes': 'Notes',
        'insights.evp.dialog.title': 'Dossier de preuves',
        'insights.evp.fraction': '{satisfied} / {total} satisfaites',
        'insights.evp.message.saved': 'Dossier de preuves enregistré avec succès.',
        # Insights — Onglet Rapports
        'insights.reports.bottlenecks.title': 'Goulots d’étranglement',
        'insights.reports.bottlenecks.tooltip': 'Signification des entrées/sorties et méthode de calcul des goulots.',
        'insights.reports.help_button': 'Signification',
        'insights.reports.help_panel.title': 'Signification',
        'insights.reports.help_panel.body': (
            '• Entrées = nombre de fois où d’autres acteurs transmettent du travail à cet acteur (transferts entrants).\n'
            '• Sorties = nombre de fois où cet acteur transmet du travail à d’autres (transferts sortants).\n'
            '• Un nombre élevé d’entrées suggère un goulot potentiel : de nombreuses étapes dépendent de cet acteur.\n'
            '• Un nombre élevé de sorties suggère un rôle de coordinateur/répartiteur.\n'
            '• L’équilibre compte : Entrées >> Sorties = file d’attente probable ; Sorties >> Entrées = routage probable.\n'
            '• Score = Entrées - Sorties. Les valeurs positives indiquent davantage de charge entrante que de sorties.\n'
            '• Calculé à partir des transferts de tâches (tâches adjacentes dans chaque processus).'
        ),
        'insights.reports.card.top_in': 'Principal goulot (Entrées)',
        'insights.reports.card.top_out': 'Principal coordinateur (Sorties)',
        'insights.reports.card.top_central': 'Plus central (Entrées+Sorties)',
        'insights.reports.recommendations.title': 'Recommandations',
        'insights.reports.recommendations.default': 'Les recommandations apparaîtront selon les schémas de goulots actuels.',
        'insights.reports.strategy.default': 'Stratégie : aucune stratégie KM active.',
        'insights.reports.strategy.link_fmt': 'Lien stratégie : {title} | Objectifs {done}/{total} complétés | En retard {overdue} | Prochaine revue {next_review}',
        'insights.reports.strategy.no_active': 'Lien stratégie : aucune stratégie KM active définie.',
        'insights.reports.filters.title': 'Filtres',
        'insights.reports.filter.institution': 'Institution',
        'insights.reports.filter.department': 'Département',
        'insights.reports.filter.employee': 'Employé',
        'insights.reports.filter.apply': 'Appliquer',
        'insights.reports.filter.reset': 'Réinitialiser',
        'insights.reports.all_institutions': 'Toutes les institutions',
        'insights.reports.all_departments': 'Tous les départements',
        'insights.reports.all_employees': 'Tous les employés',
        'insights.reports.col.actor': 'Acteur',
        'insights.reports.col.in': 'Entrées',
        'insights.reports.col.out': 'Sorties',
        'insights.reports.col.score': 'Score',
        'insights.reports.task_listing': 'Liste des tâches',
        'insights.reports.col.pid': 'PID',
        'insights.reports.col.process': 'Processus',
        'insights.reports.col.employee': 'Employé',
        'insights.reports.col.category': 'Catégorie',
        'insights.reports.col.subtype': 'Sous-type',
        'insights.reports.col.label': 'Libellé',
        'insights.reports.why_bottleneck': 'Pourquoi cet acteur est un goulot',
        'insights.reports.select_actor': 'Sélectionnez un acteur dans le tableau des goulots.',
        'insights.reports.col.handoff': 'Transfert',
        'insights.reports.col.count': 'Nombre',
        'insights.reports.btn.open_incoming': 'Ouvrir le processus entrant sélectionné',
        'insights.reports.btn.open_outgoing': 'Ouvrir le processus sortant sélectionné',
        'insights.reports.summary.no_interactions_value': 'Aucune interaction',
        'insights.reports.summary.no_interactions_hint': 'Ajoutez des processus comportant des tâches multi-acteurs.',
        'insights.reports.summary.no_interactions': 'Aucune interaction pour le moment. Ajoutez des processus comportant des tâches multi-acteurs.',
        'insights.reports.summary.top_in_fmt': '{actor} · Entrées {count}',
        'insights.reports.summary.many_depend': 'De nombreuses étapes dépendent de cet acteur.',
        'insights.reports.summary.top_out_fmt': '{actor} · Sorties {count}',
        'insights.reports.summary.hands_off': 'Transmet fréquemment du travail à d’autres.',
        'insights.reports.summary.top_central_fmt': '{actor} · Total {count}',
        'insights.reports.summary.highly_connected': 'Très connecté dans les flux de travail.',
        'insights.reports.reco.delegate': '• Envisagez de déléguer des tâches ou d’ajouter un renfort pour {actor}.',
        'insights.reports.reco.standardize': '• {actor} apparaît dans de nombreux processus. Standardisez les modèles / articles de connaissance pour les travaux répétitifs.',
        'insights.reports.reco.routing_load': '• {actor} a une forte charge de routage. Vérifiez si les décisions de routage peuvent être automatisées ou clarifiées.',
        'insights.reports.reco.balanced': '• La charge de transfert actuelle semble équilibrée. Continuez à surveiller les tendances Entrées et Score.',
        'insights.reports.why_actor_fmt': 'Pourquoi {actor} : principaux contributeurs de transferts entrants et sortants (Top 5).',
        'insights.reports.top_actors_title': 'Acteurs principaux par tâches',
        'insights.reports.col.actor': 'Acteur',
        'insights.reports.col.task_count': 'Tâches',
        # Insights — Onglet Revue mensuelle
        'insights.monthly.title': 'Tableau de bord de revue mensuelle',
        'insights.monthly.subtitle': 'Aperçu de la qualité, de la fraîcheur et de la santé du flux pour les 30/90 derniers jours.',
        'insights.monthly.generated.default': 'Généré : —',
        'insights.monthly.generated.fmt': 'Généré : {timestamp}',
        'insights.monthly.success.default': 'Succès de recherche (30 j) : N/D',
        'insights.monthly.success.fmt': 'Succès de recherche (30 j) : {pct} [{count} réponses]',
        'insights.monthly.section.kpi_cards': 'Cartes synthèse des indicateurs de performance',
        'insights.monthly.kpi.success.title': 'Succès de recherche (30 j)',
        'insights.monthly.kpi.retrieval.title': 'Récupération médiane (30 j)',
        'insights.monthly.kpi.freshness.title': 'Taux de fraîcheur (30 j)',
        'insights.monthly.kpi.throughput.title': 'Débit de validation (90 j)',
        'insights.monthly.kpi.retrieval_type.title': 'Récupération médiane par type (P / A / K)',
        'insights.monthly.kpi.ka_helpful.title': 'Taux d’utilité des articles de connaissance (30 j)',
        'insights.monthly.kpi.default_value': 'N/D',
        'insights.monthly.kpi.default_sub': 'Aucune donnée pour le moment',
        'insights.monthly.kpi.throughput_sub': 'Moyenne brouillon→publication sur les 90 derniers jours',
        'insights.monthly.kpi.retrieval_type_sub': 'Processus / Fiche de décision / Article de connaissance',
        'insights.monthly.kpi.responses_fmt': '{count} réponses',
        'insights.monthly.kpi.retrieval_samples_fmt': '{count} échantillons de récupération',
        'insights.monthly.kpi.fresh_fmt': '{fresh}/{total} à jour',
        'insights.monthly.badge.info': 'Info',
        'insights.monthly.badge.good': 'Bon',
        'insights.monthly.badge.warning': 'Avertissement',
        'insights.monthly.badge.bad': 'Mauvais',
        'insights.monthly.section.performance': 'Signaux de performance',
        'insights.monthly.progress.success.title': 'Succès de recherche',
        'insights.monthly.progress.freshness.title': 'Taux de fraîcheur',
        'insights.monthly.progress.ka_helpful.title': 'Taux d’utilité des articles de connaissance',
        'insights.monthly.progress.success.default': 'Aucune donnée – lancez des recherches et collectez des retours.',
        'insights.monthly.progress.freshness.default': 'Aucune donnée de processus publié.',
        'insights.monthly.progress.ka_helpful.default': 'Aucune donnée – lancez des recherches et donnez des retours.',
        'insights.monthly.progress.success.no_data': 'Pas assez de retours de recherche. Lancez des recherches et collectez des retours.',
        'insights.monthly.progress.freshness.no_data': 'Aucune donnée de processus publié n’est disponible pour le moment.',
        'insights.monthly.progress.ka_helpful.no_data': 'Pas assez de retours sur les articles de connaissance. Ouvrez des résultats d\'articles de connaissance et donnez des retours.',
        'insights.monthly.section.status': 'Répartition des statuts ce mois-ci',
        'insights.monthly.col.status': 'Statut',
        'insights.monthly.col.current': 'Actuel',
        'insights.monthly.col.delta': 'Écart',
        'insights.monthly.counts.default': 'Décomptes — Publiés : 0 | Brouillons : 0 | En revue : 0 | Retirés : 0',
        'insights.monthly.counts.fmt': 'Décomptes — Publiés : {published} | Brouillons : {draft} | En revue : {under_review} | Retirés : {retired}',
        'insights.monthly.section.recommendations': 'Recommandations d’action',
        'insights.monthly.section.evidence': 'Preuves et export',
        'insights.monthly.btn.refresh': 'Actualiser les indicateurs de performance',
        'insights.monthly.btn.export_csv': 'Exporter la revue mensuelle (CSV)',
        'insights.monthly.btn.export_gov': 'Exporter l’instantané de conformité de gouvernance',
        'insights.monthly.btn.export_unified': 'Exporter l’instantané unifié de gouvernance (JSON)',
        'insights.monthly.btn.export_framework': 'Exporter la synthèse de mise en œuvre du cadre (JSON)',
        'insights.monthly.data_coverage': 'Couverture des données',
        'insights.monthly.tooltip.freshness': 'Règle de fraîcheur : un élément est à jour lorsque la prochaine date de revue est vide ou que la date du jour est antérieure/égale à cette date.',
        'insights.monthly.coverage.default': 'Couverture : Réponses de recherche (30 j) : 0 | Échantillons de récupération (30 j) : 0 | Retours sur articles de connaissance (30 j) : 0',
        'insights.monthly.coverage.fmt': 'Couverture : Réponses de recherche (30 j) : {responses} | Échantillons de récupération (30 j) : {retrieval} | Retours sur articles de connaissance (30 j) : {ka}',
        'insights.monthly.info.not_enough': 'Pas assez de données d’activité pour le moment. Lancez des recherches et capturez des retours pour alimenter cette vue.',
        'insights.monthly.reco.healthy': '✅ Les indicateurs sont au vert. Maintenez la cadence et la surveillance.',
        'insights.monthly.reco.findability.text': 'Améliorer la trouvabilité : ajoutez des étiquettes/synonymes aux 5 actifs à faible succès de recherche.',
        'insights.monthly.reco.findability.btn': 'Ouvrir Recherche',
        'insights.monthly.reco.overdue.text': 'Revoir les actifs en retard : {count} éléments ont dépassé leur prochaine date de revue.',
        'insights.monthly.reco.overdue.btn': 'Ouvrir Actifs de connaissance',
        'insights.monthly.reco.retrieval.text': 'Optimisez le classement de recherche ou ajoutez des articles de connaissance pour les requêtes lentes répétées.',
        'insights.monthly.reco.retrieval.btn': 'Ouvrir Modèle → Formulaire processus',
        'insights.monthly.reco.throughput.text': 'Réduisez le goulot de revue : ajoutez des relecteurs et surveillez les approbations.',
        'insights.monthly.reco.throughput.btn': 'Ouvrir Administration → Journal d’audit',
        'insights.monthly.export.title': 'Exporter la revue mensuelle',
        # Insights — titres et types de fichier des dialogues
        'insights.export.queue.title': 'Exporter le rapport de file',
        'insights.export.gov_snapshot.title': 'Exporter l’instantané de conformité de gouvernance',
        'insights.export.unified.title': 'Exporter l’instantané unifié de gouvernance',
        'insights.export.framework.title': 'Exporter la synthèse de mise en œuvre du cadre',
        'insights.filetype.csv': 'Fichiers CSV',
        'insights.filetype.all': 'Tous les fichiers',
        'insights.filetype.markdown': 'Markdown',
        'insights.filetype.json': 'JSON',
        # Insights — Onglet Analyse
        'insights.analysis.legend.default': 'La carte thermique montre les transferts de l’acteur (ligne) vers l’acteur (colonne).',
        'insights.analysis.filter.scope': 'Périmètre :',
        'insights.analysis.filter.institution': 'Institution :',
        'insights.analysis.filter.department': 'Département :',
        'insights.analysis.filter.process': 'Processus :',
        'insights.analysis.filter.min_count': 'Nombre min :',
        'insights.analysis.btn.refresh': 'Actualiser',
        'insights.analysis.scope.global': 'Global',
        'insights.analysis.scope.by_institution': 'Par institution',
        'insights.analysis.scope.by_department': 'Par département',
        'insights.analysis.scope.by_process': 'Par processus',
        'insights.analysis.heatmap.title': 'Carte thermique d’analyse',
        'insights.analysis.legend.notes': 'Légende et notes',
        'insights.analysis.top_pairs': 'Principales paires d’interaction',
        'insights.analysis.col.rank': 'Rang',
        'insights.analysis.col.from': 'De',
        'insights.analysis.col.to': 'Vers',
        'insights.analysis.col.count': 'Nombre',
        'insights.analysis.col.examples': 'Exemples',
        'insights.analysis.complexity': 'Complexité du processus',
        'insights.analysis.col.pid': 'PID',
        'insights.analysis.col.process_name': 'Nom du processus',
        'insights.analysis.col.status': 'Statut',
        'insights.analysis.col.length': 'Longueur',
        'insights.analysis.col.distinct_actors': 'Acteurs distincts',
        'insights.analysis.col.handoffs': 'Transferts',
        'insights.analysis.col.classification': 'Classification',
        'insights.analysis.btn.open_selected': 'Ouvrir le processus sélectionné',
        'insights.analysis.btn.fit': 'Ajuster',
        'insights.analysis.btn.reset': 'Réinitialiser',
        'insights.analysis.legend.darker': 'Plus foncé = plus fréquent.',
        'insights.analysis.legend.diagonal': 'Diagonale = soi-même (même acteur sur des étapes consécutives).',
        'insights.analysis.legend.total_fmt': 'Total d’interactions comptées dans ce périmètre : {total}',
        'insights.analysis.no_interactions': 'Aucune interaction pour ce périmètre/seuil.',
        'insights.analysis.loading': 'Calcul de la carte thermique…',
        'insights.analysis.heatmap_error': 'Erreur de carte thermique',
        # Insights — Éléments du dossier de preuves (Annexe F)
        'insights.evp.item.scope_objectives': 'Périmètre et objectifs KM approuvés',
        'insights.evp.item.governance_raci': 'Rôles de gouvernance/Matrice de responsabilités RACI + comptes rendus de réunions',
        'insights.evp.item.strategy': 'Stratégie KM avec objectifs mesurables et indicateurs de performance (KPI)',
        'insights.evp.item.inventory': 'Inventaire de connaissances / registre des actifs (cartographie)',
        'insights.evp.item.bpmn_sop': 'Au moins un processus documenté (Flux de processus / Procédure standard)',
        'insights.evp.item.capture': 'Capture de connaissances en cours (modèles, assistants utilisés)',
        'insights.evp.item.published': 'Au moins un actif de connaissance publié (Article de connaissance / Fiche de décision / Procédure standard / FAQ / Retour d\'expérience / Liste de contrôle)',
        'insights.evp.item.validation': 'Preuves du flux de revue et de validation',
        'insights.evp.item.search': 'Preuves de recherche et de récupération (journaux de requêtes, retours)',
        'insights.evp.item.kpi_actuals': 'Indicateurs de performance réalisés enregistrés par rapport aux cibles',
        'insights.evp.item.monthly_review': 'Revue mensuelle effectuée et enregistrée',
        # Administration – Registre de disposition, Sécurité
        'admin.disposal.title': 'Registre de disposition',
        'admin.disposal.btn.refresh': 'Actualiser',
        'admin.disposal.col.id': 'ID',
        'admin.disposal.col.asset_title': 'Titre de l’actif',
        'admin.disposal.col.version': 'Version',
        'admin.disposal.col.reason': 'Motif',
        'admin.disposal.col.date': 'Date',
        'admin.disposal.col.approver': 'Approbateur',
        'admin.disposal.col.notes': 'Notes',
        'admin.security.access_log.title': 'Journal des accès',
        'admin.security.access_log.col.timestamp': 'Horodatage',
        'admin.security.access_log.col.actor': 'Acteur',
        'admin.security.access_log.col.asset_type': 'Type d’actif',
        'admin.security.access_log.col.asset_id': 'ID actif',
        'admin.security.access_log.col.classification': 'Classification',
        'admin.security.access_log.col.action': 'Action',
        'admin.security.btn.refresh': 'Actualiser',
        'admin.security.filter.actor': 'Acteur :',
        'admin.security.filter.classification': 'Classification :',
        'admin.security.filter.apply': 'Appliquer',
        'admin.security.legal.title': 'Journal des décisions juridiques',
        'admin.security.legal.col.id': 'ID',
        'admin.security.legal.col.asset': 'Actif',
        'admin.security.legal.col.version': 'Version',
        'admin.security.legal.col.decision': 'Décision',
        'admin.security.legal.col.legal_basis': 'Base juridique',
        'admin.security.legal.col.redacted': 'Caviardé',
        'admin.security.legal.col.decided_by': 'Décidé par',
        'admin.security.legal.col.date': 'Date',
        'admin.security.legal.redacted.yes': 'Oui',
        'admin.security.legal.redacted.no': 'Non',
        'admin.security.legal.btn.new': 'Nouvelle entrée',
        'admin.security.legal.btn.refresh': 'Actualiser',
        'admin.security.legal.btn.save': 'Enregistrer',
        'admin.security.legal.btn.cancel': 'Annuler',
        'admin.security.legal.dialog.title': 'Nouvelle entrée de traitement juridique',
        'admin.security.legal.dialog.access_denied_title': 'Accès refusé',
        'admin.security.legal.dialog.access_denied_msg': 'Seuls les Administrateurs peuvent ajouter des entrées de traitement juridique.',
        'admin.security.legal.field.asset_id': 'ID de l’actif',
        'admin.security.legal.field.asset_title': 'Titre de l’actif',
        'admin.security.legal.field.version': 'Version',
        'admin.security.legal.field.legal_basis': 'Base juridique',
        'admin.security.legal.field.notes': 'Notes',
        'admin.security.legal.field.decision': 'Décision',
        'admin.security.legal.field.redaction_applied': 'Caviardage appliqué',
        'admin.security.filter.all': 'Tous',
        'admin.security.classification.confidential': 'Confidentiel',
        'admin.security.classification.restricted': 'Restreint',
        'admin.security.legal.decision.full': 'Divulgation complète',
        'admin.security.legal.decision.partial': 'Divulgation partielle',
        'admin.security.legal.decision.refusal': 'Refus',
        'admin.audit.filter.entity': 'Entité :',
        'admin.audit.filter.actor': 'Acteur :',
        'admin.audit.filter.range': 'Période :',
        'admin.audit.filter.search': 'Recherche :',
        'admin.audit.filter.all': 'Tous',
        'admin.audit.btn.apply': 'Appliquer',
        'admin.audit.btn.view_details': 'Voir les détails',
        'admin.audit.col.ts': 'Horodatage',
        'admin.audit.col.actor': 'Acteur',
        'admin.audit.col.action': 'Action',
        'admin.audit.col.entity_type': "Type d'entité",
        'admin.audit.col.entity_id': "ID d'entité",
        'admin.audit.col.notes': 'Notes',
        'admin.audit.entity.task': 'Tâche',
        'admin.audit.entity.actor': 'Acteur',
        'admin.audit.entity.access_group': "Groupe d'accès",
        'admin.audit.entity.actor_access': 'Accès acteur',
        'admin.audit.range.7': '7 derniers jours',
        'admin.audit.range.30': '30 derniers jours',
        'admin.audit.range.all': 'Tout',
        'admin.audit.details.title': "Détails d'audit n°{id}",
        'admin.audit.details.before': 'Avant',
        'admin.audit.details.after': 'Après',
        'admin.audit.details.null': 'aucun',
        'admin.settings.field.font_family': 'Police de caractères',
        'admin.settings.field.base_font_size': 'Taille de police de base',
        'admin.settings.field.heading_scale': 'Échelle des en-têtes',
        'admin.settings.field.monospace_font': 'Police à chasse fixe',
        'admin.settings.field.table_font_size': 'Taille de police du tableau',
        'admin.settings.field.header_font_size': "Taille de police d'en-tête",
        'admin.settings.field.row_height': 'Hauteur de ligne',
        'admin.settings.field.alternate_rows': 'Ombrage de lignes alternées',
        'admin.settings.field.gridlines': 'Quadrillage',
        'admin.settings.field.sidebar_width': 'Largeur de la barre latérale',
        'admin.settings.field.compact_sidebar': 'Barre latérale compacte',
        'admin.settings.field.restore_last_page': 'Restaurer la dernière page au démarrage',
        'admin.settings.field.restore_window': 'Restaurer la taille/position de la dernière fenêtre',
        'admin.settings.field.density': 'Densité',
        'admin.settings.field.icon_scale': 'Échelle des icônes',
        # Déploiement – Liste de contrôle, Évaluation de maturité
        'deployment.tab.checklist': 'Liste de contrôle de déploiement',
        'deployment.tab.maturity': 'Évaluation de maturité',
        'deployment.checklist.filter.phase': 'Filtrer par phase :',
        'deployment.checklist.overall': 'Global :',
        'deployment.checklist.progress': 'Progression :',
        'deployment.checklist.btn.save': 'Enregistrer les modifications',
        'deployment.checklist.item.evidence': 'Preuve :',
        'deployment.checklist.item.notes': 'Notes :',
        'deployment.checklist.dialog.access_denied_title': 'Accès refusé',
        'deployment.checklist.dialog.access_denied_msg': 'Seuls les Relecteurs et Administrateurs peuvent enregistrer les modifications de la liste de contrôle.',
        'deployment.checklist.dialog.saved_title': 'Enregistré',
        'deployment.checklist.dialog.saved_msg': 'Liste de contrôle de déploiement enregistrée avec succès.',
        'deployment.maturity.current_level': 'Niveau de maturité actuel :',
        'deployment.maturity.current_fmt': 'Niveau {level} — {label}',
        'deployment.maturity.no_assessments': 'Aucune évaluation pour le moment',
        'deployment.maturity.btn.new': 'Nouvelle évaluation',
        'deployment.maturity.btn.save': 'Enregistrer',
        'deployment.maturity.btn.cancel': 'Annuler',
        'deployment.maturity.col.date': 'Date',
        'deployment.maturity.col.level': 'Niveau',
        'deployment.maturity.col.label': 'Libellé',
        'deployment.maturity.col.assessed_by': 'Évalué par',
        'deployment.maturity.dialog.title': 'Nouvelle évaluation de maturité',
        'deployment.maturity.dialog.access_denied_title': 'Accès refusé',
        'deployment.maturity.dialog.access_denied_msg': 'Seuls les Administrateurs peuvent enregistrer des évaluations de maturité.',
        'deployment.maturity.field.assessment_date': 'Date d’évaluation :',
        'deployment.maturity.field.level': 'Niveau de maturité :',
        'deployment.maturity.field.evidence_summary': 'Synthèse des preuves :',
        'deployment.maturity.field.risks_identified': 'Risques identifiés :',
        'deployment.maturity.field.next_focus': 'Prochaines priorités :',
        'deployment.checklist.filter.all_phases': 'Toutes les phases',
        'deployment.phase.0': 'Phase 0 - Préparation',
        'deployment.phase.1': 'Phase 1 - Pilote',
        'deployment.phase.2': 'Phase 2 - Expansion',
        'deployment.phase.3': 'Phase 3 - Institutionnalisation',
        'deployment.maturity.level.0': 'Niveau 0 - Ad hoc',
        'deployment.maturity.level.1': 'Niveau 1 - Bases maîtrisées',
        'deployment.maturity.level.2': 'Niveau 2 - Opérationnel',
        'deployment.maturity.level.3': 'Niveau 3 - Maîtrisé et en amélioration',
        'deployment.checklist.item.sponsor_km_lead_nominated': 'Sponsor et responsable KM formellement désignés',
        'deployment.checklist.item.governance_committee': 'Comité de gouvernance mis en place',
        'deployment.checklist.item.pilot_scope_defined': 'Périmètre du pilote défini',
        'deployment.checklist.item.templates_approved': 'Modèles approuvés',
        'deployment.checklist.item.metadata_dictionary': 'Dictionnaire de métadonnées et règles de nommage approuvés',
        'deployment.checklist.item.classification_access': 'Schéma de classification et modèle d’accès approuvés',
        'deployment.checklist.item.repository_configured': 'Référentiel configuré',
        'deployment.checklist.item.baseline_measurement': 'Méthode de mesure de référence convenue',
        'deployment.checklist.item.knowledge_audit_pilot': 'Audit des connaissances réalisé pour le périmètre pilote',
        'deployment.checklist.item.prioritized_backlog': 'Backlog priorisé créé et responsables désignés',
        'deployment.checklist.item.first_wave_assets': 'Première vague d’actifs capturés, validés et publiés',
        'deployment.checklist.item.training_pilot_users': 'Formation et intégration livrées aux utilisateurs pilotes',
        'deployment.checklist.item.feedback_loop_active': 'Boucle de rétroaction active',
        'deployment.checklist.item.monthly_kpi_dashboard': 'Tableau de bord mensuel des indicateurs de performance produit et examiné',
        'deployment.checklist.item.adjustments_applied': 'Ajustements appliqués aux modèles, à la taxonomie et au modèle d’accès',
        'deployment.checklist.item.scope_expanded': 'Périmètre étendu à de nouveaux domaines sur la base des indicateurs de performance',
        'deployment.checklist.item.communities_practice': 'Communautés de pratique lancées',
        'deployment.checklist.item.standard_review_cadence': 'Cadence de revue standard appliquée aux actifs critiques',
        'deployment.checklist.item.search_findability': 'Améliorations de recherche et de trouvabilité mises en œuvre',
        'deployment.checklist.item.quality_security_sampling': 'Revues d’échantillonnage qualité et sécurité réalisées trimestriellement',
        'deployment.checklist.item.institution_reporting': 'Reporting à l’échelle de l’institution initié',
        'deployment.checklist.item.km_integrated_reviews': 'KM intégré aux revues de gestion régulières',
        'deployment.checklist.item.ownership_succession': 'Plan de succession de propriété défini pour les domaines critiques',
        'deployment.checklist.item.continuous_improvement': 'Backlog d’amélioration continue géré systématiquement',
        'deployment.checklist.item.audit_evidence_pack': 'Dossier de preuves d’audit maintenu en continu',
        'deployment.checklist.item.maturity_assessments_done': 'Évaluations de maturité réalisées et feuille de route mise à jour',
        'deployment.checklist.item.scaling_tool_decisions': 'Décisions de mise à l’échelle et d’intégration d’outils validées par la gouvernance',
        # Déploiement v2 — fenêtres d'aide page/onglet, échelle de maturité 0-4 (CMM),
        # bandeau de contexte de phase, sections de phase pliables.
        'deployment.v2.help.close': 'Fermer',
        'deployment.v2.help.page.title': 'À propos du déploiement',
        'deployment.v2.help.page.body': (
            'La page Déploiement suit la manière dont le cadre de gestion des connaissances (KM) '
            'est déployé dans l’organisation, à travers deux vues complémentaires :\n\n'
            '- Liste de déploiement — Une liste de contrôle opérationnelle par phase '
            '(Phase 0 Préparation → Phase 1 Pilote → Phase 2 Expansion → Phase 3 Optimisation) '
            'avec des éléments précis à compléter à chaque phase. Chaque élément comporte une '
            'Preuve (ce qui atteste de sa réalisation) et des Notes (contexte). Suivez '
            'l’avancement par phase ou globalement.\n\n'
            '- Évaluation de maturité — Photographies périodiques indiquant où se situe '
            'l’organisation sur l’échelle de maturité KM. Chaque évaluation enregistre le Niveau '
            'de maturité atteint, les Preuves, les Risques identifiés et les Prochaines '
            'priorités. L’historique des évaluations montre l’évolution de la maturité dans le '
            'temps.\n\n'
            'Comment elles s’articulent :\n'
            '- La Liste de déploiement est opérationnelle — des tâches concrètes à réaliser\n'
            '- L’Évaluation de maturité est stratégique — le niveau de capacité atteint par '
            'l’organisation grâce à ces tâches\n\n'
            'Niveaux de maturité (alignés CMM, Annexe G) :\n'
            '- 0 - Initial / Ad hoc — pas d’approche cohérente\n'
            '- 1 - Reproductible — schémas de base dans certains domaines\n'
            '- 2 - Défini — documenté et appliqué dans la plupart des domaines\n'
            '- 3 - Maîtrisé — mesuré avec des KPI, amélioré systématiquement\n'
            '- 4 - Optimisé — ancré dans la culture, affiné en continu\n\n'
            'Alignement du cadre : ISO 30401 §10 (Amélioration) ; Annexe G (Déploiement et '
            'Évaluation de maturité). Les résultats de l’Évaluation de maturité alimentent le '
            'dossier Rapports & Preuves et nourrissent la prochaine révision de la Stratégie.'
        ),
        'deployment.v2.help.checklist.title': 'À propos de la liste de déploiement',
        'deployment.v2.help.checklist.body': (
            'La liste de déploiement décompose le déploiement du cadre KM en quatre phases, '
            'chacune avec des éléments concrets à réaliser :\n\n'
            '- Phase 0 - Préparation — Travail de fondation avant le pilote. Sponsor et '
            'responsable KM désignés, comité de gouvernance constitué, périmètre du pilote '
            'défini, modèles et standards de métadonnées approuvés, schéma de classification '
            'établi.\n\n'
            '- Phase 1 - Pilote — Déploiement sur un seul service ou domaine de processus. '
            'Capture des processus critiques, alimentation du référentiel avec les 20+ premiers '
            'actifs, premiers cycles de revue, recueil des retours initiaux.\n\n'
            '- Phase 2 - Expansion — Déploiement à tous les domaines prioritaires. Intégration '
            'large des collaborateurs, formalisation des routines (Q&R hebdo, capture mensuelle, '
            'revue trimestrielle), mise en place des tableaux de bord KPI.\n\n'
            '- Phase 3 - Optimisation — Fonctionnement mature. Boucles d’amélioration continue '
            'opérationnelles, KPI atteints, résultats d’audit sains, communautés de pratique '
            'autonomes.\n\n'
            'Pour chaque élément :\n'
            '- Cochez la case lorsqu’il est terminé. Le système enregistre automatiquement votre '
            'nom et la date.\n'
            '- Ajoutez une Preuve — référence à l’artefact ou au dossier qui prouve la '
            'réalisation (par ex. « Dossier de préparation 2026-01 »).\n'
            '- Ajoutez des Notes — contexte additionnel (par ex. « Réalisé lors du sprint de '
            'préparation Phase 0 »).\n\n'
            'Filtrage :\n'
            'Utilisez le menu « Filtrer par phase » pour vous concentrer sur une seule phase, ou '
            'sélectionnez « Toutes les phases » pour tout voir.\n\n'
            'Barres de progression :\n'
            'La barre « Global » en haut indique le total terminé sur l’ensemble des phases. '
            'Chaque phase dispose de sa propre barre indiquant les éléments terminés au sein de '
            'cette phase.\n\n'
            'Enregistrer les modifications :\n'
            'Cliquez sur « Enregistrer les modifications » pour persister les cases cochées, '
            'les Preuves et les Notes. Le bouton ne s’active que lorsqu’il y a des modifications '
            'non enregistrées.'
        ),
        'deployment.v2.help.maturity.title': 'À propos de l’évaluation de maturité',
        'deployment.v2.help.maturity.body': (
            'L’Évaluation de maturité est l’auto-évaluation périodique de l’organisation sur '
            'l’échelle des capacités KM. Réalisez une nouvelle évaluation chaque trimestre ou '
            'chaque année afin de suivre la maturité dans le temps.\n\n'
            'Niveaux de maturité (Annexe G, alignés CMM) :\n'
            '- 0 - Initial / Ad hoc — Le KM est réalisé de façon occasionnelle, sans approche '
            'cohérente\n'
            '- 1 - Reproductible — Schémas de base en place dans certains domaines\n'
            '- 2 - Défini — Documenté, communiqué, appliqué dans la plupart des domaines\n'
            '- 3 - Maîtrisé — Mesuré avec des KPI, amélioré systématiquement\n'
            '- 4 - Optimisé — Ancré dans la culture, affiné en continu\n\n'
            'Chaque évaluation enregistre :\n'
            '- Date — Quand l’évaluation a été conduite\n'
            '- Niveau de maturité — Le niveau atteint à cet instant\n'
            '- Libellé — Dérivé automatiquement du niveau\n'
            '- Évalué par — Qui a conduit l’évaluation\n'
            '- Synthèse des preuves — Quelles preuves justifient ce niveau (résultats d’audit, '
            'tendances KPI, jalons franchis)\n'
            '- Risques identifiés — Quels risques pourraient faire régresser la maturité '
            '(dépendance à des personnes clés, lacunes de gouvernance)\n'
            '- Prochaines priorités — Sur quoi travailler pour passer au niveau suivant\n\n'
            'Pourquoi des évaluations périodiques :\n'
            'La maturité n’est pas une destination — elle peut régresser si l’attention faiblit. '
            'Des évaluations trimestrielles ou annuelles rendent la maturité visible et '
            'responsabilisée. Les auditeurs cherchent la preuve que l’organisation surveille '
            'activement sa propre maturité KM.\n\n'
            'Lien avec le Questionnaire d’audit :\n'
            'Le Questionnaire d’audit (page Audit des connaissances) note des affirmations '
            'individuelles de 0 à 5 sur plusieurs dimensions. L’Évaluation de maturité est la '
            'photographie consolidée que l’équipe dirigeante valide, en s’appuyant sur les '
            'résultats du questionnaire et sur d’autres preuves.'
        ),
        'deployment.v2.maturity.level0': 'Niveau 0 - Initial (Ad hoc)',
        'deployment.v2.maturity.level1': 'Niveau 1 - Reproductible (Bases contrôlées)',
        'deployment.v2.maturity.level2': 'Niveau 2 - Défini (Opérationnel)',
        'deployment.v2.maturity.level3': 'Niveau 3 - Maîtrisé (Géré et en amélioration)',
        'deployment.v2.maturity.level4': 'Niveau 4 - Optimisé',
        'deployment.v2.phase.0': 'Phase 0 - Préparation',
        'deployment.v2.phase.1': 'Phase 1 - Pilote',
        'deployment.v2.phase.2': 'Phase 2 - Expansion',
        'deployment.v2.phase.3': 'Phase 3 - Optimisation',
        'deployment.v2.phase.all': 'Toutes les phases',
        'deployment.v2.phase_banner.format': 'Actuellement en : {phase} • {done} sur {total} éléments terminés au total',
        # Déploiement v2 — chunk 2 : retour visuel d'enregistrement, actions
        # maturité, placeholders, états vides, en-têtes et pieds de cadre.
        'deployment.v2.checklist.heading': 'Liste de déploiement par phase',
        'deployment.v2.checklist.subtext': "Suivez le déploiement opérationnel phase par phase. Chaque élément porte des preuves et des notes pour la traçabilité d'audit.",
        'deployment.v2.checklist.all_saved': 'Toutes les modifications enregistrées',
        'deployment.v2.checklist.unsaved_changes': 'Modifications non enregistrées',
        'deployment.v2.checklist.saved_at': 'Enregistré à {time}',
        'deployment.v2.checklist.edit_details_title': 'Modifier les détails',
        'deployment.v2.checklist.field.evidence': 'Preuve',
        'deployment.v2.checklist.field.notes': 'Notes',
        'deployment.v2.checklist.btn.ok': 'OK',
        'deployment.v2.checklist.btn.cancel': 'Annuler',
        'deployment.v2.maturity.heading': 'Évaluation de la maturité KM',
        'deployment.v2.maturity.subtext': "Instantanés périodiques de la maturité organisationnelle selon l'Annexe G. Cadence trimestrielle ou annuelle recommandée.",
        'deployment.v2.maturity.btn.open': "Ouvrir l'évaluation",
        'deployment.v2.maturity.btn.edit': "Modifier l'évaluation",
        'deployment.v2.maturity.btn.delete': "Supprimer l'évaluation",
        'deployment.v2.maturity.confirm.edit': "La modification d'une évaluation passée change l'historique de maturité. Continuer ?",
        'deployment.v2.maturity.confirm.delete': "Supprimer cet enregistrement d'évaluation ? Cette action est irréversible.",
        'deployment.v2.maturity.hint.select': 'Sélectionnez une évaluation pour agir.',
        'deployment.v2.maturity.dialog.open_title': "Détails de l'évaluation",
        'deployment.v2.maturity.dialog.edit_title': "Modifier l'évaluation de maturité",
        'deployment.v2.dialog.placeholder.evidence': "Quelles preuves soutiennent ce niveau de maturité ? Ex. : résultats d'audit, tendances KPI, jalons atteints...",
        'deployment.v2.dialog.placeholder.risks': 'Quels risques pourraient faire régresser la maturité ? Ex. : dépendances à des personnes clés, écarts de gouvernance, faible engagement...',
        'deployment.v2.dialog.placeholder.next_focus': 'Quel est le prochain axe pour faire progresser la maturité ? Ex. : étendre à tous les départements, formaliser les KPI, construire une communauté de pratique...',
        'deployment.v2.empty.checklist.title': 'Aucun élément de liste de déploiement',
        'deployment.v2.empty.checklist.body': 'La liste de déploiement guide le déploiement par phases. Exécutez scripts/seed_demo_data_full.py --reset pour créer la liste standard de 27 éléments.',
        'deployment.v2.empty.maturity.title': 'Aucune évaluation pour le moment',
        'deployment.v2.empty.maturity.body': "Réalisez une évaluation de maturité trimestrielle ou annuelle pour suivre l'évolution des capacités KM. Cliquez sur « Nouvelle évaluation » pour enregistrer la première.",
        'deployment.v2.framework_note.checklist': 'Alignement du cadre : Annexe G §2 (Déploiement par phase) ; ISO 30401 §10 (Amélioration) — un déploiement par phase avec preuves documentées est requis pour les audits de conformité ISO.',
        'deployment.v2.framework_note.maturity': 'Alignement du cadre : Annexe G §3 (Évaluation de maturité) ; échelle 5 niveaux alignée CMM (0-4). La dernière évaluation alimente le rapport de preuves et informe la prochaine révision de la stratégie.',
        # Actifs de connaissance – nouveaux types, rétention, contrôle données sensibles, disposition
        'model.ka.btn.sensitive_check': 'Contrôle des données sensibles',
        'model.ka.btn.record_disposal': 'Enregistrer la disposition',
        'model.ka.field.retention_category': 'Catégorie de rétention',
        'model.ka.field.retention_period': 'Durée de rétention (années)',
        'model.ka.field.references': 'Références',
        'model.ka.content.default': 'Contenu de l’actif',
        'model.ka.content.sop': 'Contenu de procédure standard',
        'model.ka.content.faq': 'Contenu FAQ',
        'model.ka.content.checklist': 'Contenu de la liste de contrôle',
        'model.ka.content.aar': 'Contenu de retour d\'expérience',
        'model.ka.field.sop.purpose': 'Objet',
        'model.ka.field.sop.scope': 'Périmètre',
        'model.ka.field.sop.responsibilities': 'Responsabilités',
        'model.ka.field.sop.procedure_steps': 'Étapes de la procédure',
        'model.ka.field.faq.question': 'Question',
        'model.ka.field.faq.answer': 'Réponse',
        'model.ka.field.faq.category': 'Catégorie',
        'model.ka.field.faq.related_assets': 'Actifs liés',
        'model.ka.field.checklist.title': 'Titre',
        'model.ka.field.checklist.items': 'Éléments de la liste (un par ligne ou tableau JSON)',
        'model.ka.field.checklist.context': 'Contexte',
        'model.ka.field.aar.event_description': 'Description de l’événement',
        'model.ka.field.aar.what_was_planned': 'Ce qui était prévu',
        'model.ka.field.aar.what_happened': 'Ce qui s’est passé',
        'model.ka.field.aar.lessons_learned': 'Leçons apprises',
        'model.ka.field.aar.recommendations': 'Recommandations',
        'model.ka.guidance.draft.ka': 'Étape suivante : rédiger les étapes de résolution, puis Soumettre pour revue.',
        'model.ka.guidance.draft.sop': 'Étape suivante : renseigner les étapes de la procédure, puis Soumettre pour revue.',
        'model.ka.guidance.draft.faq': 'Étape suivante : renseigner la question et la réponse, puis Soumettre pour revue.',
        'model.ka.guidance.draft.checklist': 'Étape suivante : renseigner les éléments de la liste, puis Soumettre pour revue.',
        'model.ka.guidance.draft.aar': 'Étape suivante : renseigner ce qui s’est passé et les leçons apprises, puis Soumettre pour revue.',
        'model.ka.sensitive.dialog.title': 'Contrôle des données sensibles',
        'model.ka.sensitive.dialog.access_denied_title': 'Accès refusé',
        'model.ka.sensitive.dialog.access_denied_msg': 'Rôle Relecteur ou Administrateur requis.',
        'model.ka.sensitive.field.contains_personal_data': 'Contient des données personnelles',
        'model.ka.sensitive.field.contains_security_details': 'Contient des détails de sécurité',
        'model.ka.sensitive.field.contains_procurement_sensitive': 'Contient des informations sensibles liées aux achats',
        'model.ka.sensitive.field.classification_correct': 'La classification est correcte',
        'model.ka.sensitive.field.access_group_correct': 'Le groupe d’accès est correct',
        'model.ka.sensitive.field.audit_trail_enabled': 'Piste d’audit activée',
        'model.ka.sensitive.field.notes': 'Notes',
        'model.ka.sensitive.btn.save': 'Enregistrer',
        'model.ka.sensitive.btn.cancel': 'Annuler',
        'model.ka.disposal.admin_only': 'L’enregistrement de la disposition est réservé au rôle Administrateur.',
        'model.ka.disposal.retired_only': 'La disposition ne peut être enregistrée que pour les actifs retirés.',
        'model.ka.disposal.dialog.title': 'Enregistrer la disposition',
        'model.ka.disposal.prompt.reason': 'Saisir le motif de la disposition :',
        'model.ka.disposal.prompt.evidence': 'Notes de preuve (facultatif) :',
        'model.ka.disposal.recorded_title': 'Disposition enregistrée',
        'model.ka.disposal.recorded_msg': "Disposition enregistrée pour « {title} » le {date}.",
        # Knowledge Assets – filtres, libellés, boutons, info-bulles, badges, conseils
        'model.ka.filter.search': 'Rechercher :',
        'model.ka.filter.type': 'Type',
        'model.ka.filter.status': 'Statut',
        'model.ka.filter.class': 'Classe',
        'model.ka.filter.linked_process': 'Processus lié',
        'model.ka.filter.all': 'Tous',
        'model.ka.col.type': 'Type',
        'model.ka.col.id': 'ID',
        'model.ka.col.title': 'Titre',
        'model.ka.section.asset_details': 'Détails de l’actif',
        'model.ka.section.governance': 'Gouvernance',
        'model.ka.field.asset_type': 'Type d’actif',
        'model.ka.field.title': 'Titre',
        'model.ka.field.linked_process': 'Processus lié',
        'model.ka.field.tags': 'Étiquettes',
        'model.ka.field.acronyms': 'Acronymes',
        'model.ka.field.synonyms': 'Synonymes',
        'model.ka.field.owner': 'Propriétaire',
        'model.ka.field.validator': 'Validateur',
        'model.ka.field.effective_date': 'Date d’effet',
        'model.ka.field.review_frequency': 'Fréquence de revue (mois)',
        'model.ka.field.next_review_date': 'Prochaine date de revue',
        'model.ka.field.classification': 'Classification',
        'model.ka.field.access_group': 'Groupe d’accès',
        'model.ka.btn.bookmark': '☆ Favori',
        'model.ka.btn.view_feedback': 'Voir les retours',
        'model.ka.btn.helpful': 'Utile ✅',
        'model.ka.btn.not_helpful': 'Inutile ❌',
        'model.ka.btn.new_asset': 'Nouvel actif',
        'model.ka.btn.new_wizard': 'Nouveau (assistant)',
        'model.ka.btn.save': 'Enregistrer',
        'model.ka.btn.submit_review': 'Soumettre pour revue',
        'model.ka.btn.approve_publish': 'Approuver la publication',
        'model.ka.btn.new_version': 'Créer une nouvelle version',
        'model.ka.btn.retire': 'Retirer',
        'model.ka.btn.mark_reviewed': 'Marquer comme revu',
        'model.ka.btn.delete': '🗑️ Supprimer',
        'model.ka.btn.discard_draft': 'Abandonner le brouillon',
        'model.ka.btn.request_access': 'Demander l’accès',
        'model.ka.indicator.missing': 'manquant',
        'model.ka.content.ka': 'Contenu d\'article de connaissance',
        'model.ka.content.adr': 'Contenu de fiche de décision',
        'model.ka.field.ka.problem': 'Problème',
        'model.ka.field.ka.symptoms': 'Symptômes',
        'model.ka.field.ka.environment': 'Environnement',
        'model.ka.field.ka.root_cause': 'Cause racine',
        'model.ka.field.ka.resolution_steps': 'Étapes de résolution',
        'model.ka.field.ka.workarounds': 'Solutions de contournement',
        'model.ka.field.ka.verification': 'Vérification',
        'model.ka.field.adr.context': 'Contexte',
        'model.ka.field.adr.decision': 'Décision',
        'model.ka.field.adr.rationale': 'Justification',
        'model.ka.field.adr.options_considered': 'Options envisagées',
        'model.ka.field.adr.consequences': 'Conséquences',
        'model.ka.tooltip.new': 'Démarrer un brouillon de fiche de décision non enregistré',
        'model.ka.tooltip.new_wizard': 'Ouvrir l’assistant de saisie guidée',
        'model.ka.tooltip.save': 'Enregistrer le brouillon de fiche de décision',
        'model.ka.tooltip.submit': 'Soumettre la fiche de décision pour revue',
        'model.ka.tooltip.publish': 'Approuver et publier la fiche de décision',
        'model.ka.tooltip.version': 'Créer une nouvelle version de la fiche de décision',
        'model.ka.tooltip.retire': 'Retirer la fiche de décision',
        'model.ka.tooltip.dispose': 'Enregistrer la disposition (Admin, actifs retirés uniquement)',
        'model.ka.tooltip.reviewed': 'Marquer la fiche de décision comme revue',
        'model.ka.tooltip.delete': 'Supprimer le brouillon de fiche de décision (Admin uniquement)',
        'model.ka.tooltip.discard': 'Abandonner le brouillon de fiche de décision non enregistré',
        'model.ka.tooltip.date_picker': 'Choisir la date d’effet de la fiche de décision',
        'model.ka.tooltip.request_access': 'Demander l’accès à une fiche de décision restreinte',
        'model.ka.tooltip.bookmark': 'Ajouter cet élément à Mon travail.',
        'model.ka.badge.initial': 'BROUILLON — modifiable',
        'model.ka.badge.format': '{status} — {mode}',
        'model.ka.badge.editable': 'modifiable',
        'model.ka.badge.readonly': 'lecture seule',
        'model.ka.badge.no_assets': 'Aucun actif. Cliquez sur Nouvelle fiche de décision',
        'model.ka.guidance.initial': 'Cliquez sur Nouvelle fiche de décision pour démarrer une session de brouillon.',
        'model.ka.guidance.under_review': 'Étape suivante : Approuver la publication (Propriétaire/Validateur/Date d’effet requis).',
        'model.ka.guidance.published': 'Lecture seule. Créez une nouvelle version pour proposer des modifications.',
        'model.ka.publish.missing': 'Manquant pour publication : {list}',
        'model.ka.publish.ready': 'Prérequis de publication satisfaits.',
        'model.ka.publish.prereqs_ready': 'Prérequis de publication : prêt',
        'model.ka.publish.prereqs_missing': 'Prérequis de publication : {list} manquant(s)',
        'model.ka.feedback.initial': 'Retour sur article de connaissance : —',
        'model.ka.feedback.na': 'Retour sur article de connaissance : non applicable pour ce type d’actif',
        'model.ka.feedback.summary': 'Retour sur article de connaissance : Utile {helpful} | Inutile {not_helpful}',
        'model.ka.untitled': '{type} sans titre',
        'model.ka.reason.draft_enabled': 'Activé pour une session de brouillon de fiche de décision non enregistrée.',
        'model.ka.reason.draft_disabled': 'Désactivé : Administrateur/Éditeur requis.',
        'model.ka.reason.retire_enabled': 'Un administrateur peut retirer cet actif.',
        'model.ka.reason.retire_disabled': 'Seul un administrateur peut retirer un actif publié ou remplacé.',
        'model.ka.reason.dispose_enabled': 'Enregistrer la disposition (Admin + Retiré requis).',
        'model.ka.reason.dispose_disabled': 'Désactivé : Admin + actif retiré requis.',
        'model.ka.reason.delete_enabled': 'Activé : supprimer le brouillon.',
        'model.ka.reason.delete_disabled': 'Désactivé : Admin + brouillon requis.',
        'model.ka.reason.discard_enabled': 'Activé pour un brouillon non enregistré.',
        'model.ka.reason.discard_disabled': 'Désactivé : uniquement pour brouillon non enregistré.',
        'model.ka.type.ADR': 'Fiche de décision',
        'model.ka.type.KA': 'Article de connaissance',
        'model.ka.type.SOP': 'Procédure standard',
        'model.ka.type.FAQ': 'FAQ',
        'model.ka.type.CHECKLIST': 'Liste de contrôle',
        'model.ka.type.AAR': 'Retour d\'expérience',
        'model.ka.retention.empty': '',
        'model.ka.retention.operational': 'Opérationnel',
        'model.ka.retention.decision_record': 'Registre des décisions',
        'model.ka.retention.audit_evidence': 'Preuves d’audit',
        'model.ka.retention.access_log': 'Journal d’accès',
        'model.ka.retention.personal_data': 'Données personnelles',
        'model.ka.retention.superseded_version': 'Version remplacée',
        # Assistant de saisie
        'model.capture_wizard.title': 'Assistant de saisie',
        'model.capture_wizard.step.1': '1) Choisir le type',
        'model.capture_wizard.step.2': '2) Titre et classification',
        'model.capture_wizard.step.3': '3) Lier le contexte',
        'model.capture_wizard.step.4': '4) Modèle de contenu',
        'model.capture_wizard.step.5': '5) Affectation de gouvernance',
        'model.capture_wizard.step.6': '6) Revue et confirmation',
        'model.capture_wizard.heading.1': 'Sélectionner le type d’actif',
        'model.capture_wizard.heading.2': 'Titre et classification',
        'model.capture_wizard.heading.3': 'Lier le contexte',
        'model.capture_wizard.heading.4': 'Modèle de contenu',
        'model.capture_wizard.heading.5': 'Affectation de gouvernance',
        'model.capture_wizard.heading.6': 'Revue et confirmation',
        'model.process_wizard.heading.1': 'Bases',
        'model.process_wizard.heading.2': 'Gouvernance',
        'model.process_wizard.heading.3': 'Tâches',
        'model.process_wizard.heading.4': 'Contrôles qualité',
        'model.process_wizard.heading.5': 'Revue et confirmation',
        'model.capture_wizard.btn.back': 'Retour',
        'model.capture_wizard.btn.next': 'Suivant',
        'model.capture_wizard.btn.save_draft': 'Enregistrer le brouillon',
        'model.capture_wizard.btn.save_submit': 'Enregistrer et soumettre',
        'model.capture_wizard.btn.cancel': 'Annuler',
        'model.capture_wizard.type.KA': 'Article de connaissance',
        'model.capture_wizard.type.ADR': 'Fiche de décision',
        'model.capture_wizard.type.SOP': 'Procédure standard',
        'model.capture_wizard.type.FAQ': 'FAQ — Foire aux questions',
        'model.capture_wizard.type.CHECKLIST': 'Liste de contrôle / procédure',
        'model.capture_wizard.type.AAR': 'Retour d\'expérience',
        'model.capture_wizard.field.title_required': 'Titre *',
        'model.capture_wizard.field.classification': 'Classification',
        'model.capture_wizard.field.access_group': 'Groupe d’accès',
        'model.capture_wizard.field.tags': 'Étiquettes',
        'model.capture_wizard.field.acronyms': 'Acronymes',
        'model.capture_wizard.field.synonyms': 'Synonymes',
        'model.capture_wizard.btn.suggest_tags': 'Suggérer des étiquettes',
        'model.capture_wizard.field.link_process': 'Lier à un processus (facultatif)',
        'model.capture_wizard.field.owner': 'Propriétaire',
        'model.capture_wizard.field.validator': 'Validateur',
        'model.capture_wizard.field.effective_date': 'Date d’effet',
        'model.capture_wizard.field.review_frequency': 'Fréquence de revue (mois)',
        'model.capture_wizard.field.next_review_date': 'Prochaine date de revue',
        'model.capture_wizard.btn.autonumber': 'Numéroter automatiquement',
        'model.capture_wizard.field.ka.problem': 'Problème',
        'model.capture_wizard.field.ka.symptoms': 'Symptômes',
        'model.capture_wizard.field.ka.environment': 'Environnement',
        'model.capture_wizard.field.ka.root_cause': 'Cause racine',
        'model.capture_wizard.field.ka.resolution_steps': 'Résolution',
        'model.capture_wizard.field.ka.workarounds': 'Contournement',
        'model.capture_wizard.field.ka.verification': 'Vérification',
        'model.capture_wizard.field.references': 'Références',
        'model.capture_wizard.field.sop.purpose': 'Objet',
        'model.capture_wizard.field.sop.scope': 'Périmètre',
        'model.capture_wizard.field.sop.responsibilities': 'Responsabilités',
        'model.capture_wizard.field.sop.procedure_steps': 'Étapes de la procédure',
        'model.capture_wizard.field.faq.question': 'Question',
        'model.capture_wizard.field.faq.answer': 'Réponse',
        'model.capture_wizard.field.faq.category': 'Catégorie',
        'model.capture_wizard.field.faq.related_assets': 'Actifs liés',
        'model.capture_wizard.field.checklist.title': 'Titre',
        'model.capture_wizard.field.checklist.items': 'Éléments de la liste (un par ligne ou tableau JSON)',
        'model.capture_wizard.field.checklist.context': 'Contexte',
        'model.capture_wizard.field.aar.event_description': 'Description de l’événement',
        'model.capture_wizard.field.aar.what_was_planned': 'Ce qui était prévu',
        'model.capture_wizard.field.aar.what_happened': 'Ce qui s’est passé',
        'model.capture_wizard.field.aar.lessons_learned': 'Leçons apprises',
        'model.capture_wizard.field.aar.recommendations': 'Recommandations',
        'model.capture_wizard.field.adr.context': 'Contexte',
        'model.capture_wizard.field.adr.decision': 'Décision',
        'model.capture_wizard.field.adr.rationale': 'Justification',
        'model.capture_wizard.field.adr.options': 'Options',
        'model.capture_wizard.field.adr.consequences': 'Conséquences',
        'model.capture_wizard.review.type': 'Type : {value}',
        'model.capture_wizard.review.title': 'Titre : {value}',
        'model.capture_wizard.review.classification': 'Classification : {value}',
        'model.capture_wizard.review.access_group': 'Groupe d’accès : {value}',
        'model.capture_wizard.review.linked_process': 'Processus lié : {value}',
        'model.capture_wizard.review.missing': 'Prérequis manquants : {value}',
        'model.capture_wizard.review.submit_eligibility': 'Vous pouvez soumettre pour revue : {eligible} ({reason})',
        'model.capture_wizard.review.none': 'Aucun',
        'model.capture_wizard.review.em_dash': '—',
        'model.capture_wizard.review.yes': 'Oui',
        'model.capture_wizard.review.no': 'Non',
        'model.capture_wizard.error.view_only': 'Lecture seule. Demandez à un administrateur pour modifier.',
        'model.capture_wizard.error.title_required': 'Le titre est requis.',
        'model.capture_wizard.error.access_group_required': 'Le groupe d’accès est requis pour Confidentiel/Restreint.',
        'model.capture_wizard.error.ka_resolution': 'Un article de connaissance nécessite un contenu de Résolution.',
        'model.capture_wizard.error.adr_decision_rationale': 'Une fiche de décision nécessite une Décision et une Justification.',
        'model.capture_wizard.error.sop_procedure': 'Une procédure standard nécessite des Étapes de procédure.',
        'model.capture_wizard.error.faq_question_answer': 'Une FAQ nécessite une Question et une Réponse.',
        'model.capture_wizard.error.checklist_items': 'Une liste de contrôle nécessite des Éléments de liste.',
        'model.capture_wizard.error.aar_content': 'Un retour d\'expérience nécessite Ce qui s’est passé et des Leçons apprises.',
        'model.capture_wizard.canceled': 'Assistant annulé. Aucune donnée enregistrée.',
        'knowledge_audit.tab.audit_inputs': 'Données d’audit',
        'knowledge_audit.tab.knowledge_map': 'Cartographie des connaissances',
        'knowledge_audit.tab.risk_register': 'Registre des risques',
        'knowledge_audit.tab.audit_questionnaire': 'Questionnaire d’audit',
        'knowledge_audit.common.filter.all': 'Tous',
        'knowledge_audit.common.scope.global': 'Global',
        'knowledge_audit.common.scope.institution': 'Institution',
        'knowledge_audit.common.scope.department': 'Département',
        'knowledge_audit.audit.viewer.read_only': 'Lecture seule',
        'knowledge_audit.audit.viewer.message': 'L’audit des connaissances est restreint pour le rôle Lecteur',
        'knowledge_audit.audit.coverage_status.good': 'Bon',
        'knowledge_audit.audit.coverage_status.partial': 'Partiel',
        'knowledge_audit.audit.coverage_status.missing': 'Manquant',
        'knowledge_audit.audit.yes': 'Oui',
        'knowledge_audit.audit.no': 'Non',
        'knowledge_audit.audit.review_gap.overdue_review': 'Revue en retard',
        'knowledge_audit.audit.review_gap.missing_schedule': 'Calendrier de revue manquant',
        'knowledge_audit.audit.review_gap.due_soon': 'À échéance dans les 30 prochains jours',
        'knowledge_audit.audit.review_gap.missing_validator': 'Validateur manquant',
        'knowledge_audit.audit.dependency.single_point': 'Point de défaillance unique',
        'knowledge_audit.audit.dependency.monitor_load': 'Surveiller la charge',
        'knowledge_audit.audit.search_signal.unserved': 'Sujet non couvert',
        'knowledge_audit.audit.search_signal.repeated_unsolved': 'Non résolu récurrent',
        'knowledge_audit.audit.search_signal.low_helpfulness_risk': 'Risque de faible utilité',
        'knowledge_audit.audit.search_signal.monitor': 'À surveiller',
        'knowledge_audit.audit.search_signal.low_helpfulness_asset': 'Actif à faible utilité',
        'knowledge_audit.audit.search_signal.slow_retrieval': 'Récupération lente (moyenne {avg_sec})',
        'knowledge_audit.audit.governance_gap.stale_draft': 'Brouillon obsolète (>30 j)',
        'knowledge_audit.audit.governance_gap.stuck_review': 'Bloqué en revue (>14 j)',
        'knowledge_audit.audit.governance_gap.missing_effective_date': 'Publié sans date d’entrée en vigueur',
        'knowledge_audit.audit.governance_gap.orphan_metadata': 'Propriétaire ou validateur manquant ou inconnu',
        'knowledge_audit.audit.governance_gap.invalid_link': 'Référence de processus liée invalide',
        'knowledge_audit.audit.governance_gap.repeat_changes': 'Cycle de demandes de modifications répété ({cnt}x)',
        'knowledge_audit.audit.item_type.process': 'Processus',
        'knowledge_audit.audit.item_type.ka_adr': 'Article de connaissance/Fiche de décision',
        'knowledge_audit.audit.item_type.asset': 'Actif',
        'knowledge_audit.audit.item_label': 'Élément n°{item_id}',
        'knowledge_audit.audit.age_days': '{days} j',
        'knowledge_audit.audit.unknown_topic': '(sujet inconnu)',
        'knowledge_audit.audit.actor_fallback': 'Acteur n°{id}',
        'knowledge_audit.audit.feedback_fallback': 'Retour n°{id}',
        'knowledge_audit.audit.ka_from_search': 'Article de connaissance depuis la recherche : {query}',
        'knowledge_audit.audit.ka_with_title': 'Article de connaissance n°{aid} : {title}',
        'knowledge_audit.audit.untitled_ka': 'Article de connaissance sans titre',
        'knowledge_audit.audit.disposition.pending_review': 'En attente de revue',
        'knowledge_audit.audit.priority.high': 'Élevée',
        'knowledge_audit.audit.priority.medium': 'Moyenne',
        'knowledge_audit.audit.priority.low': 'Faible',
        'knowledge_audit.audit.reco.coverage': 'Créer des liens Article de connaissance/Fiche de décision pour {count} processus publiés avec une couverture partielle ou manquante.',
        'knowledge_audit.audit.reco.overdue': 'Revoir {count} éléments publiés en retard et mettre à jour leur prochaine date de revue.',
        'knowledge_audit.audit.reco.missing_validator': 'Assigner des validateurs à {count} éléments sans responsable de revue.',
        'knowledge_audit.audit.reco.dependency': 'Réexaminer la charge de {count} acteurs aux responsabilités concentrées.',
        'knowledge_audit.audit.reco.unsolved': 'Créer un article de connaissance pour {count} sujets de recherche non résolus ou non couverts récurrents.',
        'knowledge_audit.audit.reco.low_help': 'Améliorer ou refactoriser {count} articles de connaissance à faible utilité d’après les retours.',
        'knowledge_audit.audit.reco.slow_topics': 'Analyser les lenteurs de recherche pour {count} requêtes fréquentes.',
        'knowledge_audit.audit.reco.governance': 'Vérifier la gouvernance. Brouillons anciens ({stale}), revues bloquées ({stuck}), autres lacunes ({meta}).',
        'knowledge_audit.audit.reco_action.process_form': 'Ouvrir Modèle → Formulaire processus',
        'knowledge_audit.audit.reco_action.review_calendar': 'Ouvrir Gouvernance → Calendrier de revue',
        'knowledge_audit.audit.reco_action.validation_queue': 'Ouvrir Gouvernance → File de validation',
        'knowledge_audit.audit.reco_action.insights': 'Ouvrir Insights → Analyse',
        'knowledge_audit.audit.reco_action.search': 'Ouvrir Recherche',
        'knowledge_audit.audit.reco_action.knowledge_assets': 'Ouvrir Modèle → Actifs de connaissance',
        'knowledge_audit.audit.reco_action.admin_governance': 'Ouvrir Administration / Gouvernance',
        'knowledge_audit.km_map.criticality.critical': 'Critique',
        'knowledge_audit.km_map.criticality.important': 'Important',
        'knowledge_audit.km_map.criticality.low': 'Faible',
        'knowledge_audit.km_map.state.documented': 'Documenté',
        'knowledge_audit.km_map.state.partially_documented': 'Partiellement documenté',
        'knowledge_audit.km_map.state.tacit_only': 'Tacite uniquement',
        'knowledge_audit.km_map.priority.high': 'Élevée',
        'knowledge_audit.km_map.priority.medium': 'Moyenne',
        'knowledge_audit.km_map.priority.low': 'Faible',
        'knowledge_audit.risk.type.knowledge_loss': 'Perte de connaissances',
        'knowledge_audit.risk.type.duplication': 'Duplication',
        'knowledge_audit.risk.type.inconsistency': 'Incohérence',
        'knowledge_audit.risk.type.compliance_gap': 'Écart de conformité',
        'knowledge_audit.risk.type.access_failure': 'Défaillance d’accès',
        'knowledge_audit.risk.level.high': 'Élevée',
        'knowledge_audit.risk.level.medium': 'Moyenne',
        'knowledge_audit.risk.level.low': 'Faible',
        'knowledge_audit.risk.status.open': 'Ouvert',
        'knowledge_audit.risk.status.mitigated': 'Atténué',
        'knowledge_audit.risk.status.accepted': 'Accepté',
        'knowledge_audit.risk.status.closed': 'Fermé',
        # Audit de connaissances v2 — aide au niveau de la page, par onglet et par section.
        'knowledge_audit.v2.help.close': 'Fermer',
        'knowledge_audit.v2.help.page.title': "À propos de l'audit de connaissances",
        'knowledge_audit.v2.help.page.body': (
            "La page Audit de connaissances est le moteur de diagnostic du référentiel KM. "
            "Elle évalue la santé du système de connaissances de votre organisation selon plusieurs dimensions "
            "et produit des recommandations actionnables.\n\n"
            "Quatre onglets fonctionnent ensemble :\n\n"
            "- Entrées d'audit — La vue analytique principale. Calcule le Score de santé des connaissances, met en évidence les lacunes et les risques sur "
            "Couverture / Revues / Dépendances / Recherche / Gouvernance, et recommande des actions concrètes.\n\n"
            "- Carte des connaissances — Un inventaire processus par processus de qui détient quelle connaissance, son niveau de criticité et son niveau de documentation actuel. "
            "C'est l'artefact canonique de cartographie des connaissances exigé par l'annexe B.\n\n"
            "- Registre des risques — Risques de connaissances identifiés (perte de connaissances, écarts de conformité, incohérence, duplication, défaillance d'accès) avec suivi de probabilité, d'impact "
            "et de statut. Requis pour la pensée fondée sur le risque ISO 30401.\n\n"
            "- Questionnaire d'audit — Un instrument d'auto-évaluation qui note les dimensions de maturité KM sur une échelle de 0 à 5. "
            "Utilisé comme entrée pour l'évaluation de maturité de la page Déploiement.\n\n"
            "Comment utiliser cette page :\n"
            "Lancez un audit périodiquement (généralement trimestriel ou annuel). Appliquez les Filtres d'audit pour cadrer l'évaluation "
            "(Global / Institution / Département / Type). Examinez les résultats de chaque section, explorez les lacunes, prenez les actions recommandées "
            "et relancez l'audit à la cadence suivante pour mesurer l'amélioration. Les résultats d'audit alimentent le dossier Rapports & Preuves et orientent les révisions de stratégie.\n\n"
            "Alignement référentiel : ISO 30401 §6.1.2 (besoins en connaissances), §9.1 (surveillance, mesure, analyse, évaluation) ; "
            "critère Résultats EFQM ; annexe B (Boîte à outils d'audit de connaissances) du référentiel."
        ),
        'knowledge_audit.v2.help.audit_inputs.title': "À propos des entrées d'audit",
        'knowledge_audit.v2.help.audit_inputs.body': (
            "L'onglet Entrées d'audit est l'espace de travail analytique principal de l'Audit de connaissances. "
            "Tout le contenu ci-dessous est calculé à partir des données déjà présentes dans le système ; vous ne saisissez pas directement de données d'audit ici — vous les analysez.\n\n"
            "Ce que contient l'onglet :\n"
            "- Score de santé des connaissances — Un indicateur heuristique fondé sur la couverture, les retards et les anomalies de gouvernance.\n"
            "- Filtres d'audit — Cadrez l'analyse sur Global / une Institution / Département / Type / Statut spécifique.\n"
            "- Résumé de l'audit de connaissances — Cinq cartes métriques, une par dimension d'audit, indiquant le nombre de problèmes trouvés.\n"
            "- Couverture & lacunes — Liste les processus dépourvus d'article de connaissance ou de registre de décision.\n"
            "- Risque de dépendance — Identifie les acteurs qui concentrent trop de rôles de processus ou de transferts (candidats au point unique de défaillance).\n"
            "- Recherche & récupération — Associe les requêtes des utilisateurs à leur taux de succès et au nombre d'actifs correspondants, faisant émerger des signaux de lacune.\n"
            "- Gouvernance & qualité — Liste les lacunes de revue (retards, dates ou validateurs manquants) et les Lacunes de gouvernance (éléments avec problèmes de métadonnées ou de flux).\n"
            "- Retours promus — Éléments de retour qui ont été promus à une disposition de niveau audit, avec justification.\n"
            "- Recommandations — Bannières d'action générées algorithmiquement avec étiquettes de gravité et liens de navigation directs.\n\n"
            "Comment lire cet onglet :\n"
            "De haut en bas. Commencez par le Score de santé, explorez la carte de résumé la moins performante, prenez les actions recommandées et relancez."
        ),
        'knowledge_audit.v2.help.knowledge_map.title': 'À propos de la carte des connaissances',
        'knowledge_audit.v2.help.knowledge_map.body': (
            "La Carte des connaissances est l'inventaire canonique de qui détient quelle connaissance dans l'organisation, mappée aux processus.\n\n"
            "Chaque entrée comporte :\n"
            "- Processus — Le processus métier que la connaissance soutient\n"
            "- Domaine — Le domaine de connaissance (ex. droit fiscal, politiques RH, architecture IT)\n"
            "- Détenteur — L'acteur qui détient actuellement cette connaissance\n"
            "- Criticité — Importance de la connaissance (Critique / Important / Faible)\n"
            "- État actuel — Niveau de documentation (Tacite uniquement / Partiellement documenté / Documenté)\n"
            "- Priorité de capture — Urgence des travaux de capture (Élevée / Moyenne / Faible)\n\n"
            "Utilisez cet onglet pour :\n"
            "- Identifier les entrées Tacite uniquement + Critique — ce sont les cibles de capture les plus prioritaires\n"
            "- Identifier les entrées à détenteur unique sur des processus Critiques — ce sont des risques de dépendance\n"
            "- Suivre la progression au fil du temps à mesure que les éléments passent de Tacite uniquement à Partiellement documenté puis à Documenté\n\n"
            "Alignement référentiel : annexe B §3 (Cartographie processus-connaissances). La Carte des connaissances alimente le backlog de l'assistant de capture et les Domaines prioritaires de la Stratégie."
        ),
        'knowledge_audit.v2.help.risk_register.title': 'À propos du registre des risques',
        'knowledge_audit.v2.help.risk_register.body': (
            "Le Registre des risques suit les risques liés aux connaissances identifiés, avec leur probabilité, leur impact et leur statut actuel.\n\n"
            "Chaque risque comporte :\n"
            "- Domaine — Le champ du risque (Expertise fiscale, modes opératoires, modèles, recherche, accès, etc.)\n"
            "- Description — L'énoncé spécifique du risque\n"
            "- Type — Perte de connaissances / Écart de conformité / Incohérence / Duplication / Défaillance d'accès\n"
            "- Probabilité — Faible / Moyenne / Élevée\n"
            "- Impact — Faible / Moyen / Élevé\n"
            "- Statut — Ouvert / Accepté / Atténué / Fermé\n\n"
            "Types de risques expliqués :\n"
            "- Perte de connaissances — Un détenteur peut partir ou devenir indisponible, emportant des connaissances tacites critiques\n"
            "- Écart de conformité — Des connaissances obsolètes ou manquantes provoquent une non-conformité réglementaire\n"
            "- Incohérence — La nomenclature, la structure ou le contenu varie dans le référentiel, ce qui nuit à la trouvabilité\n"
            "- Duplication — Plusieurs sources de vérité pour la même connaissance créent une charge de maintenance et de la confusion\n"
            "- Défaillance d'accès — Un accès restreint empêche les utilisateurs légitimes de réaliser leur travail\n\n"
            "Cycle de vie d'un risque :\n"
            "Ouvert → Accepté (consciemment toléré, avec justification) OU Atténué (action prise pour le réduire) OU Fermé (n'est plus applicable).\n\n"
            "Alignement référentiel : ISO 30401 §6.1.1 (risques et opportunités), ISO 9001 §6.1 (pensée fondée sur le risque), annexe B §4 (Registre des risques)."
        ),
        'knowledge_audit.v2.help.questionnaire.title': "À propos du questionnaire d'audit",
        'knowledge_audit.v2.help.questionnaire.body': (
            "Le Questionnaire d'audit est un instrument d'auto-évaluation qui note la maturité KM de votre organisation selon plusieurs dimensions.\n\n"
            "Échelle :\n"
            "- 0 — Non applicable / non encore considéré\n"
            "- 1 — Initial / ad hoc — fait occasionnellement, sans approche cohérente\n"
            "- 2 — Reproductible — fait dans certains domaines, schémas de base en place\n"
            "- 3 — Défini — documenté, communiqué, appliqué dans la plupart des domaines\n"
            "- 4 — Géré — mesuré avec des KPI, amélioré systématiquement\n"
            "- 5 — Optimisé — ancré dans la culture, raffiné en continu\n\n"
            "Comment utiliser :\n"
            "1. Notez chaque énoncé honnêtement — surnoter va à l'encontre du but\n"
            "2. Ajoutez des notes pour le contexte (surtout pour les notes 0 ou 5)\n"
            "3. Enregistrez l'évaluation pour capturer un instantané de maturité\n"
            "4. Comparez aux évaluations passées pour suivre l'évolution de la maturité\n"
            "5. Alimentez les notes basses à fort impact dans les priorités d'amélioration de la Stratégie\n\n"
            "Cadence :\n"
            "Lancez un questionnaire complet annuellement. Lancez des réévaluations dimensionnelles ciblées trimestriellement lorsque qu'une initiative d'amélioration est en cours.\n\n"
            "Alignement référentiel : annexe B §5 (Questionnaire d'audit), annexe G (Évaluation de maturité) — les résultats du questionnaire alimentent le Niveau de maturité calculé sur la page Déploiement."
        ),
        'knowledge_audit.v2.help.health_score.title': 'À propos du score de santé des connaissances',
        'knowledge_audit.v2.help.health_score.body': (
            'H = max(0, 100 − 5C − 5O − 5S − 3G) points.\n'
            'C dénombre les processus publiés sans article ou fiche de décision publié. Chaque processus compte une fois.\n'
            'O dénombre les éléments publiés dont la date de revue précède le jour de référence.\n'
            'S dénombre les éléments publiés sans date de revue valide. G compte une seule fois chaque élément présentant des anomalies de gouvernance. Le détail conserve toutes les anomalies. Les délais partent de la dernière modification du brouillon (plus de 30 jours) ou de la dernière soumission (plus de 14 jours).\n'
            '\n'
            'La couverture et les retards reçoivent une priorité supérieure (cinq points) aux autres anomalies de gouvernance (trois points). Ces poids fixes ne sont pas étalonnés. Les résultats dépendent du volume et des filtres. Éviter les comparaisons entre organismes et toute conclusion sur la maturité.\n'
            '\n'
            'Un validateur manquant contribue à G. Les échéances proches sont indicatives. Les éléments sans date et ceux en retard ont le même poids pour éviter que la suppression d’une date améliore le score.\n'
            '\n'
            'Le vert commence à 80 points et l’orange à 60. En dessous de 60, le score est rouge. Sans processus publié, le score est indisponible.'
        ),
        'knowledge_audit.v2.help.filters.title': "À propos des filtres d'audit",
        'knowledge_audit.v2.help.filters.body': (
            'Sélectionner le périmètre global, une institution ou un département, puis préciser le type ou le statut.\n'
            '\n'
            'Un actif relève de l’institution ou du département du processus lié. Les actifs non liés apparaissent au niveau global. La couverture des processus tient compte des actifs publiés même si seuls les processus sont affichés. Une sélection limitée aux actifs affiche les anomalies sans score de processus.\n'
            '\n'
            'Seuls les éléments visibles par l’acteur sont inclus. Les recherches et retours sans élément attribuable apparaissent uniquement pour un administrateur en vue globale sans filtre.'
        ),
        'knowledge_audit.v2.help.summary_cards.title': "À propos des cartes de résumé d'audit",
        'knowledge_audit.v2.help.summary_cards.body': (
            "Les cinq cartes de résumé font émerger chacune le nombre de problèmes d'une dimension d'audit.\n\n"
            "- Lacunes de couverture — Processus dépourvus d'article de connaissance ou de registre de décision. Indique une dette documentaire.\n"
            "- Lacunes de revue — Retards, dates et validateurs manquants. Les échéances proches sont indicatives.\n"
            "- Risques de dépendance — Acteurs avec trop de rôles ou transferts (candidats au point unique de défaillance). Indique un risque de résilience.\n"
            "- Lacunes recherche-offre — Requêtes utilisateurs avec faible taux de succès ou sans actifs correspondants. Indique des lacunes de récupération ou de contenu.\n"
            "- Intégrité de gouvernance — Éléments avec problèmes de métadonnées, de flux ou de nommage. Indique des lacunes de discipline qualité.\n\n"
            "Cliquez dans la section correspondante ci-dessous pour voir les éléments spécifiques signalés, puis prenez l'action recommandée."
        ),
        'knowledge_audit.v2.help.coverage_gaps.title': 'À propos de Couverture & lacunes',
        'knowledge_audit.v2.help.coverage_gaps.body': (
            "Cette section explore les Lacunes de couverture — les processus qui manquent de documentation appropriée.\n\n"
            "Chaque ligne est un processus, avec :\n"
            "- PID — Identifiant du processus\n"
            "- Processus — Nom du processus\n"
            "- Département — Département propriétaire\n"
            "- Article de connaissance — Si le processus possède au moins un KA publié\n"
            "- Registre de décision — Si le processus possède au moins une fiche de décision publiée\n"
            "- Statut de couverture — Statut calculé à partir de ce qui précède\n\n"
            "Boutons d'action :\n"
            "- Ouvrir le processus — Naviguer vers la page Processus avec ce processus présélectionné\n"
            "- Créer un article de connaissance — Ouvrir l'assistant de capture avec le type KA présélectionné et le processus lié\n"
            "- Créer un registre de décision — Ouvrir l'assistant de capture avec le type ADR présélectionné"
        ),
        'knowledge_audit.v2.help.dependency_risk.title': 'À propos du risque de dépendance',
        'knowledge_audit.v2.help.dependency_risk.body': (
            "Cette section identifie les acteurs avec une concentration de propriété de connaissance — candidats au point unique de défaillance.\n\n"
            "Chaque ligne montre :\n"
            "- Acteur — La personne analysée\n"
            "- Nombre de processus — Nombre de processus distincts sur lesquels ils ont un rôle\n"
            "- Nombre de tâches — Nombre de tâches de processus qui leur sont assignées\n"
            "- Transferts entrants/sortants — Nombre de transferts qu'ils reçoivent/initient\n"
            "- Note de risque — Signal calculé :\n"
            "  - « Candidat point unique » — Concentration élevée ; ils devraient être formés en doublon ou faire l'objet d'un plan de redondance\n"
            "  - « Surveiller la charge » — Concentration au-dessus de la moyenne ; à surveiller\n"
            "  - vide — Dans la plage normale\n\n"
            "Actions recommandées pour les Candidats point unique :\n"
            "1. Planifier une session de capture de connaissances (assistant de capture)\n"
            "2. Identifier un acteur de secours et l'assigner comme RACI « Réalisateur » en parallèle\n"
            "3. Documenter les connaissances tacites en SOP et AAR formels"
        ),
        'knowledge_audit.v2.help.search_retrieval.title': 'À propos de Recherche & récupération',
        'knowledge_audit.v2.help.search_retrieval.body': (
            "Cette section associe les requêtes réelles des utilisateurs à leur taux de succès, faisant émerger les endroits où le référentiel échoue à servir les utilisateurs.\n\n"
            "Chaque ligne montre :\n"
            "- Requête — Le terme de recherche saisi par les utilisateurs\n"
            "- Nombre de recherches — Nombre de fois où cette requête a été émise\n"
            "- Taux de succès — Pourcentage de ces recherches où l'utilisateur a cliqué sur un résultat\n"
            "- Actifs correspondants — Nombre d'actifs correspondant actuellement à cette requête\n"
            "- Signal de lacune — Signal calculé :\n"
            "  - « Critique » — Faible taux de succès ET nombre élevé de recherches (les utilisateurs échouent répétitivement)\n"
            "  - « Surveiller » — Signaux mitigés ; à surveiller\n"
            "  - « OK » — Récupération saine\n\n"
            "Actions recommandées pour les signaux Critiques :\n"
            "1. Vérifier si des actifs correspondants existent mais sont mal classés ou mal titrés\n"
            "2. Si aucun actif n'existe, c'est une lacune de contenu — ajouter au backlog de capture\n"
            "3. Si des actifs existent mais que la recherche les manque, améliorer les métadonnées, étiquettes ou synonymes"
        ),
        'knowledge_audit.v2.help.governance_quality.title': 'À propos de Gouvernance & qualité',
        'knowledge_audit.v2.help.governance_quality.body': (
            "Cette section fait émerger la dette de gouvernance via deux tableaux :\n\n"
            "Lacunes de revue — Éléments ayant dépassé leur prochaine date de revue. Chaque ligne montre Type / ID / Titre / Propriétaire / Validateur / Date de prochaine revue / Type de lacune. "
            "Agir sur ces éléments maintient la fiabilité du référentiel.\n\n"
            "Lacunes de gouvernance — Éléments avec problèmes de métadonnées, de flux ou de nommage. Chaque ligne montre Type / ID / Titre / Statut / Type de lacune / Âge / Assigné à. "
            "Types de lacunes courants :\n"
            "- « Propriétaire/validateur orphelin » — L'acteur assigné n'existe plus ou n'a pas la permission\n"
            "- « Brouillon obsolète » — Le brouillon n'a pas progressé depuis >90 jours\n"
            "- « Métadonnées manquantes » — Des champs requis comme Classification ou Date d'effet sont vides\n"
            "- « Bloqué en revue » — L'élément est En revue au-delà du SLA\n\n"
            "Boutons d'action :\n"
            "- Ouvrir l'élément — Naviguer vers la page d'édition de l'élément\n"
            "- Ouvrir le calendrier de revue — Basculer vers Revue & approbation → onglet Calendrier de revue\n"
            "- Ouvrir la gouvernance — Basculer vers Revue & approbation → onglet Décisions\n"
            "- Ouvrir la file de validation — Basculer vers Revue & approbation → onglet File de validation\n"
            "- Ouvrir l'administration — Basculer vers la page Administration (pour corriger les acteurs orphelins)"
        ),
        'knowledge_audit.v2.help.promoted_feedback.title': 'À propos des retours promus',
        'knowledge_audit.v2.help.promoted_feedback.body': (
            "Les retours deviennent « Promus » lorsque l'examen au niveau de l'audit détermine qu'ils signalent un problème systémique mérite d'être suivi au niveau de l'audit "
            "(plutôt que d'être résolu comme un retour individuel).\n\n"
            "Chaque ligne montre :\n"
            "- ID retour — Référence à l'élément de retour d'origine\n"
            "- Catégorie — Type de problème soulevé\n"
            "- Titre — Titre court issu du retour d'origine\n"
            "- Statut de promotion — Pourquoi il a été promu (Pattern / Stratégique / Transverse)\n"
            "- Disposition d'audit — Comment l'équipe d'audit l'a positionné (Surveiller / Investiguer / Action / Fermé)\n"
            "- Propriétaire — Membre de l'équipe d'audit responsable\n"
            "- Justification — Pourquoi l'équipe d'audit a promu ce retour\n"
            "- Dates de création / mise à jour\n\n"
            "Pourquoi c'est important :\n"
            "La plupart des retours se résolvent au niveau opérationnel (Partage & culture → Retour / Amélioration). "
            "Mais certains retours révèlent des schémas systémiques plus profonds — ceux-ci sont promus ici pour un suivi inter-cycles. "
            "C'est le mécanisme d'entrée de l'équipe d'audit, distinct du traitement opérationnel des retours."
        ),
        'knowledge_audit.v2.help.recommendations.title': 'À propos des recommandations',
        'knowledge_audit.v2.help.recommendations.body': (
            "Les recommandations sont des bannières d'action générées algorithmiquement à partir des constats d'audit ci-dessus.\n\n"
            "Étiquettes de gravité :\n"
            "- [Élevée] — Bannière rouge ; agir immédiatement\n"
            "- [Moyenne] — Bannière orange ; agir ce cycle\n"
            "- [Faible] — Bannière bleue ; agir lorsque la capacité le permet\n\n"
            "Chaque bannière inclut :\n"
            "- Une recommandation spécifique liée à un constat (ex. : « Diversifier les affectations pour 1 zone d'acteur/processus à risque de dépendance »)\n"
            "- Un lien de navigation direct vers la page pertinente où l'action peut être prise\n\n"
            "Comment les recommandations sont générées :\n"
            "Un moteur de règles évalue les constats dimensionnels et produit des recommandations lorsque des seuils sont franchis. Exemples :\n"
            "- Risque de dépendance : nombre de candidats point unique > 0 → « Diversifier les affectations… »\n"
            "- Lacune de gouvernance : nombre > seuil → « Résoudre les problèmes d'intégrité de gouvernance… »\n"
            "- Lacune de couverture sur un processus Critique → « Capturer le processus critique X… »\n"
            "- Lacune recherche-offre avec nombre élevé → « Investiguer la requête de recherche X… »\n\n"
            "Les recommandations ne sont pas exhaustives. Examinez aussi les constats sous-jacents — certains problèmes nécessitent un jugement humain que les règles ne peuvent pas faire émerger."
        ),
        'knowledge_audit.audit_inputs.heading': "Entrées d'audit",
        'knowledge_audit.km_map.heading': 'Carte des connaissances',
        'knowledge_audit.risk.heading': 'Registre des risques',
        # ── Knowledge Audit chunk 2: health, headings, action bars (FR) ──
        'knowledge_audit.v2.health.healthy': 'En bonne santé',
        'knowledge_audit.v2.health.needs_work': 'À améliorer',
        'knowledge_audit.v2.health.critical': 'Critique',
        'knowledge_audit.v2.km.heading': 'Carte processus-connaissances',
        'knowledge_audit.v2.km.subtext': "Inventaire de qui détient quelle connaissance à travers les processus. Utilisez-le pour identifier les entrées Tacite + Critique qui nécessitent une capture.",
        'knowledge_audit.v2.risk.heading': 'Registre des risques de connaissance',
        'knowledge_audit.v2.risk.subtext': "Risques de connaissance identifiés avec probabilité, impact et statut actuel. Requis pour l'approche par les risques d'ISO 30401.",
        'knowledge_audit.v2.km.btn.open': "Ouvrir l'entrée",
        'knowledge_audit.v2.km.btn.edit': "Modifier l'entrée",
        'knowledge_audit.v2.km.btn.delete': "Supprimer l'entrée",
        'knowledge_audit.v2.km.confirm.delete': 'Supprimer cette entrée de la carte des connaissances ?',
        'knowledge_audit.v2.risk.btn.open': 'Ouvrir le risque',
        'knowledge_audit.v2.risk.btn.edit': 'Modifier le risque',
        'knowledge_audit.v2.risk.btn.change_status': 'Changer le statut',
        'knowledge_audit.v2.risk.btn.delete': 'Supprimer le risque',
        'knowledge_audit.v2.risk.confirm.delete': 'Supprimer ce risque ?',
        'knowledge_audit.v2.risk.prompt.change_status_rationale': 'Saisir la justification du changement de statut :',
        'knowledge_audit.v2.risk.history.title': 'Historique des changements de statut',
        'knowledge_audit.v2.risk.history.empty': 'Aucun changement de statut enregistré.',
        'knowledge_audit.v2.hint.select_row': 'Sélectionnez une ligne pour agir.',
        # Risk type labels
        'knowledge_audit.v2.risk.type.knowledge_loss': 'Perte de connaissance',
        'knowledge_audit.v2.risk.type.compliance_gap': 'Écart de conformité',
        'knowledge_audit.v2.risk.type.inconsistency': 'Incohérence',
        'knowledge_audit.v2.risk.type.duplication': 'Duplication',
        'knowledge_audit.v2.risk.type.access_failure': "Échec d'accès",
        # Severity labels
        'knowledge_audit.v2.severity.low': 'Faible',
        'knowledge_audit.v2.severity.medium': 'Moyen',
        'knowledge_audit.v2.severity.high': 'Élevé',
        # Risk status labels
        'knowledge_audit.v2.risk.status.open': 'Ouvert',
        'knowledge_audit.v2.risk.status.accepted': 'Accepté',
        'knowledge_audit.v2.risk.status.mitigated': 'Atténué',
        'knowledge_audit.v2.risk.status.closed': 'Fermé',
        # Knowledge Map criticality
        'knowledge_audit.v2.km.criticality.critical': 'Critique',
        'knowledge_audit.v2.km.criticality.important': 'Important',
        'knowledge_audit.v2.km.criticality.low': 'Faible',
        # Knowledge Map current state
        'knowledge_audit.v2.km.state.tacit_only': 'Tacite uniquement',
        'knowledge_audit.v2.km.state.partially_documented': 'Partiellement documenté',
        'knowledge_audit.v2.km.state.documented': 'Documenté',
        # Knowledge Map capture priority
        'knowledge_audit.v2.km.priority.high': 'Élevée',
        'knowledge_audit.v2.km.priority.medium': 'Moyenne',
        'knowledge_audit.v2.km.priority.low': 'Faible',
        # Audit filter scope values
        'knowledge_audit.v2.scope.global': 'Global',
        'knowledge_audit.v2.scope.institution': 'Institution',
        'knowledge_audit.v2.scope.department': 'Département',
        'knowledge_audit.v2.scope.all': 'Tous',
        # Search & Retrieval gap signals
        'knowledge_audit.v2.search.signal.critical': 'Critique',
        'knowledge_audit.v2.search.signal.monitor': 'À surveiller',
        'knowledge_audit.v2.search.signal.ok': 'OK',
        # Dependency Risk notes
        'knowledge_audit.v2.dependency.note.single_point': 'Point unique candidat',
        'knowledge_audit.v2.dependency.note.monitor': 'Surveiller la charge',
        # Recommendation severity tags
        'knowledge_audit.v2.recommendation.severity.high': 'Élevée',
        'knowledge_audit.v2.recommendation.severity.medium': 'Moyenne',
        'knowledge_audit.v2.recommendation.severity.low': 'Faible',
        # Questionnaire scale legend (full)
        'knowledge_audit.v2.scale.0': '0 — Sans objet',
        'knowledge_audit.v2.scale.1': '1 — Initial',
        'knowledge_audit.v2.scale.2': '2 — Reproductible',
        'knowledge_audit.v2.scale.3': '3 — Défini',
        'knowledge_audit.v2.scale.4': '4 — Maîtrisé',
        'knowledge_audit.v2.scale.5': '5 — Optimisé',
        # Questionnaire compact scale labels (under each radio)
        'knowledge_audit.v2.scale.compact.0': 'S.O.',
        'knowledge_audit.v2.scale.compact.1': 'Initial',
        'knowledge_audit.v2.scale.compact.2': 'Reproductible',
        'knowledge_audit.v2.scale.compact.3': 'Défini',
        'knowledge_audit.v2.scale.compact.4': 'Maîtrisé',
        'knowledge_audit.v2.scale.compact.5': 'Optimisé',
        # Maturity Level labels (Assessment History)
        'knowledge_audit.v2.maturity.initial': 'Initial',
        'knowledge_audit.v2.maturity.repeatable': 'Reproductible',
        'knowledge_audit.v2.maturity.defined': 'Défini',
        'knowledge_audit.v2.maturity.managed': 'Maîtrisé',
        'knowledge_audit.v2.maturity.optimizing': 'Optimisé',
        # Save Assessment / Reset / History action labels
        'knowledge_audit.v2.assessment.btn.save': "Enregistrer l'évaluation",
        'knowledge_audit.v2.assessment.btn.reset': 'Réinitialiser le formulaire',
        'knowledge_audit.v2.assessment.btn.open': "Ouvrir l'évaluation",
        'knowledge_audit.v2.assessment.btn.compare': "Comparer à l'actuelle",
        'knowledge_audit.v2.assessment.btn.delete': "Supprimer l'évaluation",
        'knowledge_audit.v2.assessment.confirm.reset': 'Réinitialiser toutes les réponses ? Le progrès non enregistré sera perdu.',
        'knowledge_audit.v2.assessment.confirm.delete': "Supprimer cet enregistrement d'évaluation ?",
        'knowledge_audit.v2.assessment.history.heading': 'Historique des évaluations',
        'knowledge_audit.v2.assessment.history.help.title': "À propos de l'historique des évaluations",
        'knowledge_audit.v2.assessment.history.help.body': (
            'L’historique des évaluations est l’enregistrement longitudinal de toutes les évaluations de maturité enregistrées au fil du temps. Utilisez-le pour :\n\n'
            '- Suivre l’évolution de la maturité — Comparez les évaluations d’une année à l’autre pour vérifier les progrès\n'
            '- Identifier les régressions — Une baisse dans une dimension signale un point d’attention\n'
            '- Construire des preuves — Les évaluations passées font partie de la piste d’audit ISO 30401\n'
            '- Soutenir les révisions de stratégie — Les tendances de maturité éclairent la prochaine version de la Stratégie\n\n'
            'Correspondance des niveaux de maturité (à partir du score moyen) :\n'
            '- 0,0–1,0 → Initial\n'
            '- 1,0–2,0 → Reproductible\n'
            '- 2,0–3,0 → Défini\n'
            '- 3,0–4,0 → Maîtrisé\n'
            '- 4,0–5,0 → Optimisé\n\n'
            "Ces niveaux alimentent l’Évaluation de la maturité de la page Déploiement, qui utilise la dernière évaluation comme instantané de maturité canonique."
        ),
        'knowledge_audit.v2.assessment.col.id': 'ID',
        'knowledge_audit.v2.assessment.col.date': 'Date',
        'knowledge_audit.v2.assessment.col.assessor': 'Évaluateur',
        'knowledge_audit.v2.assessment.col.avg_score': 'Score moyen',
        'knowledge_audit.v2.assessment.col.maturity': 'Niveau de maturité',
        'knowledge_audit.v2.assessment.col.questions_answered': 'Total des questions répondues',
        'knowledge_audit.v2.assessment.history.hint': "Les évaluations enregistrées sont stockées dans l'historique des évaluations ci-dessous.",
        # Empty states
        'knowledge_audit.v2.empty.audit_inputs.title': 'Aucune donnée à auditer pour le moment',
        'knowledge_audit.v2.empty.audit_inputs.body': (
            "L'audit a besoin de processus, d'actifs de connaissances et d'activité pour analyser. Commencez par créer "
            'des processus dans la page Processus et capturer des actifs de connaissances via l’Assistant de capture.'
        ),
        'knowledge_audit.v2.empty.km.title': 'Aucune entrée dans la carte des connaissances',
        'knowledge_audit.v2.empty.km.body': (
            "Cartographiez vos processus avec les détenteurs des connaissances critiques. "
            "Cliquez sur « Nouvelle entrée » pour ajouter la première ligne."
        ),
        'knowledge_audit.v2.empty.risk.title': 'Aucun risque enregistré pour le moment',
        'knowledge_audit.v2.empty.risk.body': (
            "Identifier tôt les risques de connaissance vous permet de les atténuer avant qu'ils ne se concrétisent. "
            "Cliquez sur « Nouveau risque » pour enregistrer le premier."
        ),
        'knowledge_audit.v2.empty.history.title': 'Aucune évaluation enregistrée pour le moment',
        'knowledge_audit.v2.empty.history.body': (
            "Complétez le questionnaire ci-dessus et cliquez sur « Enregistrer l’évaluation » pour créer votre premier "
            "instantané de maturité."
        ),
        # Framework alignment footers
        'knowledge_audit.v2.framework_note.audit_inputs': (
            "Alignement du cadre : ISO 30401 §9.1 (surveillance, mesure, analyse, évaluation) ; "
            "critère Résultats EFQM ; Annexe B (Boîte à outils d'audit des connaissances)."
        ),
        'knowledge_audit.v2.framework_note.knowledge_map': (
            "Alignement du cadre : Annexe B §3 (Cartographie processus-connaissances). "
            "Alimente le backlog de l’Assistant de capture et les domaines prioritaires de la Stratégie."
        ),
        'knowledge_audit.v2.framework_note.risk_register': (
            "Alignement du cadre : ISO 30401 §6.1.1 (risques et opportunités) ; "
            "ISO 9001 §6.1 (approche par les risques) ; Annexe B §4 (Registre des risques)."
        ),
        'knowledge_audit.v2.framework_note.questionnaire': (
            "Alignement du cadre : Annexe B §5 (Questionnaire d’audit) ; Annexe G "
            "(Évaluation de la maturité). Les résultats alimentent le Niveau de maturité de la page Déploiement."
        ),
        'knowledge_audit.audit.age_day_one': '1 jour',
        'knowledge_audit.audit.age_days_n': '{days} jours',
        'knowledge_audit.km_map.dialog.edit_title': "Modifier l'entrée de la carte des connaissances",
        'knowledge_audit.risk.dialog.edit_title': 'Modifier le registre des risques',
        # ── French localization audit additions (FR) ─────────────────────
        # ui.py
        'ui.sidebar.tooltip.toggle': 'Réduire/Développer la barre latérale',
        'ui.sidebar.tooltip.theme': 'Basculer en mode clair/sombre',
        'ui.graph.placeholder.no_data': "Aucune donnée à afficher. Ajoutez d'abord des processus/tâches.",
        'ui.graph.toolbar.fit': 'Ajuster',
        'ui.graph.toolbar.hundred': '100 %',
        'ui.graph.toolbar.zoom_in': 'Zoom +',
        'ui.graph.toolbar.zoom_out': 'Zoom -',
        'ui.graph.toolbar.reset_pan': 'Réinitialiser le déplacement',
        'ui.db.no_actors': "Aucun acteur trouvé dans la base {db_path}. Mauvaise base de données ?",
        'ui.status_badge.draft_editable': 'BROUILLON — modifiable',
        'ui.status_badge.draft_readonly': 'BROUILLON — lecture seule',
        'ui.status_badge.under_review': 'EN REVUE — verrouillé',
        'ui.status_badge.published': 'PUBLIÉ — lecture seule',
        'ui.status_badge.superseded': 'REMPLACÉ — archivé',
        'ui.status_badge.retired': 'RETIRÉ — archivé',
        'ui.state_guidance.next_add_tasks': "Étape suivante : ajouter des tâches, puis Soumettre pour revue.",
        # shared_ui.py
        'shared_ui.prereq.owner': 'Propriétaire',
        'shared_ui.prereq.validator': 'Validateur',
        'shared_ui.prereq.effective_date': "Date d'entrée en vigueur",
        'shared_ui.indicator.ok': 'ok',
        'shared_ui.indicator.missing': 'manquant',
        'shared_ui.prereq.summary.missing': 'Prérequis de publication : manquant {fields}',
        'shared_ui.prereq.summary.ready': 'Prérequis de publication : prêts',
        'shared_ui.guidance.view_only': "Lecture seule. Demandez à un administrateur d'accorder l'accès en modification.",
        'shared_ui.guidance.use_new_version': 'Utilisez Créer une nouvelle version pour modifier.',
        'shared_ui.guidance.next_resolution_steps': "Étape suivante : rédiger les étapes de résolution, puis Soumettre pour revue.",
        'shared_ui.guidance.next_add_tasks': "Étape suivante : ajouter des tâches, puis Soumettre pour revue.",
        'shared_ui.guidance.read_only_state': 'État en lecture seule.',
        'shared_ui.guidance.next_approve_publish': 'Étape suivante : Approuver la publication.',
        'shared_ui.guidance.complete_prereqs': 'Étape suivante : compléter les prérequis de publication ({fields}), puis Approuver la publication.',
        # visualize_page.py
        'visualize.bookmark.off': '☆ Favori',
        'visualize.bookmark.on': '⭐ En favoris',
        'visualize.bookmark.tip.save_process': 'Enregistrer ce processus dans les favoris de Mon travail.',
        'visualize.bookmark.tip.open_process_first': "Ouvrez d'abord un processus.",
        'visualize.bookmark.tip.save_asset': "Enregistrer cet actif dans les favoris de Mon travail.",
        'visualize.bookmark.tip.open_asset_first': "Ouvrez d'abord un actif de connaissance.",
        'visualize.field.process': 'Processus :',
        'visualize.field.institution': 'Institution :',
        'visualize.field.department': 'Département :',
        'visualize.field.knowledge_asset': 'Actif de connaissance :',
        'visualize.btn.load': 'Charger',
        'visualize.btn.refresh': 'Actualiser',
        'visualize.btn.load_map': 'Charger la carte',
        'visualize.btn.view_bpmn': 'Voir le flux de processus',
        'visualize.btn.open': 'Ouvrir',
        'visualize.btn.open_larger_diagram': 'Ouvrir un diagramme plus grand',
        'visualize.tooltip.refresh_department_map': 'Actualiser la carte des départements',
        'visualize.tooltip.refresh_system_map': 'Actualiser la carte système',
        'visualize.heading.tasks': 'Tâches',
        'visualize.placeholder.no_accessible': "Aucune donnée accessible à afficher (des restrictions d'accès peuvent s'appliquer).",
        'visualize.placeholder.not_enough_tasks': 'Pas assez de tâches pour déduire les interactions.',
        'visualize.placeholder.select_process_read': 'Sélectionnez un processus pour ouvrir la vue de lecture style wiki.',
        'visualize.placeholder.select_asset_read': 'Sélectionnez un actif de connaissance pour ouvrir la vue de lecture style wiki.',
        'visualize.placeholder.no_visible_processes': 'Aucun processus visible disponible.',
        'visualize.placeholder.no_visible_assets': 'Aucun actif de connaissance visible disponible.',
        'visualize.placeholder.unable_open_process': "Impossible d'ouvrir ce processus. Actualisez et réessayez.",
        'visualize.placeholder.unable_open_asset': "Impossible d'ouvrir cet actif de connaissance. Actualisez et réessayez.",
        'visualize.placeholder.process_unavailable_fmt': "Le processus P{id} n'est plus disponible.",
        'visualize.placeholder.asset_unavailable_fmt': "L'actif de connaissance A{id} n'est plus disponible.",
        'visualize.placeholder.restricted_fmt': 'Restreint : {reason}',
        'visualize.loading.bpmn': 'Rendu du flux de processus…',
        'visualize.loading.interactions': 'Rendu des interactions…',
        'visualize.loading.institution': "Rendu de la carte d'institution…",
        'visualize.loading.institution_bpmn': "Rendu du flux de processus d'institution…",
        'visualize.loading.department': 'Rendu de la carte du département…',
        'visualize.loading.system_map': 'Rendu de la carte système…',
        'visualize.loading.bpmn_visual': 'Chargement du visuel de flux de processus…',
        'visualize.error.bpmn': 'Erreur de rendu du flux de processus',
        'visualize.error.interactions': 'Erreur de rendu des interactions',
        'visualize.error.institution_map': "Erreur de carte d'institution",
        'visualize.error.institution_bpmn': "Erreur de flux de processus d'institution",
        'visualize.error.department_map': 'Erreur de carte de département',
        'visualize.error.system_map': 'Erreur de carte système',
        'visualize.read.section.how_flows': 'Déroulement du processus',
        'visualize.read.section.related_assets': 'Actifs de connaissance associés',
        'visualize.read.section.governance_summary': 'Résumé de gouvernance',
        'visualize.read.section.knowledge_content': 'Contenu de connaissance',
        'visualize.read.section.linked_process': 'Contexte du processus lié',
        'visualize.read.section.document_info': 'Informations du document',
        'visualize.read.section.visual_support': 'Support visuel',
        'visualize.read.visual.figure_caption': 'Figure : Sortie de flux de processus/rendue existante utilisée comme support visuel pour la consultation.',
        'visualize.read.visual.no_visual': "Aucun visuel n'est actuellement disponible pour ce processus.",
        'visualize.read.visual.unable_load': "Impossible de charger le visuel. Continuez avec le texte de l'article ci-dessous.",
        'visualize.read.visual.intro_process': "La sortie de flux de processus/rendue existante est intégrée ci-dessous comme figure pour faciliter la lecture.",
        'visualize.read.visual.intro_asset': 'Pour le contexte opérationnel, le visuel du processus lié est intégré ci-dessous à partir de la sortie de flux de processus/rendue existante.',
        'visualize.read.process_intro': 'Cette page fournit une vue de consultation de {name}.',
        'visualize.read.process_summary_fallback': "L'enregistrement du processus contient actuellement un résumé court plutôt qu'une description détaillée.",
        'visualize.read.process_flow_intro': "La séquence ci-dessous résume le processus dans l'ordre opérationnel pratique.",
        'visualize.read.process_flow_empty': "Aucune séquence détaillée de tâches n'est encore disponible pour ce processus.",
        'visualize.read.related_assets_empty': "Aucun actif de connaissance associé n'est actuellement visible dans votre périmètre d'accès.",
        'visualize.read.asset_intro': 'Cette page de connaissance {asset_type} capture des connaissances gouvernées pour consultation et réutilisation.',
        'visualize.read.asset_intro_fallback': 'Elle est destinée à soutenir des décisions opérationnelles ou architecturales éclairées.',
        'visualize.read.asset_status_fmt': 'Elle est actuellement au statut {status} et en lecture seule dans cette vue.',
        'visualize.read.asset_no_sections': "Les sections de contenu détaillées n'ont pas encore été entièrement documentées pour cet actif.",
        'visualize.read.asset_linked_fmt': 'Cet actif est lié à {name}. {description}',
        'visualize.read.asset_linked_no_desc': "Le processus lié n'a pas de description étendue dans l'enregistrement actuel.",
        'visualize.read.asset_linked_ref_fmt': 'Cet actif référence le processus P{id}.',
        'visualize.read.asset_no_link': "Aucun lien de processus n'est actuellement défini pour cet actif.",
        'visualize.read.context.in_dept_inst': 'Il est principalement situé dans {department}, {institution}.',
        'visualize.read.context.in_inst': "Il est associé à l'institution {institution}.",
        'visualize.read.context.in_dept': 'Il est associé au département {department}.',
        'visualize.read.context.none': "Son contexte institutionnel n'est pas explicitement renseigné dans cet enregistrement.",
        'visualize.read.asset_section.problem': 'Problème',
        'visualize.read.asset_section.symptoms': 'Symptômes',
        'visualize.read.asset_section.environment': 'Environnement',
        'visualize.read.asset_section.root_cause': 'Cause racine',
        'visualize.read.asset_section.resolution_steps': 'Étapes de résolution',
        'visualize.read.asset_section.workarounds': 'Solutions de contournement',
        'visualize.read.asset_section.verification': 'Vérification',
        'visualize.read.asset_section.context': 'Contexte',
        'visualize.read.asset_section.decision': 'Décision',
        'visualize.read.asset_section.rationale': 'Justification',
        'visualize.read.asset_section.options_considered': 'Options envisagées',
        'visualize.read.asset_section.consequences': 'Conséquences',
        'visualize.read.asset_section.references': 'Références',
        # sharing_page.py
        'sharing.col.title': 'Titre',
        'sharing.col.target': 'Cible',
        'sharing.col.roles': 'Rôles',
        'sharing.col.completed': 'Terminé',
        'sharing.col.scope': 'Portée',
        'sharing.col.start': 'Début',
        'sharing.col.due': 'Échéance',
        'sharing.col.status': 'Statut',
        'sharing.col.participants': 'Participants',
        'sharing.col.domain': 'Domaine',
        'sharing.col.facilitator': 'Facilitateur',
        'sharing.col.members': 'Membres',
        'sharing.col.category': 'Catégorie',
        'sharing.col.submitted_by': 'Soumis par',
        'sharing.col.assigned_to': 'Assigné à',
        'sharing.col.updated': 'Mis à jour',
        'sharing.col.type': 'Type',
        'sharing.col.assigned': 'Assigné',
        'sharing.col.linked_type': 'Type lié',
        'sharing.col.linked_id': 'Id lié',
        'sharing.col.owner': 'Propriétaire',
        'sharing.col.source_feedback': 'Retour source',
        'sharing.col.date': 'Date',
        'sharing.col.actor': 'Acteur',
        'sharing.col.reason': 'Raison',
        'sharing.highlights.empty': 'Aucun point fort pour le moment.',
        # sharing_page.py: empty states (FR)
        'sharing.empty.onboarding': "Aucun élément d'intégration défini. Créez des étapes d'intégration pour guider les nouveaux membres.",
        'sharing.empty.routines': "Aucune routine de contribution active. Mettez en place des sessions régulières de capture de connaissances.",
        'sharing.empty.communities': "Aucune communauté de pratique. Créez des communautés pour connecter les détenteurs de connaissances.",
        'sharing.empty.feedback': "Aucun retour soumis. Encouragez les membres à partager leurs suggestions d'amélioration.",
        'sharing.empty.recognition': "Aucune reconnaissance enregistrée. Valorisez les contributions pour encourager le partage.",
        # sharing_page.py: form dialog titles, labels, validation (FR)
        'sharing.dialog.onboarding.title': "Ajouter un élément d'intégration",
        'sharing.dialog.onboarding.field.title': 'Titre *',
        'sharing.dialog.onboarding.field.description': 'Description',
        'sharing.dialog.onboarding.field.linked_target': 'Page/fonctionnalité liée (par ex. Stratégie, Recherche)',
        'sharing.dialog.onboarding.field.target_roles': 'Rôle(s) cible(s), séparés par des virgules (vide = tous)',
        'sharing.dialog.onboarding.field.display_order': "Ordre d'affichage",
        'sharing.dialog.onboarding.error.title_required': 'Le titre est obligatoire.',
        'sharing.dialog.onboarding.error.order_numeric': "L'ordre d'affichage doit être un nombre.",
        'sharing.dialog.routine.title': 'Créer une routine de contribution',
        'sharing.dialog.routine.field.title': 'Titre *',
        'sharing.dialog.routine.field.description': 'Description',
        'sharing.dialog.routine.field.scope_type': 'Type de portée',
        'sharing.dialog.routine.field.scope_value': 'Valeur de portée (rôle / domaine, optionnel)',
        'sharing.dialog.routine.field.start_date': 'Date de début (AAAA-MM-JJ)',
        'sharing.dialog.routine.field.due_date': "Date d'échéance (AAAA-MM-JJ)",
        'sharing.dialog.routine.error.title_required': 'Le titre est obligatoire.',
        'sharing.dialog.community.title': 'Créer une communauté',
        'sharing.dialog.community.field.title': 'Titre de la communauté *',
        'sharing.dialog.community.field.domain_theme': 'Domaine / thème',
        'sharing.dialog.community.field.purpose': 'Objectif',
        'sharing.dialog.community.error.title_required': 'Le titre de la communauté est obligatoire.',
        'sharing.dialog.highlight.title': 'Ajouter un point fort de communauté',
        'sharing.dialog.highlight.field.title': 'Titre du point fort *',
        'sharing.dialog.highlight.field.summary': 'Résumé',
        'sharing.dialog.highlight.field.date': 'Date (AAAA-MM-JJ)',
        'sharing.dialog.highlight.error.title_required': 'Le titre du point fort est obligatoire.',
        'sharing.dialog.feedback.title': 'Soumettre un retour',
        'sharing.dialog.feedback.field.title': 'Titre du retour *',
        'sharing.dialog.feedback.field.description': 'Description',
        'sharing.dialog.feedback.field.category': 'Catégorie',
        'sharing.dialog.feedback.field.linked_item_type': 'Type d’élément lié (optionnel)',
        'sharing.dialog.feedback.field.linked_item_id': "ID d'élément lié (optionnel)",
        'sharing.dialog.feedback.error.title_required': 'Le titre du retour est obligatoire.',
        'sharing.dialog.feedback.error.linked_id_numeric': "L'ID d'élément lié doit être un nombre.",
        'sharing.dialog.feedback.resolution_title': 'Résoudre le retour',
        'sharing.dialog.feedback.field.resolution_notes': 'Notes de résolution',
        'sharing.dialog.feedback.promote_title': 'Proposer une promotion',
        'sharing.dialog.feedback.promote_target': 'Type de promotion : {promotion_type}',
        'sharing.dialog.feedback.field.rationale': 'Justification *',
        'sharing.dialog.feedback.field.reviewer_actor_id': 'ID acteur du relecteur (optionnel)',
        'sharing.dialog.feedback.error.reviewer_numeric': "L'ID acteur du relecteur doit être un nombre.",
        'sharing.dialog.feedback.review_title': 'Examiner la promotion',
        'sharing.dialog.feedback.review_target': 'Type de promotion : {promotion_type}',
        'sharing.dialog.feedback.field.decision': 'Décision',
        'sharing.dialog.feedback.field.review_notes': 'Notes de décision',
        'sharing.dialog.feedback.execution_title': "À l'approbation — charge utile d'exécution",
        'sharing.dialog.feedback.no_payload': 'Aucune charge utile supplémentaire requise pour ce type de promotion.',
        'sharing.dialog.feedback.error.owner_numeric': "L'ID acteur du responsable doit être un nombre.",
        'sharing.dialog.feedback.error.ids_numeric': 'Les IDs de stratégie / domaine / objectif doivent être des nombres.',
        'sharing.dialog.improvement.field.title': "Titre de l'action",
        'sharing.dialog.improvement.field.description': "Description de l'action",
        'sharing.dialog.improvement.field.owner_actor_id': 'ID acteur responsable',
        'sharing.dialog.improvement.field.due_date': "Date d'échéance (AAAA-MM-JJ, optionnel)",
        'sharing.dialog.improvement.closure_title': "Clôturer l'action d'amélioration",
        'sharing.dialog.improvement.field.closure_notes': 'Notes de clôture',
        'sharing.dialog.improvement.field.closure_category': 'Catégorie de clôture',
        'sharing.dialog.candidate.field.title': 'Titre du candidat',
        'sharing.dialog.candidate.field.summary': 'Résumé du candidat',
        'sharing.dialog.candidate.field.strategy_id': 'ID stratégie existante (optionnel)',
        'sharing.dialog.candidate.field.domain_id': 'ID domaine de stratégie lié (optionnel)',
        'sharing.dialog.candidate.field.objective_id': "ID objectif de stratégie lié (optionnel)",
        'sharing.dialog.candidate.field.disposition_rationale': 'Justification initiale optionnelle',
        'sharing.dialog.audit_signal.field.title': "Titre du signal d'audit",
        'sharing.dialog.audit_signal.field.summary': 'Résumé du signal',
        'sharing.dialog.audit_signal.field.owner_actor_id': 'ID acteur responsable (optionnel)',
        'sharing.dialog.audit_disposition.title': "Définir la disposition de l'entrée d'audit",
        'sharing.dialog.audit_disposition.field.disposition': 'Disposition',
        'sharing.dialog.audit_disposition.field.rationale': 'Justification / commentaires',
        'sharing.dialog.audit_disposition.error.required': 'Sélectionnez une valeur de disposition.',
        'sharing.dialog.recognition.title': 'Émettre une reconnaissance',
        'sharing.dialog.recognition.field.actor_id': 'ID acteur à reconnaître *',
        'sharing.dialog.recognition.field.title': 'Titre *',
        'sharing.dialog.recognition.field.reason': 'Raison',
        'sharing.dialog.recognition.field.date': 'Date (AAAA-MM-JJ)',
        'sharing.dialog.recognition.error.actor_required': "L'ID acteur à reconnaître est obligatoire (numérique).",
        'sharing.dialog.recognition.error.title_required': 'Le titre est obligatoire.',
        # strategy_page.py
        'strategy.review.col.date': 'Date',
        'strategy.review.col.actor': 'Acteur',
        'strategy.review.col.action': 'Action',
        'strategy.review.col.status': 'Statut',
        'strategy.review.col.comments': 'Commentaires',
        'strategy.candidate.col.title': 'Titre',
        'strategy.candidate.col.disposition': 'Disposition',
        'strategy.candidate.col.linked_strategy': 'Stratégie liée',
        'strategy.candidate.col.feedback_category': 'Catégorie de retour',
        'strategy.candidate.col.promotion_status': 'Statut de promotion',
        'strategy.candidate.col.reviewed': 'Révisé',
        'strategy.candidate.col.age_days': 'Âge (jours)',
        'strategy.candidate.col.updated': 'Mis à jour',
        'strategy.prompt.objective.title': 'Objectif',
        'strategy.prompt.objective.title_label': "Titre de l'objectif :",
        'strategy.prompt.metric.title': 'Métrique',
        'strategy.prompt.metric.label': 'Nom de la métrique cible :',
        'strategy.prompt.target.title': 'Cible',
        'strategy.prompt.target.label': 'Valeur cible (nombre) :',
        'strategy.prompt.due_date.title': "Date d'échéance",
        'strategy.prompt.due_date.label': "Date d'échéance AAAA-MM-JJ :",
        'strategy.prompt.priority.title': 'Priorité',
        'strategy.prompt.priority.label': 'Priorité (Haute/Moyenne/Basse) :',
        'strategy.prompt.domain.title': 'Domaine prioritaire',
        'strategy.prompt.domain.label': 'Nom du domaine ou du processus :',
        'strategy.prompt.process_link.title': 'Lien de processus (facultatif)',
        'strategy.prompt.process_link.label': "Exemples de noms de processus connus : {sample}\nSaisissez le nom d'un processus à lier :",
        'strategy.prompt.rationale.title': 'Justification',
        'strategy.prompt.rationale.label': 'Pourquoi cette priorité ?',
        'strategy.prompt.roadmap.title': 'Élément de feuille de route',
        'strategy.prompt.roadmap.label': 'Titre du jalon :',
        'strategy.prompt.phase.title': 'Phase',
        'strategy.prompt.phase.label': 'Phase (ex. Phase 1) :',
        'strategy.prompt.description.title': 'Description',
        'strategy.prompt.description.label': 'Description :',
        'strategy.prompt.start.title': 'Début',
        'strategy.prompt.start.label': 'Début prévu AAAA-MM-JJ :',
        'strategy.prompt.end.title': 'Fin',
        'strategy.prompt.end.label': 'Fin prévue AAAA-MM-JJ :',
        'strategy.prompt.dependencies.title': 'Dépendances',
        'strategy.prompt.dependencies.label': 'Notes de dépendance :',
        'strategy.prompt.kpi.title': 'Cible d\'indicateur de performance',
        'strategy.prompt.kpi.label': 'Nom/code de la métrique :',
        'strategy.prompt.cadence.title': 'Cadence',
        'strategy.prompt.cadence.label': 'Cadence (Mensuelle/Trimestrielle) :',
        'strategy.prompt.rationale_value.label': 'Justification :',
        'strategy.prompt.disposition_notes.title': 'Notes de disposition',
        'strategy.prompt.disposition_notes.label': 'Notes facultatives :',
        # strategy_page.py : en-têtes de colonnes des onglets enfants
        'strategy.child.objective.col.title': 'Objectif',
        'strategy.child.objective.col.metric': 'Métrique cible',
        'strategy.child.objective.col.target_value': 'Valeur cible',
        'strategy.child.objective.col.status': 'Statut',
        'strategy.child.domain.col.name': 'Domaine / processus',
        'strategy.child.domain.col.priority': 'Priorité',
        'strategy.child.domain.col.owner': 'Propriétaire',
        'strategy.child.domain.col.status': 'Statut',
        'strategy.child.roadmap.col.phase': 'Phase',
        'strategy.child.roadmap.col.title': 'Jalon',
        'strategy.child.roadmap.col.planned_end': 'Fin prévue',
        'strategy.child.roadmap.col.status': 'Statut',
        'strategy.child.kpi.col.metric': 'Métrique',
        'strategy.child.kpi.col.target_value': 'Valeur cible',
        'strategy.child.kpi.col.cadence': 'Cadence',
        'strategy.child.kpi.col.owner': 'Propriétaire',
        # strategy_page.py : dialogues de formulaire
        'strategy.dialog.objective.title': 'Ajouter un objectif',
        'strategy.dialog.objective.field.title': "Titre de l'objectif",
        'strategy.dialog.objective.field.metric': 'Nom de la métrique cible',
        'strategy.dialog.objective.field.target_value': 'Valeur cible (nombre)',
        'strategy.dialog.objective.field.due_date': "Date d'échéance (AAAA-MM-JJ)",
        'strategy.dialog.objective.field.priority': 'Priorité',
        'strategy.dialog.objective.error.title_required': "Le titre de l'objectif est obligatoire.",
        'strategy.dialog.objective.error.target_numeric': 'La valeur cible doit être numérique.',
        'strategy.dialog.domain.title': 'Ajouter un domaine prioritaire',
        'strategy.dialog.domain.field.name': 'Nom du domaine ou du processus',
        'strategy.dialog.domain.field.process_link': 'Lier à un processus',
        'strategy.dialog.domain.field.rationale': 'Justification',
        'strategy.dialog.domain.field.priority': 'Priorité',
        'strategy.dialog.domain.error.name_required': 'Le nom du domaine ou du processus est obligatoire.',
        'strategy.dialog.roadmap.title': 'Ajouter un élément de feuille de route',
        'strategy.dialog.roadmap.field.title': 'Titre du jalon',
        'strategy.dialog.roadmap.field.phase': 'Phase (ex. Phase 1)',
        'strategy.dialog.roadmap.field.description': 'Description',
        'strategy.dialog.roadmap.field.planned_start': 'Début prévu (AAAA-MM-JJ)',
        'strategy.dialog.roadmap.field.planned_end': 'Fin prévue (AAAA-MM-JJ)',
        'strategy.dialog.roadmap.field.dependencies': 'Notes de dépendance',
        'strategy.dialog.roadmap.error.title_required': 'Le titre du jalon est obligatoire.',
        'strategy.dialog.kpi.title': "Ajouter une cible d'indicateur",
        'strategy.dialog.kpi.field.metric': 'Nom de la métrique',
        'strategy.dialog.kpi.field.target_value': 'Valeur cible (nombre)',
        'strategy.dialog.kpi.field.cadence': 'Cadence',
        'strategy.dialog.kpi.field.rationale': 'Justification',
        'strategy.dialog.kpi.error.metric_required': 'Le nom de la métrique est obligatoire.',
        'strategy.dialog.kpi.error.target_numeric': 'La valeur cible doit être numérique.',
        'strategy.overview.empty_state': "Aucune stratégie KM définie. Créez votre première stratégie pour fixer des objectifs et planifier votre feuille de route.",
        'strategy.empty.overview': "Aucune stratégie KM définie. Créez-en une dans l'onglet Éditeur de stratégie pour commencer.",
        'strategy.empty.objectives': "Aucun objectif défini. Cliquez sur Ajouter pour créer votre premier objectif stratégique.",
        'strategy.empty.domains': "Aucun domaine prioritaire défini. Cliquez sur Ajouter pour identifier les domaines de connaissances prioritaires.",
        'strategy.empty.roadmap': "Aucun jalon dans la feuille de route. Cliquez sur Ajouter pour planifier vos étapes KM.",
        'strategy.empty.kpi': "Aucune cible de KPI définie. Cliquez sur Ajouter pour fixer des objectifs mesurables.",
        'strategy.empty.review': "Aucune décision de revue enregistrée. Les décisions apparaîtront ici lors des revues de stratégie.",
        'strategy.empty.candidates': "Aucune suggestion en attente. Les propositions d'amélioration soumises pour la stratégie apparaîtront ici pour examen.",
        # Stratégie KM v2 — aide au niveau de la page et aide par onglet.
        'strategy.v2.help.close': 'Fermer',
        'strategy.v2.help.page.title': 'À propos de la stratégie KM',
        'strategy.v2.help.page.body': (
            "Cette page vous permet de définir et de gérer la stratégie de gestion des connaissances de l'organisation. "
            "La stratégie est le moteur de plus haut niveau qui aligne les objectifs, les domaines de connaissance, les KPI "
            "et les jalons de la feuille de route avec la mission de l'organisation et les exigences de leadership de l'ISO 30401.\n\n"
            'Sept onglets fonctionnent ensemble :\n\n'
            '- Vue d\'ensemble — Un résumé en lecture seule de la stratégie active (statut, propriétaire, réviseur, dates, '
            'progression des objectifs, nombre de KPI, prochaine revue).\n\n'
            "- Éditeur de stratégie — Créez, modifiez et gérez le cycle de vie des stratégies. Utilisez Nouveau brouillon "
            "pour démarrer une nouvelle version, Enregistrer / Soumettre pour la faire passer en revue, Activer pour la rendre "
            "officielle et Archiver pour retirer les anciennes versions.\n\n"
            '- Objectifs — Objectifs stratégiques spécifiques et mesurables avec des métriques cibles et des valeurs cibles. '
            'Chaque objectif est rattaché à la stratégie active.\n\n'
            "- Domaines prioritaires — Domaines de connaissance (ex. opérations IT, processus RH, conformité) classés par priorité stratégique. "
            "Cela détermine où l'équipe concentre en premier ses efforts de capture et de curation.\n\n"
            "- Feuille de route — Jalons par phase (Phase 1, Phase 2, Phase 3) avec des dates de fin prévues. La feuille de route transforme "
            "la stratégie en un plan d'exécution séquencé.\n\n"
            "- Cibles d'indicateurs de performance — Définitions des KPI avec des valeurs cibles et des cadences de mesure (mensuelle / trimestrielle). "
            "Ces KPI alimentent les tableaux de bord et le dossier Rapports & Preuves.\n\n"
            "- Revue/Décisions — Un journal de toutes les actions formelles de revue effectuées sur la stratégie (revue initiale, contrôles trimestriels, "
            "décisions prises). Fournit la piste d'audit exigée par l'ISO 30401.\n\n"
            "- Suggestions de retours — Suggestions d'amélioration soumises par les utilisateurs pour la stratégie, avec un flux de disposition "
            "(Intégrée / En attente / Rejetée / Remplacée). Ferme la boucle entre l'usage opérationnel et la gouvernance stratégique.\n\n"
            "La stratégie est vivante : elle a un cycle de vie (Brouillon → Soumis → Actif → Archivé), elle est revue selon une cadence définie "
            "et elle est continuellement améliorée grâce aux suggestions de retours."
        ),
        'strategy.v2.help.overview.title': "À propos de la vue d'ensemble",
        'strategy.v2.help.overview.body': (
            "La vue d'ensemble vous donne un aperçu instantané de la stratégie actuellement active.\n\n"
            'Ce que vous voyez :\n'
            '- ID et titre de la stratégie active\n'
            '- Statut (Brouillon / Soumis / Actif / Archivé)\n'
            '- Propriétaire (acteur responsable de la stratégie) et Réviseur (acteur qui la valide)\n'
            "- Date d'effet (quand cette version de la stratégie est devenue active)\n"
            '- Date de prochaine revue (quand elle doit être revue périodiquement)\n'
            "- Résumé des objectifs (terminés / en cours / en retard)\n"
            '- Nombre de cibles KPI\n\n'
            "Si aucune stratégie n'est active, la vue d'ensemble vous orientera vers l'éditeur de stratégie pour en créer une. "
            "Pour effectuer des modifications, passez à l'onglet Éditeur de stratégie."
        ),
        'strategy.v2.help.editor.title': "À propos de l'éditeur de stratégie",
        'strategy.v2.help.editor.body': (
            "L'éditeur de stratégie est l'endroit où vous rédigez et gouvernez les documents de stratégie.\n\n"
            'Cycle de vie :\n'
            '- Brouillon — Modifiable. Utilisez Nouveau brouillon pour créer une nouvelle version.\n'
            '- Soumis — Envoyé au réviseur pour validation. Le réviseur peut Approuver ou Demander des modifications.\n'
            '- Actif — La stratégie actuellement publiée. Une seule stratégie peut être active à la fois.\n'
            "- Archivé — Stratégies retirées, conservées à des fins d'audit.\n\n"
            "Boutons d'action :\n"
            '- Nouveau brouillon — Créer une nouvelle version de stratégie\n'
            '- Enregistrer — Sauvegarder les modifications sans changer le statut\n'
            '- Soumettre — Envoyer le brouillon au réviseur\n'
            '- Demander des modifications — Action du réviseur : renvoyer au propriétaire avec des commentaires\n'
            "- Activer — Action du réviseur : publier la stratégie et remplacer la précédente version active\n"
            "- Archiver — Déplacer une stratégie inactive vers Archivé\n"
            "- Exporter les preuves — Générer un document de preuves formaté de la stratégie pour le dossier Rapports & Preuves\n\n"
            'Champs obligatoires :\n'
            "Titre, Résumé, Propriétaire, Réviseur, Date d'effet, Fréquence de revue, Date de prochaine revue.\n\n"
            'Optionnels :\n'
            "Contexte/Problème (ce à quoi la stratégie répond), Périmètre (ce qu'elle couvre), Notes."
        ),
        'strategy.v2.help.objectives.title': 'À propos des objectifs',
        'strategy.v2.help.objectives.body': (
            "Les objectifs stratégiques sont les résultats mesurables que la stratégie KM s'engage à atteindre. "
            'Chaque objectif doit suivre les principes SMART (Spécifique, Mesurable, Atteignable, Pertinent, Temporellement défini).\n\n'
            'Chaque objectif comporte :\n'
            "- Objectif — L'énoncé du résultat (ex. : « Capturer les 20 processus critiques principaux »)\n"
            "- Métrique cible — Comment la progression est mesurée (ex. : « Processus documentés »)\n"
            '- Valeur cible — La cible numérique (ex. : 20)\n'
            '- Statut — Planifié / En cours / Terminé / Bloqué / Annulé\n\n'
            "Les objectifs sont liés à la stratégie active. Ils apparaissent dans le résumé de la vue d'ensemble (X sur Y terminés) "
            'et alimentent le dossier Rapports & Preuves.\n\n'
            'Conseil : limitez le nombre d\'objectifs (3 à 7) pour rester concentré. Les sous-objectifs ou les listes de tâches peuvent vivre dans votre outil de suivi de projet, pas ici.'
        ),
        'strategy.v2.help.domains.title': 'À propos des domaines prioritaires',
        'strategy.v2.help.domains.body': (
            "Les domaines prioritaires classent les domaines de connaissance de l'organisation par importance stratégique. "
            'Ils déterminent où vont en premier les efforts de capture et de curation.\n\n'
            'Chaque entrée comporte :\n'
            "- Domaine / processus — Le champ de connaissance (ex. : « Opérations IT », « Processus RH », « Documentation de conformité »)\n"
            '- Priorité — Haute / Moyenne / Basse\n'
            '- Propriétaire — L\'acteur responsable du domaine\n'
            '- Statut — Planifié / Actif / Terminé / Reporté\n\n'
            "Pourquoi c'est important :\n"
            "Les organismes du secteur public ont plus de connaissances à capturer que de capacité pour le faire. "
            "Les domaines prioritaires imposent un choix stratégique : « Cette année, nous documenterons les opérations IT et les RH avant la conformité. » "
            "Cette liste alimente directement le backlog de l'assistant de capture et le périmètre de l'audit de connaissances."
        ),
        'strategy.v2.help.roadmap.title': 'À propos de la feuille de route',
        'strategy.v2.help.roadmap.body': (
            "La feuille de route transforme la stratégie en un plan d'exécution séquencé avec des jalons par phase et des dates de fin prévues.\n\n"
            'Chaque jalon comporte :\n'
            '- Phase — Phase 1 (fondation), Phase 2 (expansion), Phase 3 (maturité)\n'
            "- Jalon — Le livrable (ex. : « Mettre en place le comité de gouvernance », « Capturer les processus RH critiques »)\n"
            '- Fin prévue — Date cible de fin\n'
            '- Statut — Planifié / En cours / Terminé / Retardé\n\n'
            "Les phases s'alignent sur les niveaux de maturité de déploiement de l'annexe G du référentiel. "
            'La phase 1 correspond généralement à la maturité Initial → Défini, la phase 2 à Défini → Géré, '
            'la phase 3 à Géré → Optimisé.\n\n'
            "Conseil : gardez les jalons orientés résultats (« taxonomie du référentiel définie ») plutôt qu'orientés activités (« tenir un atelier »)."
        ),
        'strategy.v2.help.kpis.title': "À propos des cibles d'indicateurs de performance",
        'strategy.v2.help.kpis.body': (
            "C'est ici que vous définissez les cibles de KPI qui mesurent si la stratégie réussit.\n\n"
            'Chaque KPI comporte :\n'
            "- Métrique — Le nom de l'indicateur (ex. : « Taux de contribution actif », « Fraîcheur des actifs », « Taux de réussite des recherches », « Temps moyen de récupération »)\n"
            '- Valeur cible — La cible numérique\n'
            '- Cadence — Fréquence de mesure du KPI (mensuelle / trimestrielle)\n'
            "- Propriétaire — L'acteur responsable du KPI\n\n"
            'Ces définitions de KPI sont la source de vérité pour :\n'
            "- Le tableau de bord des KPI (Rapports & Preuves → onglet KPI)\n"
            "- Les métriques de la page Santé du référentiel\n"
            '- Les réunions de gouvernance mensuelles / trimestrielles\n\n'
            "Conseil : utilisez comme point de départ les quatre KPI canoniques de l'annexe F : taux de contribution, fraîcheur, "
            'réussite des recherches, temps de récupération.'
        ),
        'strategy.v2.help.review.title': 'À propos des revues et des décisions',
        'strategy.v2.help.review.body': (
            "Cet onglet enregistre toutes les actions formelles de revue effectuées sur la stratégie, fournissant la piste d'audit exigée par "
            "les clauses de leadership de l'ISO 30401.\n\n"
            'Chaque entrée capture :\n'
            '- Date — Quand la revue ou la décision a eu lieu\n'
            "- Acteur — Qui a enregistré l'entrée\n"
            "- Action — Ce qui a été fait (ex. : « Revue initiale », « Contrôle trimestriel », « Activer », « Archiver »)\n"
            '- Statut — L\'état résultant\n'
            '- Commentaires — Justification ou notes en texte libre\n\n'
            'Quand les entrées sont créées automatiquement :\n'
            "Le système crée une entrée chaque fois qu'une stratégie est activée, archivée ou voit son statut modifié via l'éditeur de stratégie.\n\n"
            'Quand ajouter une entrée manuelle :\n'
            "Après une réunion de revue trimestrielle, après une décision du sponsor, après l'octroi d'une exception — tout ce qui doit être traçable.\n\n"
            "Ce journal est inclus dans la section Stratégie du dossier de preuves."
        ),
        'strategy.v2.help.feedback.title': 'À propos des suggestions de retours',
        'strategy.v2.help.feedback.body': (
            "Les suggestions de retours sont des propositions d'amélioration soumises par les utilisateurs pour la stratégie. "
            "Elles arrivent depuis les champs de commentaires et les formulaires de retour à travers l'application.\n\n"
            'Flux de disposition :\n'
            '- Marquer comme intégrée — La suggestion a été adoptée dans le prochain brouillon de stratégie\n'
            '- Garder en attente — En cours d\'examen ; à revoir au prochain cycle de revue\n'
            "- Rejeter la suggestion — Hors périmètre ou non viable ; consigner la justification\n"
            '- Marquer comme remplacée/obsolète — Une suggestion plus récente ou une nouvelle version de la stratégie la remplace\n\n'
            "Pourquoi c'est important :\n"
            "Fermer la boucle entre l'usage opérationnel et la gouvernance stratégique est la marque d'un système KM mature. "
            "Les auditeurs cherchent la preuve que les retours utilisateurs sont examinés et traités — pas seulement collectés. "
            "Les suggestions suivent le flux de disposition à leur propre rythme ; leur état de disposition ne bloque pas l'activation de la stratégie."
        ),
        # Stratégie KM v2 — chunk 2 : libellés de champ, cartes de vue d'ensemble, statuts.
        'strategy.v2.field.owner': 'Propriétaire',
        'strategy.v2.field.reviewer': 'Réviseur',
        'strategy.v2.field.effective_date': "Date d'entrée en vigueur",
        'strategy.v2.field.next_review_date': 'Date de prochaine revue',
        'strategy.v2.field.review_frequency': 'Fréquence de revue',
        'strategy.v2.btn.edit_strategy': 'Modifier la stratégie',
        'strategy.v2.overview.editing_label': 'Édition de :',
        'strategy.v2.overview.in_n_days': 'dans {n} jours',
        'strategy.v2.overview.overdue_by_n_days': 'en retard de {n} jours',
        'strategy.v2.overview.objectives_card': 'Objectifs',
        'strategy.v2.overview.kpi_targets_card': 'Cibles KPI',
        'strategy.v2.overview.next_review_card': 'Prochaine revue',
        'strategy.v2.overview.completed_format': '{done} / {total} terminés',
        'strategy.v2.overview.in_progress_overdue': '{in_progress} en cours, {overdue} en retard',
        'strategy.v2.overview.kpis_defined': '{count} définis',
        'strategy.v2.actor.unknown': '(inconnu)',
        'strategy.v2.review.status_logged': 'Enregistré',
        'strategy.v2.status.draft': 'Brouillon',
        'strategy.v2.status.submitted': 'Soumis',
        'strategy.v2.status.active': 'Actif',
        'strategy.v2.status.archived': 'Archivé',
        'strategy.v2.status.planned': 'Planifié',
        'strategy.v2.status.in_progress': 'En cours',
        'strategy.v2.status.completed': 'Terminé',
        'strategy.v2.status.blocked': 'Bloqué',
        'strategy.v2.status.cancelled': 'Annulé',
        'strategy.v2.status.delayed': 'En retard',
        'strategy.v2.status.deferred': 'Reporté',
        'strategy.v2.priority.high': 'Élevée',
        'strategy.v2.priority.medium': 'Moyenne',
        'strategy.v2.priority.low': 'Faible',
        'strategy.v2.cadence.monthly': 'Mensuel',
        'strategy.v2.cadence.quarterly': 'Trimestriel',
        'strategy.v2.cadence.weekly': 'Hebdomadaire',
        'strategy.v2.cadence.annual': 'Annuel',
        'strategy.v2.empty.objectives.title': 'Aucun objectif défini',
        'strategy.v2.empty.objectives.body': "Ajoutez des objectifs stratégiques pour suivre les résultats. Cliquez sur « Ajouter » pour créer le premier.",
        'strategy.v2.empty.domains.title': 'Aucun domaine prioritaire',
        'strategy.v2.empty.domains.body': "Classez les domaines de connaissances par importance stratégique pour orienter l'effort de capture. Cliquez sur « Ajouter » pour commencer.",
        'strategy.v2.empty.roadmap.title': 'Aucun jalon dans la feuille de route',
        'strategy.v2.empty.roadmap.body': "Découpez la stratégie en jalons avec des dates cibles. Cliquez sur « Ajouter » pour définir la première phase.",
        'strategy.v2.empty.kpis.title': 'Aucune cible de KPI définie',
        'strategy.v2.empty.kpis.body': "Définissez les KPI qui mesurent la réussite de la stratégie. Utilisez l'Annexe F comme point de départ. Cliquez sur « Ajouter » pour commencer.",
        'strategy.v2.empty.review.title': 'Aucune entrée de revue',
        'strategy.v2.empty.review.body': "Les entrées de revue sont enregistrées automatiquement lors des changements de cycle de vie de la stratégie. Des entrées manuelles peuvent aussi être ajoutées.",
        'strategy.v2.btn.edit_selected': 'Modifier la sélection',
        'strategy.v2.hint.select_to_edit': 'Sélectionnez une ligne à modifier.',
        'strategy.v2.hint.select_candidate': 'Sélectionnez une suggestion pour agir.',
        'strategy.v2.candidate.details.heading_fmt': 'Suggestion #{id}',
        'strategy.v2.candidate.details.rationale_label': 'Justification de la décision',
        'strategy.v2.candidate.details.linked_label': 'Lié à',
        'strategy.v2.candidate.details.reviewed_label': 'Examiné le',
        'strategy.v2.candidate.details.strategy_token': 'stratégie',
        'strategy.v2.candidate.details.objective_token': 'objectif',
        'strategy.v2.candidate.details.domain_token': 'domaine',
        'governance.raci.dialog.roles_section': 'Attribution des rôles',
        # my_work_page.py
        'my_work.reason.save_bookmark': 'Enregistrer cet élément dans les favoris.',
        'my_work.reason.remove_bookmark': 'Supprimer le favori enregistré.',
        'my_work.reason.read_only_unavailable': "L'accès en lecture seule n'est pas disponible pour cette ligne.",
        'my_work.reason.process_unavailable_fmt': "Le processus n°{id} n'est plus disponible.",
        'my_work.reason.asset_unavailable_fmt': "L'actif n°{id} n'est plus disponible.",
        'my_work.reason.no_workflow_action': "Aucune action de flux pour cette ligne.",
        'my_work.reason.search_no_open': "La ligne de recherche n'a pas d'action d'ouverture.",
        'my_work.reason.read_only': 'Accès en lecture seule.',
        'my_work.reason.submit_draft': 'Soumettre le brouillon au flux de validation.',
        'my_work.reason.approve_publish': "Approuver et publier l'élément validé.",
        'my_work.reason.open_feedback': 'Ouvrir le dernier retour de revue.',
        'my_work.reason.no_feedback': 'Aucun retour en attente.',
        'my_work.reason.search_informational': "L'entrée d'historique de recherche est informative.",
        'my_work.reason.summary_informational': 'La ligne de résumé est informative.',
        'my_work.reason.action_unavailable': 'Action indisponible.',
        'my_work.reason.select_item': 'Sélectionnez un élément pour continuer.',
        'my_work.restricted.process_prefix_fmt': '[Accès refusé] processus n°{id}',
        'my_work.restricted.asset_prefix_fmt': '[Accès refusé] actif n°{id}',
        'my_work.type.process': 'Processus',
        'my_work.type.adr': 'Fiche de décision',
        'my_work.type.ka': 'Article de connaissance',
        'my_work.type.summary': 'Résumé',
        'my_work.type.search': 'Recherche',
        'my_work.selected_fmt': '{type} n°{id} sélectionné',
        # process_wizard_section.py
        'wizard.process.title': 'Assistant processus',
        'wizard.step.1': '1) Bases',
        'wizard.step.2': '2) Gouvernance',
        'wizard.step.3': '3) Tâches',
        'wizard.step.4': '4) Contrôles qualité',
        'wizard.step.5': '5) Revue et confirmation',
        'wizard.field.name': 'Nom du processus *',
        'wizard.field.description': 'Description/but *',
        'wizard.field.category': 'Catégorie du processus',
        'wizard.task.col.employee': 'Employé',
        'wizard.task.col.category': 'Catégorie',
        'wizard.task.col.subtype': 'Sous-type',
        'wizard.task.col.classification': 'Classification',
        'wizard.task.col.group': 'Groupe',
        'wizard.task.col.label': 'Libellé',
        'wizard.btn.add_task': 'Ajouter une tâche',
        'wizard.btn.edit_task': 'Modifier la tâche',
        'wizard.btn.remove': 'Supprimer',
        'wizard.btn.move_up': 'Monter',
        'wizard.btn.move_down': 'Descendre',
        'wizard.btn.add_skeleton': 'Ajouter un squelette Début/Fin',
        'wizard.btn.auto_number': 'Numéroter les étapes automatiquement',
        'wizard.quality.tasks_count_fmt': 'Nombre de tâches : {count}',
        'wizard.quality.start_present.yes': 'Événement de début présent : Oui',
        'wizard.quality.start_present.no': 'Événement de début présent : Non (avertissement)',
        'wizard.quality.end_present.yes': 'Événement de fin présent : Oui',
        'wizard.quality.end_present.no': 'Événement de fin présent : Non (avertissement)',
        'wizard.quality.handoffs_fmt': 'Transferts prédits : {count}',
        'wizard.summary.name_fmt': 'Nom : {name}',
        'wizard.summary.description_fmt': 'Description : {description}',
        'wizard.summary.classification_fmt': 'Classification / accès : {classification} / {access_group}',
        'wizard.summary.owner_fmt': 'Propriétaire / validateur : {owner} / {validator}',
        'wizard.summary.institution_fmt': 'Institution / département : {institution} / {department}',
        'wizard.summary.effective_fmt': "Entrée en vigueur / revue : {effective} / tous les {freq} mois",
        'wizard.summary.next_review_fmt': 'Date de prochaine revue : {next_review}',
        'wizard.summary.tasks_count_fmt': 'Nombre de tâches : {count}',
        'wizard.summary.start_end_fmt': 'Début/Fin présents : {start}/{end}',
        'wizard.summary.handoffs_fmt': 'Nombre de transferts : {count}',
        'wizard.error.name_required': 'Le nom du processus est requis.',
        'wizard.error.description_required': 'La description/le but est requis.',
        'wizard.error.view_only': "Lecture seule. Demandez à l'Admin un accès en modification.",
        'wizard.error.canceled': 'Assistant annulé. Aucune donnée enregistrée.',
        'wizard.error.view_only_short': "Lecture seule. Demandez à l'Admin pour modifier.",
        'wizard.error.access_group_required': "Un groupe d'accès est requis pour Confidentiel/Restreint.",
        'wizard.submit.access_group_required': "Un groupe d'accès est requis pour Confidentiel/Restreint.",
        'wizard.submit.prereq_missing_fmt': 'Prérequis de publication : manquant {fields}',
        'wizard.submit.requires_role': 'Nécessite le rôle Éditeur/Admin et le statut Brouillon.',
        'wizard.submit.allowed': "Autorisé : contrôles de soumission de l'assistant réussis.",
        'wizard.status.under_review_locked': 'En validation — verrouillé',
        # Page Processus v2 — popups d'aide (PARTIE 1, 11, 12)
        'process.help.icon': '?',
        'process.help.dialog_title': 'Aide',
        'process.help.close': 'Fermer',
        'process.help.owner.title': 'Responsable',
        'process.help.owner.body': "La personne chargée de maintenir ce processus à jour. Elle peut modifier les brouillons et répondre aux demandes de revue.",
        'process.help.validator.title': 'Validateur',
        'process.help.validator.body': "La personne qui revoit et approuve ce processus avant publication. Différent du responsable — le validateur fournit une vérification indépendante.",
        'process.help.effective_date.title': "Date d'entrée en vigueur",
        'process.help.effective_date.body': "Date à laquelle le processus devient officiellement actif. Avant cette date, c'est un brouillon. Après, c'est la référence officielle.",
        'process.help.review_frequency.title': 'Fréquence de revue',
        'process.help.review_frequency.body': "Fréquence (en mois) à laquelle ce processus doit être revu pour rester exact. Au-delà, il apparaît dans « Revues en retard » du validateur.",
        'process.help.classification.title': 'Classification',
        'process.help.classification.body': "Niveau de sensibilité : Public (tous), Interne (personnel), Confidentiel (groupes spécifiques), Restreint (sensibilité maximale).",
        'process.help.access_group.title': "Groupe d'accès",
        'process.help.access_group.body': "Groupe défini dont les membres peuvent voir ce processus. Obligatoire pour les classifications Confidentiel et Restreint.",
        'process.help.task.employee.title': 'Employé de l\'étape',
        'process.help.task.employee.body': "Personne chargée d'exécuter cette tâche dans le processus.",
        'process.help.task.category.title': 'Catégorie de l\'étape',
        'process.help.task.category.body': "Type d'activité : Activité (manuelle), Système (automatisée), Décision (branchement), etc.",
        'process.help.task.subtype.title': 'Sous-type de l\'étape',
        'process.help.task.subtype.body': 'Indique si cette tâche est exécutée manuellement ou par un système.',
        'process.help.task.classification.title': "Classification de l'étape",
        'process.help.task.classification.body': "Sensibilité du travail effectué dans cette tâche — hérite généralement du processus.",
        'process.help.lifecycle.title': 'Cycle de vie du processus',
        'process.help.lifecycle.body': (
            'Un processus passe par quatre états :\n\n'
            "1. Brouillon — L'auteur crée ou modifie. Modifiable par le responsable uniquement.\n\n"
            "2. En validation — L'auteur a soumis pour validation. Le validateur doit approuver ou demander des modifications. Non modifiable.\n\n"
            "3. Publié — Officiellement actif. Peut être référencé et utilisé. Non modifiable directement — créez une nouvelle version pour modifier.\n\n"
            '4. Retiré — Archivé pour audit. Lecture seule. N’est plus la référence active.\n\n'
            "Revues périodiques : les éléments publiés doivent être revus tous les X mois (défini par la fréquence de revue). Les revues en retard apparaissent dans « Mes tâches » du validateur."
        ),
        # Processus v2 — Indicateur de cycle de vie (PARTIE 2)
        'process.v2.lifecycle.draft': 'Brouillon',
        'process.v2.lifecycle.under_review': 'En validation',
        'process.v2.lifecycle.published': 'Publié',
        'process.v2.lifecycle.retired': 'Retiré',
        'process.v2.lifecycle.title': 'Cycle de vie',
        # Processus v2 — Bannière prochaine étape (PARTIE 3)
        'process.v2.next_step.draft': "Et après ? Ajoutez des tâches ci-dessous, complétez les champs requis, puis cliquez sur « Soumettre à validation ».",
        'process.v2.next_step.under_review': "Ce processus attend la validation de {validator}. Vous ne pouvez pas le modifier pendant la revue.",
        'process.v2.next_step.under_review_no_validator': "Ce processus attend une validation. Vous ne pouvez pas le modifier pendant la revue.",
        'process.v2.next_step.published': "Ce processus est officiellement actif. Pour le modifier, cliquez sur « Créer une nouvelle version » afin de démarrer un brouillon.",
        'process.v2.next_step.retired': "Ce processus est archivé. Il ne peut pas être modifié mais reste conservé pour audit.",
        'process.v2.next_step.superseded': 'Cette version a été remplacée par une plus récente.',
        # Processus v2 — Sous-en-têtes de section (PARTIE 4)
        'process.v2.section.ownership': 'Responsabilité',
        'process.v2.section.schedule': 'Calendrier',
        'process.v2.section.visibility': 'Visibilité',
        'process.v2.section.process_steps': 'Étapes du processus',
        'process.v2.section.process_steps_subtitle': "Chaque étape est une action du processus. Les étapes s'enchaînent de haut en bas.",
        # Processus v2 — Concepteur / liste (PARTIE 5)
        'process.v2.filter.show_label': 'Afficher :',
        'process.v2.filter.option.all': 'Tous',
        'process.v2.filter.option.draft': 'Brouillon uniquement',
        'process.v2.filter.option.under_review': 'En validation uniquement',
        'process.v2.filter.option.published': 'Publié uniquement',
        'process.v2.filter.option.retired': 'Retiré uniquement',
        'process.v2.empty.no_results': 'Aucun processus ne correspond aux filtres. Essayez d\'effacer la recherche ou de changer le filtre de statut.',
        # Processus v2 — Tâches vides (PARTIE 6)
        'process.v2.empty.no_tasks': "Aucune tâche définie. Cliquez sur « Ajouter une tâche » pour définir la première étape de ce processus.",
        # Processus v2 — Explication (PARTIE 8)
        'process.v2.explain.heading': 'Pourquoi ces boutons sont désactivés :',
        'process.v2.explain.editable.cannot_under_review': "Modification impossible : le processus est actuellement en validation par {validator}.",
        'process.v2.explain.editable.cannot_published': 'Modification impossible : le processus est Publié. Cliquez sur Créer une nouvelle version pour démarrer un brouillon.',
        'process.v2.explain.editable.cannot_retired': 'Modification impossible : le processus a été Retiré.',
        'process.v2.explain.editable.cannot_role': "Modification impossible : votre rôle actuel ne le permet pas.",
        'process.v2.explain.editable.cannot_view': "Vous n’avez pas l’autorisation de modifier ce processus. Demandez l'accès pour voir le contenu.",
        'process.v2.explain.editable.ok': 'Vous pouvez modifier ce processus.',
        'process.v2.explain.publish.cannot_status': "Publication impossible : le validateur n'a pas encore approuvé.",
        'process.v2.explain.publish.cannot_role': 'Publication impossible : votre rôle n\'est pas Validateur ni Administrateur.',
        'process.v2.explain.publish.cannot_fields': 'Publication impossible : champs requis manquants : {fields}.',
        'process.v2.explain.publish.ok': 'Ce processus est prêt à être publié.',
        # Processus v2 — Élément restreint (PARTIE 10)
        'process.v2.restricted.title': 'Accès requis',
        'process.v2.restricted.body': "Vous devez être membre du groupe d'accès {group} pour voir son contenu.",
        'process.v2.restricted.body_no_group': "Demandez l'accès à votre administrateur pour voir son contenu.",
        'process.v2.restricted.request_button': "Demander l'accès",
        # Processus v2 — Libellés de groupes d'actions (PARTIE 9)
        'process.v2.actions.editor_label': 'Actions Éditeur',
        'process.v2.actions.reviewer_label': 'Actions Validateur',
        'process.v2.actions.admin_label': 'Actions Administrateur',
        # Processus v2 — Carte d'info Historique de gouvernance (PARTIE 7)
        'process.v2.timeline.info_card.status': 'Statut',
        'process.v2.timeline.info_card.owner': 'Responsable',
        'process.v2.timeline.info_card.validator': 'Validateur',
        'process.v2.timeline.info_card.last_updated': 'Dernière mise à jour',
        'process.v2.timeline.info_card.next_review': 'Prochaine revue',
        'process.v2.timeline.info_card.no_owner': '— sans responsable —',
        'process.v2.timeline.info_card.no_validator': '— sans validateur —',
        'process.v2.timeline.info_card.no_date': '—',
        'process.v2.timeline.info_card.review_in_days': 'dans {days} jours',
        'process.v2.timeline.info_card.review_overdue': 'en retard de {days} jours',
        'process.v2.timeline.info_card.review_today': "aujourd'hui",
        # ── Actifs de connaissance v2 (PARTIES 1-14) ─────────────────────
        # Indicateur de cycle de vie + aide (PARTIE 3)
        'knowledge_assets.v2.lifecycle.title': 'Cycle de vie',
        'knowledge_assets.v2.lifecycle.draft': 'Brouillon',
        'knowledge_assets.v2.lifecycle.under_review': 'En validation',
        'knowledge_assets.v2.lifecycle.published': 'Publié',
        'knowledge_assets.v2.lifecycle.retired': 'Retiré',
        'knowledge_assets.v2.lifecycle.help_title': "Cycle de vie d'un actif",
        'knowledge_assets.v2.lifecycle.help_body': (
            "Les actifs de connaissance passent par quatre états :\n\n"
            "1. Brouillon — L'auteur crée ou modifie. Modifiable par le propriétaire uniquement.\n\n"
            "2. En validation — Soumis pour validation. Le validateur doit approuver ou demander des modifications. Non modifiable.\n\n"
            "3. Publié — Officiellement actif. Lecture seule — créez une nouvelle version pour le modifier.\n\n"
            "4. Retiré — Archivé pour audit. Lecture seule."
        ),
        # Bannière « Étape suivante » (PARTIE 4)
        'knowledge_assets.v2.next_step.draft': "Renseignez les champs requis, puis cliquez sur « Soumettre pour revue » lorsque vous êtes prêt.",
        'knowledge_assets.v2.next_step.under_review': "En attente de validation par {validator}. Vous ne pouvez pas modifier pendant la revue.",
        'knowledge_assets.v2.next_step.under_review_no_validator': "En attente de validation. Vous ne pouvez pas modifier pendant la revue.",
        'knowledge_assets.v2.next_step.published': "Cet actif est officiellement actif. Cliquez sur « Créer une nouvelle version » pour le modifier.",
        'knowledge_assets.v2.next_step.retired': "Cet actif est archivé pour audit. Lecture seule.",
        # Aide sur les types d'actifs (PARTIE 2)
        'knowledge_assets.v2.types.help_title': "Types d'actifs expliqués",
        'knowledge_assets.v2.types.help_body': (
            "📖  Article de connaissance (KA) — Articles d'information générale.\n"
            "     Idéal pour : tutoriels, références, guides de dépannage.\n\n"
            "🎯  Fiche de décision (ADR) — Documente un choix important et son raisonnement.\n"
            "     Idéal pour : décisions d'architecture, changements de politique, choix de fournisseurs.\n\n"
            "📋  Procédure standard (SOP) — Instructions pas à pas.\n"
            "     Idéal pour : tâches courantes, procédures de conformité.\n\n"
            "❓  FAQ — Questions et réponses courantes.\n"
            "     Idéal pour : trouver rapidement les réponses aux questions récurrentes.\n\n"
            "✅  Liste de contrôle — Listes de vérification ou de conformité.\n"
            "     Idéal pour : contrôles avant lancement, préparation d'audit, intégration.\n\n"
            "💡  Retour d'expérience (AAR) — Enseignements après action.\n"
            "     Idéal pour : retours post-incident, rétrospectives de projet."
        ),
        # Onglets du panneau de détails (PARTIE 5)
        'knowledge_assets.v2.tab.content': 'Contenu',
        'knowledge_assets.v2.tab.metadata': 'Métadonnées',
        'knowledge_assets.v2.tab.governance': 'Gouvernance',
        'knowledge_assets.v2.tab.history': 'Historique',
        'knowledge_assets.v2.tab.feedback': 'Retours',
        # Liste de prérequis consolidée (PARTIE 6)
        'knowledge_assets.v2.prereq.heading': 'Pour publier cet actif, il vous faut :',
        'knowledge_assets.v2.prereq.ready': 'Prérequis de publication satisfaits. Vous pouvez publier cet actif.',
        'knowledge_assets.v2.prereq.owner_ok': 'Propriétaire défini ({name})',
        'knowledge_assets.v2.prereq.validator_ok': 'Validateur défini ({name})',
        'knowledge_assets.v2.prereq.effective_date_ok': "Date d'effet définie ({date})",
        'knowledge_assets.v2.prereq.owner_missing': 'Propriétaire — cliquez ici pour définir',
        'knowledge_assets.v2.prereq.validator_missing': 'Validateur — cliquez ici pour définir',
        'knowledge_assets.v2.prereq.effective_date_missing': "Date d'effet — cliquez ici pour définir",
        # Aide sur les champs de contenu par type (PARTIE 7)
        'knowledge_assets.v2.help.sop.purpose.title': 'Objet',
        'knowledge_assets.v2.help.sop.purpose.body': "Pourquoi cette procédure existe et ce qu'elle accomplit.",
        'knowledge_assets.v2.help.sop.scope.title': 'Périmètre',
        'knowledge_assets.v2.help.sop.scope.body': "Ce que cette procédure couvre et ne couvre pas. À qui elle s'adresse.",
        'knowledge_assets.v2.help.sop.responsibilities.title': 'Responsabilités',
        'knowledge_assets.v2.help.sop.responsibilities.body': "Qui est responsable de chaque étape.",
        'knowledge_assets.v2.help.sop.procedure_steps.title': 'Étapes de la procédure',
        'knowledge_assets.v2.help.sop.procedure_steps.body': 'Les étapes numérotées et séquentielles. Soyez précis et concret.',
        'knowledge_assets.v2.help.sop.references.title': 'Références',
        'knowledge_assets.v2.help.sop.references.body': 'Documents, réglementations ou ressources connexes.',
        'knowledge_assets.v2.help.adr.context.title': 'Contexte',
        'knowledge_assets.v2.help.adr.context.body': 'La situation qui a nécessité une décision. Informations de contexte.',
        'knowledge_assets.v2.help.adr.decision.title': 'Décision',
        'knowledge_assets.v2.help.adr.decision.body': 'Le choix qui a été fait (en langage clair et déclaratif).',
        'knowledge_assets.v2.help.adr.rationale.title': 'Justification',
        'knowledge_assets.v2.help.adr.rationale.body': 'Pourquoi cette option a été retenue plutôt que les alternatives.',
        'knowledge_assets.v2.help.adr.options.title': 'Options envisagées',
        'knowledge_assets.v2.help.adr.options.body': "Les autres options évaluées et pourquoi elles n'ont pas été retenues.",
        'knowledge_assets.v2.help.adr.consequences.title': 'Conséquences',
        'knowledge_assets.v2.help.adr.consequences.body': 'Implications de cette décision — positives et négatives.',
        'knowledge_assets.v2.help.ka.problem.title': 'Problème',
        'knowledge_assets.v2.help.ka.problem.body': 'Quel problème ou question cet article aborde-t-il ?',
        'knowledge_assets.v2.help.ka.symptoms.title': 'Symptômes',
        'knowledge_assets.v2.help.ka.symptoms.body': "Que vit l'utilisateur qui l'amène ici ?",
        'knowledge_assets.v2.help.ka.environment.title': 'Environnement',
        'knowledge_assets.v2.help.ka.environment.body': 'Quel contexte ou système est concerné ?',
        'knowledge_assets.v2.help.ka.root_cause.title': 'Cause racine',
        'knowledge_assets.v2.help.ka.root_cause.body': 'La cause sous-jacente du problème.',
        'knowledge_assets.v2.help.ka.resolution.title': 'Étapes de résolution',
        'knowledge_assets.v2.help.ka.resolution.body': 'La solution concrète, étape par étape.',
        'knowledge_assets.v2.help.ka.verification.title': 'Vérification',
        'knowledge_assets.v2.help.ka.verification.body': 'Comment confirmer que le problème est résolu.',
        'knowledge_assets.v2.help.faq.question.title': 'Question',
        'knowledge_assets.v2.help.faq.question.body': "La question telle qu'un utilisateur la poserait.",
        'knowledge_assets.v2.help.faq.answer.title': 'Réponse',
        'knowledge_assets.v2.help.faq.answer.body': 'Réponse claire et concise.',
        'knowledge_assets.v2.help.checklist.items.title': 'Éléments de la liste',
        'knowledge_assets.v2.help.checklist.items.body': "Liste des éléments à vérifier, dans l'ordre. Chaque élément est un seul contrôle.",
        'knowledge_assets.v2.help.aar.event.title': "Description de l'événement",
        'knowledge_assets.v2.help.aar.event.body': "Quel événement ou projet est revu.",
        'knowledge_assets.v2.help.aar.planned.title': 'Ce qui était prévu',
        'knowledge_assets.v2.help.aar.planned.body': "Le plan ou l'attente initiale.",
        'knowledge_assets.v2.help.aar.happened.title': "Ce qui s'est passé",
        'knowledge_assets.v2.help.aar.happened.body': "Ce qui s'est réellement produit, de façon factuelle.",
        'knowledge_assets.v2.help.aar.lessons.title': 'Leçons apprises',
        'knowledge_assets.v2.help.aar.lessons.body': "Principaux enseignements tirés de l'expérience.",
        'knowledge_assets.v2.help.aar.recommendations.title': 'Recommandations',
        'knowledge_assets.v2.help.aar.recommendations.body': "Actions concrètes à mettre en œuvre.",
        'knowledge_assets.v2.help.linked_process.title': 'Processus lié',
        'knowledge_assets.v2.help.linked_process.body': "Processus liés — un actif peut référencer le processus qu'il appuie, par exemple une procédure de sauvegarde quotidienne liée au workflow de sauvegarde.",
        # Dialogue de création (PARTIE 8)
        'knowledge_assets.v2.create.dialog_title': 'Nouvel actif',
        'knowledge_assets.v2.create.heading': 'Comment souhaitez-vous créer cet actif ?',
        'knowledge_assets.v2.create.quick_title': 'Création rapide',
        'knowledge_assets.v2.create.quick_subtitle': '(pour les utilisateurs expérimentés)',
        'knowledge_assets.v2.create.quick_body': "Choisissez un type et remplissez les champs directement.",
        'knowledge_assets.v2.create.wizard_title': 'Assistant guidé',
        'knowledge_assets.v2.create.wizard_subtitle': '(recommandé pour les premiers utilisateurs)',
        'knowledge_assets.v2.create.wizard_body': "L'assistant vous guide champ par champ avec exemples et explications.",
        'knowledge_assets.v2.create.cancel': 'Annuler',
        'knowledge_assets.v2.create.use_wizard_link': "Utiliser l'assistant guidé",
        # Préréglages de filtres + filtres en pastilles (PARTIES 9, 12)
        'knowledge_assets.v2.preset.all': 'Tous les actifs',
        'knowledge_assets.v2.preset.my_drafts': 'Mes brouillons',
        'knowledge_assets.v2.preset.published': 'Publiés uniquement',
        'knowledge_assets.v2.preset.needs_review': 'À valider',
        'knowledge_assets.v2.preset.overdue': 'Revue en retard',
        'knowledge_assets.v2.chip.all': 'Tous',
        'knowledge_assets.v2.chip.count': '{label} ({count})',
        'knowledge_assets.v2.advanced_filters.label': '{chev} Filtres avancés',
        'knowledge_assets.v2.advanced_filters.with_count': '{chev} Filtres avancés ({n})',
        # Élément restreint (PARTIE 10)
        'knowledge_assets.v2.restricted.title': 'Accès requis',
        'knowledge_assets.v2.restricted.body': "Les membres du groupe d'accès {group} peuvent voir son contenu.",
        'knowledge_assets.v2.restricted.body_no_group': "Demandez l'accès à votre administrateur pour voir son contenu.",
        'knowledge_assets.v2.restricted.request_button': "Demander l'accès",
        # Indicateur de processus lié (PARTIE 11)
        'knowledge_assets.v2.linked_process.row': '🔗 P{id}',
        'knowledge_assets.v2.linked_process.label': '🔗 Lié à : {name}',
        'knowledge_assets.v2.linked_process.none': 'Aucun processus lié.',
        'knowledge_assets.v2.linked_process.open': 'Ouvrir le processus',
        # Libellés de groupe d'actions (PARTIE 13)
        'knowledge_assets.v2.actions.editor_label': 'Actions Éditeur',
        'knowledge_assets.v2.actions.reviewer_label': 'Actions Validateur',
        'knowledge_assets.v2.actions.lifecycle_label': 'Actions cycle de vie',
        'knowledge_assets.v2.actions.request_changes': 'Demander des modifications',
        'knowledge_assets.v2.actions.request_changes_prompt': "Décrivez les modifications que l'auteur doit apporter :",
        # Retours (PARTIE 14)
        'knowledge_assets.v2.feedback.heading': 'Cet article vous a-t-il été utile ?',
        'knowledge_assets.v2.feedback.helpful': '👍 Oui',
        'knowledge_assets.v2.feedback.not_helpful': '👎 Non',
        'knowledge_assets.v2.feedback.comment_label': 'Dites-nous pourquoi (facultatif) :',
        'knowledge_assets.v2.feedback.submit': 'Envoyer',
        'knowledge_assets.v2.feedback.toast': 'Merci pour votre retour !',
        'knowledge_assets.v2.feedback.summary': '👍 {helpful}   👎 {not_helpful}',
        # Liste / colonnes (PARTIE 1)
        'knowledge_assets.v2.col.type': 'Type',
        'knowledge_assets.v2.col.title': 'Titre',
        'knowledge_assets.v2.col.status': 'Statut',
        'knowledge_assets.v2.col.version': 'Version',
        'knowledge_assets.v2.col.updated': 'Mis à jour',
        'knowledge_assets.v2.row.restricted_title': 'Accès requis',
        'knowledge_assets.v2.row.no_updated': '—',
        'knowledge_assets.v2.icon.help': '?',
        'knowledge_assets.v2.title_help_tooltip': 'Cliquez pour découvrir chaque type d’actif.',
        # ── Wizard v2 (améliorations Capture & Process Wizard) ────────────────
        'wizard.v2.progress_caption': 'Étape {current} sur {total} — {pct} % terminé',
        'wizard.v2.required_note': 'Les champs marqués d’un * sont obligatoires',
        'wizard.v2.help.dialog_title': 'Aide',
        'wizard.v2.tooltip.save_draft': 'Enregistrer le brouillon et fermer. Vous pourrez le reprendre depuis Mes tâches.',
        'wizard.v2.tooltip.save_submit': 'Enregistrer et soumettre pour révision. Les éditeurs ne pourront plus modifier pendant la revue.',
        'wizard.v2.tooltip.cancel': 'Abandonner toutes les modifications et fermer l’assistant.',
        'wizard.v2.tooltip.back': 'Revenir à l’étape précédente.',
        'wizard.v2.tooltip.next': 'Passer à l’étape suivante.',
        'wizard.v2.tooltip.next_disabled': 'Remplissez les champs obligatoires pour continuer.',
        'wizard.v2.tooltip.next_last_step': 'Vous êtes à la dernière étape. Utilisez Enregistrer & soumettre.',
        'wizard.v2.capture.intro.line1': 'Cet assistant vous aide à créer un actif de connaissance en 6 étapes.',
        'wizard.v2.capture.intro.line2': '⏱ Temps estimé : 5 à 10 minutes',
        'wizard.v2.capture.intro.line3': '💾 Vous pouvez enregistrer un brouillon et le terminer plus tard.',
        'wizard.v2.process.intro.line1': 'Cet assistant vous aide à définir un processus métier en 5 étapes.',
        'wizard.v2.process.intro.line2': '⏱ Temps estimé : 10 à 15 minutes',
        'wizard.v2.process.intro.line3': '💾 Vous pouvez enregistrer un brouillon et le terminer plus tard.',
        'wizard.v2.capture.type.best_for_fmt': 'Idéal pour : {examples}',
        'wizard.v2.capture.type.KA.name': 'Article de connaissance',
        'wizard.v2.capture.type.KA.desc': 'Contenu informationnel général qui couvre un sujet en profondeur.',
        'wizard.v2.capture.type.KA.best_for': 'tutoriels, références, guides de dépannage',
        'wizard.v2.capture.type.ADR.name': 'Décision (ADR)',
        'wizard.v2.capture.type.ADR.desc': 'Capture un choix important et le raisonnement qui le sous-tend.',
        'wizard.v2.capture.type.ADR.best_for': 'décisions d’architecture, choix de fournisseur, changements de politique',
        'wizard.v2.capture.type.SOP.name': 'Procédure standard (SOP)',
        'wizard.v2.capture.type.SOP.desc': 'Instructions étape par étape pour les tâches récurrentes.',
        'wizard.v2.capture.type.SOP.best_for': 'procédures opérationnelles, flux de conformité',
        'wizard.v2.capture.type.FAQ.name': 'FAQ — Question fréquente',
        'wizard.v2.capture.type.FAQ.desc': 'Question courante avec sa réponse.',
        'wizard.v2.capture.type.FAQ.best_for': 'réponses rapides aux questions récurrentes',
        'wizard.v2.capture.type.CHECKLIST.name': 'Liste de vérification',
        'wizard.v2.capture.type.CHECKLIST.desc': 'Liste de vérification ou de conformité d’éléments à confirmer.',
        'wizard.v2.capture.type.CHECKLIST.best_for': 'contrôles préalables, préparation d’audit',
        'wizard.v2.capture.type.AAR.name': 'Leçons apprises (revue post-action)',
        'wizard.v2.capture.type.AAR.desc': 'Apprentissages capturés après un événement ou un projet.',
        'wizard.v2.capture.type.AAR.best_for': 'analyses post-incident, rétrospectives de projet',
        'wizard.v2.help.capture.title': "Titre clair et descriptif qui résume l’actif (évitez les noms génériques comme « Nouvel article »)",
        'wizard.v2.help.capture.classification': 'Sensibilité de l’information. Public (tous), Interne (personnel), Confidentiel (groupes spécifiques), Restreint (sécurité maximale)',
        'wizard.v2.help.capture.owner': 'La personne responsable de maintenir cet actif exact et à jour',
        'wizard.v2.help.capture.validator': 'La personne qui doit approuver avant publication. Différente du propriétaire.',
        'wizard.v2.help.process.name': "Un nom clair et orienté action (ex. : « Intégration des employés », pas « Nouveau processus 1 »)",
        'wizard.v2.help.process.description': 'Ce que ce processus accomplit et pourquoi il existe. 2 à 3 phrases suffisent généralement.',
        'wizard.v2.help.process.category': 'Domaine fonctionnel. Exemples : RH, Finance, IT, Opérations, Conformité.',
        'wizard.v2.process.field.name': 'Nom du processus',
        'wizard.v2.process.field.description': 'Description / objet',
        'wizard.v2.review.intro': 'Vérifiez vos saisies ci-dessous. Cliquez sur Précédent pour modifier une étape.',
        'wizard.v2.review.yes': 'Oui',
        'wizard.v2.review.no': 'Non',
        'wizard.v2.review.section.basics': 'Bases',
        'wizard.v2.review.section.classification': 'Classification et accès',
        'wizard.v2.review.section.context': 'Contexte associé',
        'wizard.v2.review.section.governance': 'Gouvernance',
        'wizard.v2.review.field.type': 'Type',
        'wizard.v2.review.field.title': 'Titre',
        'wizard.v2.review.field.classification': 'Classification',
        'wizard.v2.review.field.access_group': 'Groupe d’accès',
        'wizard.v2.review.field.tags': 'Étiquettes',
        'wizard.v2.review.field.linked_process': 'Processus lié',
        'wizard.v2.review.field.owner': 'Propriétaire',
        'wizard.v2.review.field.validator': 'Validateur',
        'wizard.v2.review.field.effective_date': 'Date d’effet',
        'wizard.v2.review.field.review_freq': 'Fréquence de revue (mois)',
        'wizard.v2.review.field.next_review': 'Prochaine revue',
        'wizard.v2.review.missing_fmt': '⚠ Prérequis de publication manquants : {fields}',
        'wizard.v2.review.missing_none': '✓ Tous les prérequis de publication sont remplis',
        'wizard.v2.review.submit_eligibility_fmt': 'Soumettre pour revue : {state} — {reason}',
        'wizard.v2.review.btn.save_draft': 'Enregistrer comme brouillon',
        'wizard.v2.review.btn.submit': 'Soumettre pour revue',
        'wizard.v2.process.review.section.basics': 'Bases',
        'wizard.v2.process.review.section.classification': 'Classification et accès',
        'wizard.v2.process.review.section.governance': 'Gouvernance',
        'wizard.v2.process.review.section.tasks': 'Tâches et qualité',
        'wizard.v2.process.review.field.name': 'Nom',
        'wizard.v2.process.review.field.description': 'Description',
        'wizard.v2.process.review.field.category': 'Catégorie',
        'wizard.v2.process.review.field.classification': 'Classification',
        'wizard.v2.process.review.field.access_group': 'Groupe d’accès',
        'wizard.v2.process.review.field.owner': 'Propriétaire',
        'wizard.v2.process.review.field.validator': 'Validateur',
        'wizard.v2.process.review.field.institution': 'Institution',
        'wizard.v2.process.review.field.department': 'Département',
        'wizard.v2.process.review.field.effective_date': 'Date d’effet',
        'wizard.v2.process.review.field.review_freq': 'Fréquence de revue (mois)',
        'wizard.v2.process.review.field.next_review': 'Prochaine revue',
        'wizard.v2.process.review.field.task_count': 'Nombre de tâches',
        'wizard.v2.process.review.field.start_event': 'Événement de début présent',
        'wizard.v2.process.review.field.end_event': 'Événement de fin présent',
        'wizard.v2.process.review.field.handoffs': 'Transferts prédits',
        'wizard.v2.process.review.warnings_title': 'Avertissements de qualité :',
        'wizard.v2.leave.title': 'Modifications non enregistrées',
        'wizard.v2.leave.message': 'Vous avez des modifications non enregistrées. Voulez-vous vraiment quitter ? Votre travail sera perdu.',
        'wizard.v2.leave.btn.save': 'Enregistrer comme brouillon',
        'wizard.v2.leave.btn.discard': 'Abandonner et quitter',
        'wizard.v2.leave.btn.stay': 'Rester',
        # Visualizations v2 — aide au niveau de la page, aide par onglet,
        # légendes, filtres, exports et bannière de changement d'utilisateur.
        'viz.v2.help.page.tooltip': 'À propos des visualisations',
        'viz.v2.help.page.title': 'À propos des visualisations',
        'viz.v2.help.page.body': (
            'Les visualisations vous aident à comprendre votre écosystème de connaissances de manière visuelle.\n\n'
            'Les 6 types de vues offrent chacun un angle différent :\n\n'
            "📊 Flux de processus — Diagramme étape par étape d'un processus\n"
            "🔄 Interactions — Qui transmet le travail à qui dans un processus\n"
            "🏛️ Institution — Connexions au sein d'une institution\n"
            '🏢 Départements — Modèles de flux de travail entre départements\n'
            "🗺️ Vue du système — Vue d'ensemble de tous les acteurs et leurs interactions\n"
            "📄 Consultation du processus — Vue en lecture seule des détails d'un processus\n"
            "📑 Consultation de l'actif — Vue en lecture seule d'un actif de connaissance\n\n"
            "Utilisez ces vues pour repérer les goulots d'étranglement, les équipes isolées et les opportunités d'amélioration.\n\n"
            "Pour les audits et les rapports, utilisez le bouton Exporter dans chaque onglet pour enregistrer le diagramme en image."
        ),
        'viz.v2.help.close': 'Fermer',
        'viz.v2.help.tab.process_flow.title': 'Diagramme de flux de processus',
        'viz.v2.help.tab.process_flow.body': (
            'Visualise un processus sous forme de diagramme étape par étape.\n\n'
            'Lecture du diagramme :\n'
            '- Boîtes = tâches/activités\n'
            '- Flèches = séquence (quelle tâche suit laquelle)\n'
            '- Losanges de décision = branches conditionnelles\n'
            '- Étiquettes = noms des tâches et acteurs assignés\n\n'
            'Utilisez ceci pour :\n'
            '- Former de nouveaux membres à un processus\n'
            '- Identifier les étapes redondantes ou peu claires\n'
            '- Communiquer le processus visuellement\n'
            '- Repérer les dépendances circulaires'
        ),
        'viz.v2.help.tab.interactions.title': 'Diagramme des interactions',
        'viz.v2.help.tab.interactions.body': (
            "Affiche les personnes impliquées dans un processus et la façon dont le travail circule entre elles.\n\n"
            'Lecture du diagramme :\n'
            '- Nœuds = acteurs (personnes ou rôles)\n'
            "- Flèches = transmissions d'un acteur à un autre\n"
            '- Nombres = fréquence des transmissions\n'
            '- Boucles = tâches consécutives par la même personne\n\n'
            'Utilisez ceci pour :\n'
            "- Identifier les goulots d'étranglement de communication\n"
            '- Repérer les points de défaillance unique\n'
            '- Voir si les processus utilisent trop de transmissions\n'
            '- Planifier la couverture de remplacement'
        ),
        'viz.v2.help.tab.institution.title': "Carte de l'institution",
        'viz.v2.help.tab.institution.body': (
            "Montre comment les processus d'une institution connectent les acteurs.\n\n"
            'Lecture du diagramme :\n'
            "- Nœuds = acteurs au sein de l'institution sélectionnée\n"
            '- Flèches = transmissions de travail\n'
            '- Nombres = fréquence des transmissions\n\n'
            "Sous la carte, vous voyez les tâches de l'acteur principal.\n\n"
            'Utilisez ceci pour :\n'
            "- Comprendre la coordination entre processus au sein d'une institution\n"
            '- Identifier les acteurs clés\n'
            "- Planifier les améliorations à l'échelle de l'institution"
        ),
        'viz.v2.help.tab.departments.title': 'Carte des départements',
        'viz.v2.help.tab.departments.body': (
            'Montre comment les départements interagissent à travers les processus.\n\n'
            'Lecture du diagramme :\n'
            '- Nœuds = départements\n'
            '- Flèches = transmissions entre départements\n'
            '- Nombres = fréquence du travail interservices\n'
            '- Boucles = travail au sein du département\n\n'
            'Utilisez ceci pour :\n'
            '- Identifier les dépendances entre départements\n'
            '- Repérer les problèmes de coordination\n'
            '- Planifier la formation interservices\n'
            '- Justifier de nouveaux postes ou outils'
        ),
        'viz.v2.help.tab.system_map.title': "Vue d'ensemble du système",
        'viz.v2.help.tab.system_map.body': (
            'Vue de haut niveau de tous les acteurs et de leurs interactions à travers tous les processus.\n\n'
            'Lecture du diagramme :\n'
            '- Nœuds = acteurs (personnes ou rôles)\n'
            '- Flèches = transmissions à travers tous les processus\n'
            '- Nombres = fréquence totale\n'
            "- Modèles de groupes = structure de l'équipe\n\n"
            'Utilisez ceci pour :\n'
            "- Voir l'image globale\n"
            '- Identifier les acteurs isolés\n'
            '- Repérer les hubs clés du réseau\n'
            "- Planifier les changements à l'échelle de l'organisation"
        ),
        'viz.v2.help.tab.process_read.title': 'Vue de consultation du processus',
        'viz.v2.help.tab.process_read.body': (
            "Vue de consultation en lecture seule d'un processus pour révision et référence.\n\n"
            'Inclut :\n'
            '- Description complète du processus\n'
            '- Diagramme de flux intégré\n'
            '- Propriétaire, validateur, classification et calendrier de révision\n'
            '- Actifs de connaissance liés\n\n'
            'Utilisez ceci pour :\n'
            "- Examiner un processus avant de l'appliquer\n"
            "- Partager avec des auditeurs ou réviseurs externes\n"
            '- Imprimer ou exporter pour référence hors ligne\n\n'
            'Cliquez sur Favori pour enregistrer cette vue dans vos favoris.'
        ),
        'viz.v2.help.tab.knowledge_asset_read.title': "Vue de consultation de l'actif",
        'viz.v2.help.tab.knowledge_asset_read.body': (
            "Vue de consultation en lecture seule d'un actif de connaissance.\n\n"
            'Inclut :\n'
            '- Contenu complet (si documenté)\n'
            '- Contexte du processus lié\n'
            '- Informations du document (propriétaire, validateur, classification, dates)\n\n'
            'Utilisez ceci pour :\n'
            "- Examiner l'actif avant de l'utiliser\n"
            "- Vérifier qu'il est à jour et approuvé\n"
            '- Partager avec des auditeurs\n\n'
            'Cliquez sur Favori pour enregistrer cette vue dans vos favoris.'
        ),
        'viz.v2.legend.process_flow': (
            'Légende :\n'
            '⬜ Boîte = Tâche / activité\n'
            '➡ Flèche = Séquence\n'
            '◆ Losange = Décision\n'
            '◯ Cercle = Événement de début / fin'
        ),
        'viz.v2.legend.interactions': (
            'Légende :\n'
            '⬤ Nœud = Acteur (personne ou rôle)\n'
            '➡ Flèche = Sens de la transmission\n'
            '🔢 Nombre sur la flèche = Nombre de transmissions\n'
            '↻ Boucle = Tâches consécutives par le même acteur'
        ),
        'viz.v2.legend.institution': (
            'Légende :\n'
            '⬤ Nœud = Acteur de cette institution\n'
            '➡ Flèche = Transmission de travail\n'
            '🔢 Nombre = Fréquence des transmissions'
        ),
        'viz.v2.legend.departments': (
            'Légende :\n'
            '🟦 Nœud = Département\n'
            '➡ Flèche = Sens de la transmission\n'
            '🔢 Nombre sur la flèche = Nombre de transmissions\n'
            '↻ Boucle = Travail interne au département'
        ),
        'viz.v2.legend.system_map': (
            'Légende :\n'
            '⬤ Nœud = Acteur (personne ou rôle)\n'
            '➡ Flèche = Transmission (tout processus)\n'
            '🔢 Nombre sur la flèche = Fréquence totale\n'
            "Groupes = Structure de l'équipe"
        ),
        'viz.v2.btn.export_png': 'Exporter en PNG',
        'viz.v2.export.dialog_title': 'Exporter le diagramme en PNG',
        'viz.v2.export.no_image_title': 'Exporter',
        'viz.v2.export.no_image_body': "Aucun diagramme n'est actuellement affiché. Cliquez d'abord sur Charger, puis réessayez.",
        'viz.v2.export.no_consultation_visual': "Ouvrez d'abord un processus pour exporter son diagramme visuel.",
        'viz.v2.export.success_title': 'Export terminé',
        'viz.v2.export.success_body': 'Diagramme enregistré dans :\n{path}',
        'viz.v2.export.error_title': "Échec de l'export",
        'viz.v2.filter.label': 'Afficher :',
        'viz.v2.filter.all': 'Tous',
        'viz.v2.filter.public': 'Public uniquement',
        'viz.v2.filter.internal': 'Interne uniquement',
        'viz.v2.filter.confidential': 'Confidentiel uniquement',
        'viz.v2.banner.acting_as_changed': "Utilisateur actif modifié{actor}. Actualisez pour mettre à jour la vue.",
        'viz.v2.banner.refresh_now': 'Actualiser maintenant',
        'viz.v2.banner.dismiss': 'Ignorer',
        'viz.v2.actor.not_assigned': 'Non assigné',
        'viz.v2.actor.unknown_fmt': 'Inconnu (id {actor_id})',
        'viz.v2.empty.suggested': "Essayez : « {first} » ou « {second} »",
        'viz.v2.empty.process_flow.title': 'Sélectionnez un processus pour commencer',
        'viz.v2.empty.process_flow.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.empty.interactions.title': 'Sélectionnez un processus pour commencer',
        'viz.v2.empty.interactions.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.empty.institution.title': 'Sélectionnez une institution pour commencer',
        'viz.v2.empty.institution.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.empty.departments.title': 'Choisissez un département ou Tous les départements',
        'viz.v2.empty.departments.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.empty.system_map.title': "Cliquez sur Charger pour afficher la vue d'ensemble",
        'viz.v2.empty.system_map.subtitle': 'Aucune sélection requise',
        'viz.v2.empty.process_read.title': 'Sélectionnez un processus pour commencer',
        'viz.v2.empty.process_read.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.empty.knowledge_asset_read.title': 'Sélectionnez un actif de connaissance pour commencer',
        'viz.v2.empty.knowledge_asset_read.subtitle': 'Choisissez dans la liste déroulante ci-dessus',
        'viz.v2.access_group_unknown': '(inconnu)',
        'viz.v2.open_in_process_flow_btn': "Ouvrir dans l'onglet Flux de processus",
        'viz.v2.doc_info_type': 'Type',
        'viz.v2.doc_info_status': 'Statut',
        'viz.v2.doc_info_version': 'Version',
        'viz.v2.doc_info_owner': 'Propriétaire',
        'viz.v2.doc_info_validator': 'Validateur',
        'viz.v2.doc_info_effective_date': "Date d'entrée en vigueur",
        'viz.v2.doc_info_next_review': 'Date de prochaine revue',
        'viz.v2.doc_info_classification': 'Classification',
        'viz.v2.doc_info_access_group': "Groupe d'accès",
        # Review & Approve v2 — page-level / per-tab help, action grouping, RACI legend,
        # and Decisions/Meetings/RACI action labels (FR translations).
        'review_approve.v2.page_help_title': 'À propos de Réviser et approuver',
        'review_approve.v2.page_help_body': (
            'Cette page est le centre de gouvernance de la gestion des connaissances. Elle '
            'rassemble cinq processus en un seul endroit :\n\n'
            "- File de validation — Examinez les éléments soumis pour publication. Décidez "
            "d'approuver, de demander des modifications ou de signaler des exceptions avant que "
            'les éléments deviennent des connaissances publiées.\n\n'
            '- Calendrier des revues — Suivez les revues périodiques après publication. Les '
            'éléments publiés ont une date de prochaine revue ; ce calendrier indique ce qui '
            'est dû, en retard ou à venir afin que les réviseurs maintiennent le contenu à jour.\n\n'
            '- Décisions — Enregistrez les décisions formelles de gouvernance prises par le '
            "comité KM ou les sponsors. Chaque décision a un propriétaire, une échéance et un "
            'statut, fournissant une piste d\'audit traçable de la manière dont le cadre est '
            'piloté.\n\n'
            '- Réunions — Consignez les rythmes des réunions de gouvernance (triage '
            'hebdomadaire, revue mensuelle des KPI, évaluation trimestrielle de la maturité). '
            "C'est le pouls opérationnel du comité KM.\n\n"
            "- Matrice de responsabilités RACI — Définissez qui est Responsable, Approbateur, "
            'Consulté et Informé pour chaque activité KM. C\'est la définition canonique des '
            'rôles pour le cadre.\n\n'
            'Ensemble, ces cinq onglets mettent en œuvre la couche de gouvernance du cadre KM, '
            "en alignement avec les exigences de leadership de l'ISO 30401 et de responsabilité "
            "de la direction de l'ISO 9001."
        ),
        'review_approve.v2.help_close': 'Fermer',
        'review_approve.v2.tab_help.validation_queue.title': 'À propos de la file de validation',
        'review_approve.v2.tab_help.validation_queue.body': (
            'La file de validation répertorie les éléments soumis pour examen avant publication '
            "par le validateur assigné. C'est ici que se prennent les décisions de gouvernance "
            'concernant la publication.\n\n'
            'Comment les éléments arrivent ici :\n'
            'Un propriétaire soumet un brouillon de processus ou d\'actif de connaissance pour '
            "examen. L'élément passe au statut « En revue » et apparaît dans la file de "
            'validation de son validateur assigné.\n\n'
            'Filtres :\n'
            '- Type — Processus ou actif de connaissance\n'
            '- Statut — En revue (par défaut), Renvoyé pour modifications, etc.\n'
            '- Classification — Interne, Confidentiel, Restreint\n'
            "- Uniquement les éléments qui me sont assignés — Masquer les éléments assignés à "
            'd\'autres validateurs\n'
            "- Âge (jours) — Depuis combien de temps l'élément attend. Les éléments plus anciens "
            "que le SLA nécessitent de l'attention.\n\n"
            'Actions :\n'
            "- Ouvrir — Voir tous les détails de l'élément\n"
            "- Approuver la publication — Faire passer l'élément au statut Publié\n"
            "- Demander des modifications — Renvoyer l'élément au propriétaire avec des "
            'commentaires\n'
            '- Marquer comme révisé (périodique) — Confirmer une revue périodique sans modifier '
            'le statut de publication\n\n'
            'Exports :\n'
            '- Exporter le rapport de file — Instantané de la file actuelle pour examen hors '
            'ligne\n'
            '- Exporter Renvoyé pour modifications — Éléments renvoyés aux propriétaires\n'
            '- Exporter Bloqué/Exception — Éléments dépassant le SLA ou présentant des problèmes '
            'de flux, utilisés comme preuve pour la revue de gouvernance.\n\n'
            'La file de validation est la passerelle entre le travail en brouillon et les actifs '
            'de connaissance publiés.'
        ),
        'review_approve.v2.tab_help.review_calendar.title': 'À propos du calendrier des revues',
        'review_approve.v2.tab_help.review_calendar.body': (
            'Le calendrier des revues suit les revues périodiques après publication. Chaque '
            'élément publié a une date de prochaine revue définie lors de son approbation '
            '(généralement 6 ou 12 mois plus tard). Ce calendrier vous indique ce qui est dû.\n\n'
            'Deux sections :\n'
            '- Revues en retard — Éléments dépassant leur date de prochaine revue. Ils '
            'constituent une dette de gouvernance et doivent être examinés rapidement pour '
            'maintenir la fiabilité du référentiel.\n'
            "- Revues à venir — Éléments dus dans un proche avenir, triés par date.\n\n"
            'Filtres :\n'
            "- Plage / De / À — Limiter la fenêtre du calendrier\n"
            '- Type — Filtrer par type processus ou actif de connaissance\n'
            '- Statut — Généralement Publié (les seuls éléments éligibles à une revue '
            'périodique)\n'
            '- Uniquement les revues qui me sont assignées — Masquer les revues assignées à '
            "d'autres\n\n"
            'Actions :\n'
            "- Ouvrir — Voir l'élément\n"
            '- Marquer comme révisé — Confirmer que la revue périodique est terminée et '
            'réinitialiser la date de prochaine revue\n\n'
            'Pourquoi cela compte :\n'
            'La revue périodique est une exigence fondamentale des normes ISO 30401 et ISO 9001 '
            '— les connaissances publiées doivent rester actuelles et exactes. Le calendrier '
            "des revues est l'outil opérationnel qui rend la revue périodique visible et "
            'suivable.'
        ),
        'review_approve.v2.tab_help.decisions.title': 'À propos des décisions',
        'review_approve.v2.tab_help.decisions.body': (
            'Le journal des décisions enregistre les décisions formelles de gouvernance prises '
            'par le comité KM ou les sponsors. Chaque décision a un identifiant, une date, un '
            'résumé, un propriétaire, une échéance et un statut.\n\n'
            'Quand enregistrer une décision :\n'
            '- Une réunion du comité KM aboutit à une conclusion formelle (par ex. : « Approuver '
            'la stratégie KM 2026 », « Standardiser les modèles d\'actifs »)\n'
            '- Un sponsor approuve un changement de politique\n'
            '- Une exception est accordée\n'
            '- Tout choix qui devrait être traçable lors d\'un audit\n\n'
            'Cycle de vie du statut :\n'
            '- Ouverte — Décision enregistrée, action non encore commencée\n'
            "- En cours — Le propriétaire exécute la décision\n"
            '- Clôturée — Décision mise en œuvre et vérifiée\n\n'
            'Pourquoi cela compte :\n'
            "Ce journal fournit la piste d'audit requise par l'ISO 30401 (leadership) et "
            "l'ISO 9001 (responsabilité de la direction). Il alimente également le pack "
            'Rapports et preuves pour la revue de gouvernance périodique.'
        ),
        'review_approve.v2.tab_help.meetings.title': 'À propos des réunions',
        'review_approve.v2.tab_help.meetings.body': (
            'Le journal des réunions enregistre les rythmes des réunions de gouvernance. Le '
            'cadre définit trois cadences standard :\n\n'
            '- Hebdomadaire — Triage rapide : file de revue, blocages, décisions tactiques\n'
            "- Mensuelle — Revue des KPI, progression de la capture, ajouts d'actifs\n"
            "- Trimestrielle — Évaluation de la maturité, alignement de la stratégie, mises à "
            'jour de la politique\n\n'
            'Chaque entrée de réunion capture :\n'
            '- Type (hebdomadaire / mensuelle / trimestrielle)\n'
            "- Date prévue et date tenue (l'écart révèle la discipline d'exécution)\n"
            "- Résumé (sujets clés, décisions, points d'action)\n\n"
            'Pourquoi cela compte :\n'
            'La discipline de gouvernance se mesure à la régularité des réunions effectivement '
            "tenues — pas seulement planifiées. Les auditeurs et évaluateurs ISO 30401 "
            'recherchent des preuves que le comité KM fonctionne sur un rythme constant. Le '
            'journal des réunions est cette preuve.'
        ),
        'review_approve.v2.tab_help.raci.title': 'À propos de la matrice RACI',
        'review_approve.v2.tab_help.raci.body': (
            'La matrice RACI définit qui fait quoi pour chaque activité KM. C\'est la '
            'définition canonique des rôles pour le cadre.\n\n'
            'Signification de R/A/C/I :\n'
            '- R — Responsable : La personne qui exécute le travail. Plusieurs personnes peuvent '
            'être responsables.\n'
            "- A — Approbateur : La seule personne qui possède le résultat et l'approuve. Il ne "
            'doit y avoir exactement qu\'un seul approbateur par activité.\n'
            '- C — Consulté : Experts métier dont l\'avis est sollicité avant que le travail '
            "ne soit fait. Dialogue bidirectionnel.\n"
            '- I — Informé : Parties prenantes tenues informées de la progression ou des '
            'décisions. Communication unidirectionnelle.\n\n'
            'Comment lire la matrice :\n'
            "Chaque ligne est une activité KM (par ex. « Réaliser un audit des connaissances »). "
            'Chaque colonne est un rôle de gouvernance (sponsor, responsable KM, propriétaire de '
            "processus, etc.). La cellule indique l'implication du rôle dans cette activité.\n\n"
            'Pourquoi cela compte :\n'
            'RACI évite les deux échecs de gouvernance les plus courants : les tâches qui '
            'passent entre les mailles du filet (pas de R) et les décisions qui stagnent (pas '
            "d'A clair). C'est une preuve requise pour les clauses de leadership de l'ISO 30401 "
            "et est référencée dans l'annexe A du cadre."
        ),
        'review_approve.v2.actions.item_actions_label': "Actions sur l'élément :",
        'review_approve.v2.actions.exports_label': 'Exports :',
        'review_approve.v2.actions.open_decision': 'Ouvrir la décision',
        'review_approve.v2.actions.edit_decision': 'Modifier la décision',
        'review_approve.v2.actions.close_decision': 'Clôturer la décision',
        'review_approve.v2.actions.open_meeting': 'Ouvrir la réunion',
        'review_approve.v2.actions.edit_meeting': 'Modifier la réunion',
        'review_approve.v2.actions.edit_activity': "Modifier l'activité",
        'review_approve.v2.actions.remove_activity': "Supprimer l'activité",
        'review_approve.v2.hint.select_decision': 'Sélectionnez une décision pour agir.',
        'review_approve.v2.hint.select_meeting': 'Sélectionnez une réunion pour agir.',
        'review_approve.v2.raci.role_responsible': 'Responsable',
        'review_approve.v2.raci.role_accountable': 'Approbateur',
        'review_approve.v2.raci.role_consulted': 'Consulté',
        'review_approve.v2.raci.role_informed': 'Informé',
        # Partage & Culture v2 — aide au niveau de la page et aide par onglet.
        'sharing_culture.v2.help.close': 'Fermer',
        'sharing_culture.v2.help.page.title': 'À propos de Partage & Culture',
        'sharing_culture.v2.help.page.body': (
            "Cette page vous permet de bâtir et de soutenir la culture de partage des connaissances qui donne vie au référentiel KM. "
            "Sans une culture de partage, de contribution et d'amélioration continue, même le meilleur référentiel reste inutilisé.\n\n"
            'Cinq onglets fonctionnent ensemble :\n\n'
            "- Intégration — Listes de contrôle d'intégration adaptées au rôle pour les nouveaux employés. Suivez qui a complété quelles étapes "
            "d'orientation pour que les nouveaux arrivants soient rapidement opérationnels.\n\n"
            "- Routines de contribution — Rythmes récurrents qui institutionnalisent le partage : Q&R d'équipe hebdomadaires, sessions de capture mensuelles, "
            "revues après action trimestrielles. Les routines transforment le « partage » d'une aspiration en une habitude opérationnelle.\n\n"
            '- Communautés — Communautés de pratique (CoP) où les pairs apprennent les uns des autres au-delà des frontières organisationnelles. '
            'Chaque communauté a un domaine, un facilitateur, des membres et des moments forts partagés.\n\n'
            "- Suggestions / Amélioration — La boucle d'amélioration continue. Capturez les retours des utilisateurs, suivez les éléments ouverts vs résolus, "
            "et statuez sur les candidats à l'amélioration (Ouvert / En cours / Résolu / Rejeté).\n\n"
            "- Reconnaissance — Reconnaissez les contributeurs. Les entrées de reconnaissance enregistrent qui est reconnu, quand, pour quoi et pourquoi. "
            "C'est la couche de récompense visible qui motive la contribution continue.\n\n"
            'Ensemble, ces cinq onglets mettent en œuvre les dimensions humaines et culturelles du référentiel KM, '
            "alignées sur les clauses de culture de l'ISO 30401, le critère Personnel de l'EFQM et le quadrant de socialisation du SECI."
        ),
        'sharing_culture.v2.help.onboarding.title': "À propos de l'intégration",
        'sharing_culture.v2.help.onboarding.body': (
            "L'onglet Intégration suit la liste de contrôle d'orientation pour toute personne rejoignant l'organisation ou prenant un nouveau rôle KM.\n\n"
            'Chaque élément comporte :\n'
            "- Titre — L'étape d'orientation (ex. : « Lire le guide utilisateur », « Compléter l'introduction au référentiel »)\n"
            "- Cible — Où aller pour compléter l'étape (ex. : « Guide utilisateur », « Introduction au référentiel », « Mes favoris »)\n"
            "- Rôles — Quels rôles cet élément concerne (Éditeur, Réviseur, Administrateur ou Tous)\n"
            "- Terminé — Si l'utilisateur actuel a complété cet élément (Oui / Non)\n\n"
            'Comment ça fonctionne :\n'
            "La liste est adaptée au rôle. Quand un utilisateur agit dans un rôle spécifique, seuls les éléments destinés à ce rôle (ou « Tous ») "
            "apparaissent comme requis pour lui. Utilisez « Marquer la sélection terminée » pour consigner la progression et "
            "« Ajouter un élément d'intégration » pour étendre la liste à de nouveaux programmes.\n\n"
            "Pourquoi c'est important :\n"
            "L'intégration est le moment où les nouveaux employés se forment leur première impression du système KM. "
            "Une liste bien conçue accélère la productivité et signale que la gestion des connaissances est prise au sérieux."
        ),
        'sharing_culture.v2.help.routines.title': 'À propos des routines de contribution',
        'sharing_culture.v2.help.routines.body': (
            "Les routines de contribution sont les rythmes récurrents qui transforment le partage des connaissances d'une aspiration en une habitude opérationnelle.\n\n"
            'Chaque routine comporte :\n'
            "- Titre — Le nom de la routine (ex. : « Revue après action trimestrielle », « Q&R d'équipe hebdomadaire », « Session mensuelle de capture des connaissances »)\n"
            "- Périmètre — Qui participe (Tous, Département, Équipe spécifique)\n"
            "- Début / Échéance — Quand elle a commencé et quand elle doit se répéter ou se terminer\n"
            '- Statut — Active / En pause / Terminée\n'
            '- Participants — Nombre de personnes actuellement engagées\n\n'
            "Pourquoi c'est important :\n"
            "Les recherches en gestion des connaissances montrent constamment que les routines battent les événements ponctuels. "
            "Une Q&R hebdomadaire planifiée produit plus de connaissances partagées que trois ateliers ponctuels. "
            "Les routines créent aussi les moments de socialisation du cycle SECI où les connaissances tacites deviennent explicites.\n\n"
            'Conseil : commencez petit avec une ou deux routines, mesurez la participation, puis montez en charge.'
        ),
        'sharing_culture.v2.help.communities.title': 'À propos des communautés',
        'sharing_culture.v2.help.communities.body': (
            "Les communautés de pratique (CoP) sont des groupes volontaires de pairs qui partagent un intérêt de domaine et apprennent les uns des autres "
            "au-delà des frontières organisationnelles.\n\n"
            'Chaque communauté comporte :\n'
            "- Titre — Le nom de la communauté (ex. : « Réseau de connaissances IT », « Communauté d'excellence des processus »)\n"
            "- Domaine — Le champ d'intérêt partagé (ex. : « Opérations IT », « Amélioration des processus »)\n"
            '- Facilitateur — Le membre responsable de maintenir la communauté active\n'
            '- Statut — Active / Dormante / Fermée\n'
            '- Membres — Nombre actuel de membres\n\n'
            'Moments forts de la communauté :\n'
            "Sous la liste des communautés se trouve une section Moments forts où les membres peuvent publier les principales réalisations, "
            "leçons apprises ou contributions majeures. Cela construit une valeur visible au fil du temps.\n\n"
            "Pourquoi c'est important :\n"
            "Les CoP sont le mécanisme informel le plus puissant de transfert de connaissances. "
            "Elles traversent les silos, retiennent l'expertise tacite et bâtissent le tissu culturel d'une organisation apprenante. "
            "L'ISO 30401 référence explicitement les communautés comme mécanisme KM recommandé."
        ),
        'sharing_culture.v2.help.feedback.title': 'À propos des suggestions / amélioration',
        'sharing_culture.v2.help.feedback.body': (
            "Cet onglet est la boucle d'amélioration continue pour le système KM lui-même. "
            "Toute personne peut soumettre une suggestion ou une idée d'amélioration, et les équipes de gouvernance statuent sur chacune.\n\n"
            'Chaque entrée comporte :\n'
            '- Soumetteur — Qui a soulevé la suggestion\n'
            '- Sujet — Titre court de la suggestion\n'
            '- Description — Explication détaillée\n'
            '- Type — Bogue / Suggestion / Question / Compliment\n'
            '- Statut — Ouvert / En cours / Résolu / Rejeté\n'
            "- Responsable — La personne ou l'équipe qui s'en occupe\n"
            '- Résolution — Comment elle a été traitée (lorsque le statut est Résolu)\n\n'
            'Flux de disposition :\n'
            'Ouvert → En cours → Résolu (ou Rejeté avec justification).\n\n'
            "Pourquoi c'est important :\n"
            "L'ISO 30401 et l'ISO 9001 exigent toutes deux une boucle d'amélioration continue avec une disposition documentée. "
            "Cet onglet est le registre opérationnel de la façon dont le système KM lui-même apprend et s'adapte. "
            "Les métriques ici (« Suggestions ouvertes/résolues » et « Améliorations ouvertes/en retard ») remontent vers le résumé Intégration et le dossier de preuves."
        ),
        'sharing_culture.v2.help.recognition.title': 'À propos de la reconnaissance',
        'sharing_culture.v2.help.recognition.body': (
            "Les entrées de reconnaissance enregistrent les contributions méritant d'être saluées publiquement — meilleurs contributeurs, "
            "champions du partage des connaissances, travail de documentation exceptionnel, gestion d'incident exemplaire, etc.\n\n"
            'Chaque entrée comporte :\n'
            '- Date — Quand la reconnaissance a été émise\n'
            '- Acteur — Qui est reconnu\n'
            "- Titre — Citation courte (ex. : « Champion du partage des connaissances Q1 2026 »)\n"
            '- Raison — La contribution spécifique reconnue\n\n'
            "Pourquoi c'est important :\n"
            "La reconnaissance est la couche de récompense visible qui convertit la motivation intrinsèque en contribution durable. "
            "Les gens partagent leurs connaissances plus volontiers lorsqu'ils voient d'autres être reconnus pour le faire. "
            "Sans reconnaissance, la contribution devient un travail invisible que personne n'est motivé à faire.\n\n"
            "Conseil : émettez des reconnaissances de façon régulière — au moins trimestriellement. "
            "Un journal de reconnaissance qui ne bouge pas signale que la contribution n'a pas d'importance."
        ),
        # Partage & Culture v2 — onglet Suggestions / Amélioration : colonnes, types, statuts, boutons, indications, état vide.
        'sharing_culture.v2.feedback.col_id': 'ID',
        'sharing_culture.v2.feedback.col_date': 'Date',
        'sharing_culture.v2.feedback.col_submitter': 'Soumetteur',
        'sharing_culture.v2.feedback.col_subject': 'Sujet',
        'sharing_culture.v2.feedback.col_type': 'Type',
        'sharing_culture.v2.feedback.col_status': 'Statut',
        'sharing_culture.v2.feedback.col_owner': 'Responsable',
        'sharing_culture.v2.feedback.col_age': 'Âge (jours)',
        'sharing_culture.v2.feedback.type.bug': 'Bogue',
        'sharing_culture.v2.feedback.type.suggestion': 'Suggestion',
        'sharing_culture.v2.feedback.type.question': 'Question',
        'sharing_culture.v2.feedback.type.compliment': 'Compliment',
        'sharing_culture.v2.feedback.status.open': 'Ouvert',
        'sharing_culture.v2.feedback.status.in_progress': 'En cours',
        'sharing_culture.v2.feedback.status.resolved': 'Résolu',
        'sharing_culture.v2.feedback.status.rejected': 'Rejeté',
        'sharing_culture.v2.feedback.btn.open': 'Ouvrir la suggestion',
        'sharing_culture.v2.feedback.btn.edit': 'Modifier la suggestion',
        'sharing_culture.v2.feedback.btn.mark_resolved': 'Marquer comme résolu',
        'sharing_culture.v2.feedback.btn.reject': 'Rejeter',
        'sharing_culture.v2.feedback.btn.submit_new': 'Soumettre une nouvelle suggestion',
        'sharing_culture.v2.feedback.empty.title': 'Aucune suggestion pour le moment',
        'sharing_culture.v2.feedback.empty.body': "Soyez le premier à partager une suggestion ou une idée d'amélioration. Cliquez sur 'Soumettre une nouvelle suggestion' pour commencer.",
        'sharing_culture.v2.feedback.hint.select': 'Sélectionnez une ligne pour agir.',
        'sharing_culture.v2.feedback.dialog.resolution_prompt': 'Saisir le texte de résolution :',
        'sharing_culture.v2.feedback.dialog.rejection_prompt': 'Saisir la justification du rejet :',
        'sharing_culture.v2.feedback.dialog.submit_title': 'Soumettre une nouvelle suggestion',
        'sharing_culture.v2.feedback.field.subject': 'Sujet',
        'sharing_culture.v2.feedback.field.description': 'Description',
        'sharing_culture.v2.feedback.field.type': 'Type',
        'sharing_culture.v2.feedback.error.subject_required': 'Le sujet est obligatoire.',
        'sharing_culture.v2.feedback.error.description_required': 'La description est obligatoire.',
        'sharing_culture.v2.feedback.error.resolution_required': 'Le texte de résolution est obligatoire.',
        'sharing_culture.v2.feedback.error.rationale_required': 'La justification du rejet est obligatoire.',
        # Sharing & Culture v2 (CHUNK 2) — Onboarding metric cards row.
        'sharing_culture.v2.metric.onboarding.title': 'Intégration',
        'sharing_culture.v2.metric.onboarding.secondary': 'terminé',
        'sharing_culture.v2.metric.routines.title': 'Routines',
        'sharing_culture.v2.metric.routines.secondary': 'actives',
        'sharing_culture.v2.metric.communities.title': 'Communautés',
        'sharing_culture.v2.metric.communities.secondary': 'actives',
        'sharing_culture.v2.metric.feedback.title': 'Suggestions',
        'sharing_culture.v2.metric.feedback.secondary': 'ouvertes / résolues',
        'sharing_culture.v2.metric.improvement.title': 'Amélioration',
        'sharing_culture.v2.metric.improvement.secondary': 'ouvertes / en retard',
        'sharing_culture.v2.metric.recognition.title': 'Reconnaissance',
        'sharing_culture.v2.metric.recognition.secondary': 'entrées',
        # Sharing & Culture v2 (CHUNK 2) — empty state title + body for data tabs.
        'sharing_culture.v2.empty.onboarding.title': "Aucun élément d'intégration défini",
        'sharing_culture.v2.empty.onboarding.body': "Les listes d'intégration guident les nouveaux collaborateurs à travers le système de gestion des connaissances. Cliquez sur « Ajouter un élément d'intégration » pour créer le premier élément.",
        'sharing_culture.v2.empty.routines.title': 'Aucune routine de contribution',
        'sharing_culture.v2.empty.routines.body': "Les routines transforment le partage de connaissances en habitude. Cliquez sur « Créer une routine » pour planifier votre première session hebdomadaire de Q&R, capture mensuelle ou revue trimestrielle.",
        'sharing_culture.v2.empty.communities.title': 'Aucune communauté pour le moment',
        'sharing_culture.v2.empty.communities.body': "Les communautés de pratique sont des groupes de pairs volontaires autour d'un domaine partagé. Cliquez sur « Créer une communauté » pour démarrer la première.",
        'sharing_culture.v2.empty.recognition.title': 'Aucune reconnaissance pour le moment',
        'sharing_culture.v2.empty.recognition.body': "Reconnaissez les contributeurs pour encourager le partage continu. Cliquez sur « Émettre une reconnaissance » pour consigner la première.",
        # Sharing & Culture v2 (CHUNK 2) — action buttons, hints, and confirmations.
        'sharing_culture.v2.btn.edit_selected': 'Modifier la sélection',
        'sharing_culture.v2.btn.delete_selected': 'Supprimer la sélection',
        'sharing_culture.v2.btn.open_routine': 'Ouvrir la routine',
        'sharing_culture.v2.btn.edit_routine': 'Modifier la routine',
        'sharing_culture.v2.btn.delete_routine': 'Supprimer la routine',
        'sharing_culture.v2.btn.add_participant': 'Ajouter un participant',
        'sharing_culture.v2.btn.mark_status': 'Marquer le statut',
        'sharing_culture.v2.btn.open_community': 'Ouvrir la communauté',
        'sharing_culture.v2.btn.edit_community': 'Modifier la communauté',
        'sharing_culture.v2.btn.leave_selected': 'Quitter la sélection',
        'sharing_culture.v2.btn.open_entry': "Ouvrir l'entrée",
        'sharing_culture.v2.btn.edit_entry': "Modifier l'entrée",
        'sharing_culture.v2.btn.delete_entry': "Supprimer l'entrée",
        'sharing_culture.v2.hint.select_row': 'Sélectionnez une ligne pour agir.',
        'sharing_culture.v2.hint.select_routine': 'Sélectionnez une routine pour agir.',
        'sharing_culture.v2.hint.select_community': 'Sélectionnez une communauté pour agir.',
        'sharing_culture.v2.hint.select_entry': 'Sélectionnez une entrée de reconnaissance pour agir.',
        'sharing_culture.v2.confirm.delete_onboarding': "Supprimer cet élément d'intégration ?",
        'sharing_culture.v2.confirm.delete_routine': 'Supprimer cette routine ?',
        'sharing_culture.v2.confirm.delete_entry': 'Supprimer cette entrée de reconnaissance ?',
        # Sharing & Culture v2 (CHUNK 3) — localized status / scope / role / completed / empty values.
        'sharing_culture.v2.status.active': 'Actif',
        'sharing_culture.v2.status.paused': 'En pause',
        'sharing_culture.v2.status.completed': 'Terminé',
        'sharing_culture.v2.status.dormant': 'Dormant',
        'sharing_culture.v2.status.closed': 'Fermé',
        'sharing_culture.v2.status.inactive': 'Inactif',
        'sharing_culture.v2.scope.all': 'Tous',
        'sharing_culture.v2.scope.department': 'Département',
        'sharing_culture.v2.scope.team': 'Équipe',
        'sharing_culture.v2.role.editor': 'Éditeur',
        'sharing_culture.v2.role.reviewer': 'Réviseur',
        'sharing_culture.v2.role.admin': 'Administrateur',
        'sharing_culture.v2.role.all': 'Tous',
        'sharing_culture.v2.completed.yes': 'Oui',
        'sharing_culture.v2.completed.no': 'Non',
        'sharing_culture.v2.empty_value': '—',
        'sharing_culture.v2.tooltip.no_due_date': "Aucune date d'échéance définie.",
        # Framework alignment footer notes (one per tab) — for journal article reviewers.
        'sharing_culture.v2.framework_note.onboarding': "Alignement du cadre : ISO 30401 §7.2 (Compétence) — l'intégration assure la sensibilisation et le développement des compétences pour les rôles KM.",
        'sharing_culture.v2.framework_note.routines': 'Alignement du cadre : quadrant socialisation de SECI — les routines institutionnalisent le partage de connaissance tacite à tacite.',
        'sharing_culture.v2.framework_note.communities': "Alignement du cadre : ISO 30401 §6.1 (Communautés de pratique) — mécanisme KM recommandé pour l'apprentissage transversal.",
        'sharing_culture.v2.framework_note.feedback': "Alignement du cadre : ISO 30401 §10 (Amélioration) et ISO 9001 §10.3 — boucle d'amélioration continue du système KM lui-même.",
        'sharing_culture.v2.framework_note.recognition': "Alignement du cadre : critère Personnes EFQM — la reconnaissance renforce l'engagement et soutient la contribution.",
        # Administration v2 — page-level help (FR)
        'administration.v2.help.close': 'Fermer',
        'administration.v2.help.page.title': "À propos de l'Administration",
        'administration.v2.help.page.body': (
            "La page Administration est le centre de contrôle système destiné aux administrateurs de la plateforme KM. "
            "C'est là que les administrateurs :\n\n"
            "- Journal d'audit — Examinent chaque événement système avec des filtres par entité, acteur, plage de temps "
            "et recherche en texte intégral. Le journal d'audit constitue la piste de preuves canonique pour la norme "
            "ISO 27001 §A.12.4 (journalisation et surveillance) et les exigences de surveillance ISO 30401.\n\n"
            "- Paramètres — Configurent l'apparence de la plateforme (Thème, Typographie, Tableaux, Mise en page) "
            "et le comportement avancé. L'aperçu en direct affiche les modifications avant leur application.\n\n"
            "- Registre de disposition — Suivent chaque disposition formelle d'un actif de connaissance, y compris "
            "le motif et l'approbateur, conformément aux règles de conservation et de disposition de l'Annexe D.\n\n"
            "- Sécurité — Surveillent les événements d'accès (qui a consulté quel actif classifié, quand) et "
            "enregistrent les décisions formelles de traitement juridique (divulgation totale / partielle / aucune "
            "avec statut de caviardage), prenant en charge les contrôles de sécurité et de confidentialité de l'Annexe E.\n\n"
            "- Employés — Gèrent les membres de l'équipe : leur poste, département, institution, rôle système "
            "(Lecteur / Éditeur / Réviseur / Administrateur) et appartenances aux groupes d'accès. Le rôle et le "
            "groupe d'accès définissent ensemble ce que chaque utilisateur peut voir et faire via la politique RBAC.\n\n"
            "Alignement du cadre : ISO 30401 §7 (Support — ressources, compétence, sensibilisation, communication, "
            "informations documentées) ; ISO 27001 §A.9 (Contrôle d'accès), §A.12.4 (Journalisation et surveillance) ; "
            "ISO 9001 §7.5 (informations documentées) ; Annexes D (conservation/disposition) et E (sécurité/confidentialité)."
        ),
        # Administration v2 — Audit Log help (FR)
        'administration.v2.help.audit_log.title': "À propos du Journal d'audit",
        'administration.v2.help.audit_log.body': (
            "Le Journal d'audit enregistre chaque événement significatif du système, fournissant la piste de preuves "
            "exigée par les exigences de journalisation ISO 27001 et les exigences de surveillance ISO 30401.\n\n"
            "Chaque entrée comporte :\n"
            "- Horodatage — Quand l'événement s'est produit (UTC, affiché en heure locale)\n"
            "- Acteur — Qui a déclenché l'événement (nom d'acteur résolu)\n"
            "- Action — Type d'événement :\n"
            "  - CREATE — Une nouvelle entité a été créée\n"
            "  - STATUS — Un changement de statut s'est produit (par ex. Brouillon → Soumis)\n"
            "  - ITEM_EVENT — Un événement de flux a été enregistré sur un élément existant\n"
            "  - DISPOSE — Un actif a été éliminé (lié au Registre de disposition)\n"
            "  - DELETE — Une entité a été supprimée définitivement\n"
            "  - LOGIN / LOGOUT — Événements d'authentification\n"
            "- Type d'entité — Le type d'objet concerné (Actif de connaissance, Processus, Suggestion, etc.)\n"
            "- ID d'entité — L'identifiant numérique de l'entité affectée\n"
            "- Notes — Détails structurés de l'événement (souvent au format JSON pour des audits lisibles par machine)\n\n"
            "Filtres :\n"
            "- Entité — Limiter à un type d'entité\n"
            "- Acteur — Limiter aux actions d'un utilisateur\n"
            "- Plage — 24 dernières heures / 7 derniers jours / 30 derniers jours / 90 derniers jours / Personnalisé\n"
            "- Recherche — Recherche en texte intégral dans les Notes\n\n"
            "Utilisez « Appliquer » pour exécuter la requête filtrée et « Charger plus » pour paginer les résultats plus anciens. "
            "Cliquez sur « Voir les détails » sur n'importe quelle ligne pour voir la charge utile complète des Notes formatée pour la lisibilité.\n\n"
            "Conservation :\n"
            "Les entrées du Journal d'audit sont conservées selon la politique définie à l'Annexe E §3 — minimum 5 ans "
            "pour les événements impliquant des actifs classifiés Confidentiels ou Restreints, 1 an pour les autres. "
            "Les anciennes entrées sont archivées plutôt que supprimées."
        ),
        # Administration v2 — Settings help (FR)
        'administration.v2.help.settings.title': 'À propos des Paramètres',
        'administration.v2.help.settings.body': (
            'Le Centre de contrôle des paramètres configure l’apparence et le comportement de la plateforme. Cinq catégories :\n\n'
            "- Thème et Couleur — Choisissez le mode clair ou sombre, sélectionnez un thème Bootstrap de base "
            "(flatly, darkly, etc.), définissez la couleur d'accentuation, et activez le contraste élevé pour "
            "l'accessibilité. L'aperçu en direct sur la droite montre les modifications avant Appliquer ou Enregistrer.\n\n"
            "- Typographie — Famille de polices, échelle de taille et hauteur de ligne pour toute l'application.\n\n"
            "- Tableaux — Bandes de lignes par défaut, visibilité des grilles et redimensionnement automatique des "
            "colonnes pour tous les tableaux.\n\n"
            "- Mise en page — Marge intérieure, état par défaut de la barre latérale (réduite/étendue) et largeur "
            "maximale du contenu.\n\n"
            "- Avancé — Cache, télémétrie et bascules développeur. À utiliser avec précaution.\n\n"
            "Boutons d'action :\n"
            "- Appliquer — Appliquer les paramètres actuels à l'application en cours sans enregistrer (comportement "
            "d'aperçu sur les écrans réels)\n"
            "- Enregistrer — Persister les paramètres actuels comme nouvelle valeur par défaut\n"
            "- Réinitialiser aux valeurs par défaut — Rétablir toutes les catégories aux valeurs d'usine (avec confirmation)\n"
            "- Annuler — Annuler les modifications non enregistrées depuis le dernier Enregistrement\n\n"
            "L'indicateur « Enregistré » en bas à droite confirme la persistance des modifications."
        ),
        # Administration v2 — Disposal help (FR)
        'administration.v2.help.disposal.title': 'À propos du Registre de disposition',
        'administration.v2.help.disposal.body': (
            "Le Registre de disposition enregistre chaque disposition formelle d'un actif de connaissance, fournissant "
            "la piste d'audit exigée par l'Annexe D §4 (Conservation et disposition).\n\n"
            "Chaque entrée comporte :\n"
            "- ID — Identifiant unique de l'enregistrement de disposition\n"
            "- Titre de l'actif — L'actif disposé (instantané du titre au moment de la disposition)\n"
            "- Version — Version disposée (afin que plusieurs versions disposées restent traçables)\n"
            "- Motif — Raison de la disposition (par ex. « Remplacé par une nouvelle SOP », « Information plus exacte », « Processus retiré »)\n"
            "- Date — Quand la disposition a été approuvée\n"
            "- Approbateur — Qui a autorisé la disposition\n"
            "- Notes — Contexte facultatif (par ex. référence à l'actif de remplacement)\n\n"
            "Pourquoi c'est important :\n"
            "Les connaissances qui deviennent obsolètes, inexactes ou remplacées doivent être formellement retirées — "
            "mais l'enregistrement historique de ce qui a été disposé et pourquoi doit persister. Les auditeurs vérifient "
            "les deux : que le contenu obsolète est supprimé ET que la trace de suppression est complète. Supprimer "
            "sans entrée au Registre de disposition serait une lacune de gouvernance.\n\n"
            "Ajoutez de nouvelles entrées lorsque :\n"
            "- Des retraits en masse se produisent (par ex. migration d'anciennes SOP)\n"
            "- Des éléments sont supprimés pour des raisons de conformité\n"
            "- Des remplacements versionnés remplacent des versions plus anciennes"
        ),
        # Administration v2 — Security help (FR)
        'administration.v2.help.security.title': 'À propos de la Sécurité',
        'administration.v2.help.security.body': (
            "L'onglet Sécurité expose deux types distincts d'enregistrements de sécurité :\n\n"
            "Journal d'accès :\n"
            "Suit chaque événement d'accès aux actifs classifiés (Confidentiel / Restreint). Chaque entrée affiche "
            "Horodatage, Acteur, Type d'actif, ID d'actif, Classification, et Action (consulter / télécharger / modifier). "
            "Filtrez par Acteur ou Classification pour enquêter sur des modèles d'accès spécifiques. Il s'agit d'une "
            "preuve requise pour ISO 27001 §A.9 (Contrôle d'accès) et §A.12.4 (Journalisation).\n\n"
            "Journal de traitement juridique :\n"
            "Enregistre les décisions de divulgation formelles pour les demandes juridiques ou réglementaires (contexte "
            "secteur public marocain : demandes équivalentes au FOIA des fonctionnaires, enquêtes judiciaires, enquêtes "
            "de conformité). Chaque entrée comporte :\n"
            "- Actif et Version — Ce qui a été demandé\n"
            "- Décision — Divulgation totale / Divulgation partielle / Aucune divulgation\n"
            "- Base juridique — L'article ou la réglementation cité\n"
            "- Caviardé — Si des caviardages ont été appliqués\n"
            "- Décidé par — Le responsable qui a approuvé la décision\n"
            "- Date — Quand la décision a été enregistrée\n\n"
            "Pourquoi les deux :\n"
            "Le Journal d'accès répond à « Qui a vu quoi ? » (passif). Le Journal de traitement juridique répond à "
            "« Qu'avons-nous officiellement publié en réponse à une demande légale ? » (décision active). Les deux "
            "alimentent les preuves de l'Annexe E §5 (Confidentialité et juridique)."
        ),
        # Administration v2 — Employees help (FR)
        'administration.v2.help.employees.title': 'À propos des Employés',
        'administration.v2.help.employees.body': (
            "L'onglet Employés gère tous les comptes utilisateurs du système. Chaque employé possède :\n\n"
            "Identité :\n"
            "- Nom — Nom d'affichage présenté dans toute l'application\n"
            "- Poste — Titre du poste (par ex. « Analyste senior », « Chef de département »)\n"
            "- Département — Unité organisationnelle (RH, IT, Conformité, Qualité, Opérations)\n"
            "- Institution — Organisation parente (Ministère de l'Éducation, Ministère de la Justice, etc.)\n\n"
            "Accès :\n"
            "- Rôle — Rôle système déterminant les permissions par défaut :\n"
            "  - Lecteur — Accès en lecture seule au contenu non classifié\n"
            "  - Éditeur — Peut créer et modifier des Brouillons et soumettre pour révision\n"
            "  - Réviseur — Peut valider les éléments de sa file d'attente de validation\n"
            "  - Administrateur — Accès système complet\n"
            "- Groupes d'accès — Liste séparée par virgules des groupes d'accès qui accordent des permissions "
            "supplémentaires sur du contenu classifié spécifique\n\n"
            "Comment fonctionne le RBAC :\n"
            "Permissions effectives d'un utilisateur = permissions de base du rôle ∪ permissions accordées par ses "
            "groupes d'accès. Ainsi, un Lecteur dans le groupe « RH Confidentiel » peut lire le contenu confidentiel "
            "RH même si son rôle seul ne le permettrait pas.\n\n"
            "Opérations :\n"
            "- Ajouter — Créer un nouvel employé avec le formulaire ci-dessous\n"
            "- Mettre à jour — Modifier l'enregistrement de l'employé sélectionné\n"
            "- Supprimer — Retirer un employé (administrateur uniquement ; ne peut pas supprimer l'administrateur d'amorçage)\n"
            "- Actualiser — Recharger le tableau\n\n"
            "Note : L'Administrateur initial (ID 1) est le compte d'amorçage du système et ne peut pas être modifié ou "
            "supprimé. Il existe uniquement pour assurer un accès de récupération si tous les autres administrateurs sont retirés."
        ),
        # Administration v2 — Notes column help (FR)
        'administration.v2.help.notes_column.title': 'À propos de la colonne Notes',
        'administration.v2.help.notes_column.body': (
            "La colonne Notes contient des détails d'événement structurés, souvent au format JSON pour une analyse "
            "judiciaire d'audit lisible par machine.\n\n"
            "Modèles de Notes courants :\n"
            "- Événements de disposition : « Disposed: <motif> » (texte brut)\n"
            "- Événements de changement de statut : « <statut_initial> → <statut_final> » (texte brut)\n"
            "- Événements d'élément : '{\"event_type\": \"<événement>\", \"from_status\": \"<ancien>\", \"to_status\": \"<nouveau>\"}' (JSON)\n"
            "- Événements de promotion : '{\"event_type\": \"Promotion Decision\", ...}' (JSON)\n\n"
            "Cliquez sur « Voir les détails » sur n'importe quelle ligne pour voir la charge utile complète des Notes "
            "formatée pour la lisibilité — c'est la méthode recommandée pour lire les entrées JSON complexes plutôt "
            "que de faire défiler la cellule tronquée du tableau."
        ),
        # Administration v2 — entity type display labels (FR)
        'administration.v2.entity.knowledge_asset': 'Actif de connaissance',
        'administration.v2.entity.process': 'Processus',
        'administration.v2.entity.km_feedback_entry': 'Entrée de suggestion',
        'administration.v2.entity.km_feedback_promotion': 'Promotion de suggestion',
        'administration.v2.entity.km_improvement_action': "Action d'amélioration",
        'administration.v2.entity.km_recognition_entry': 'Entrée de reconnaissance',
        'administration.v2.entity.audit_assessment': "Évaluation d'audit",
        'administration.v2.entity.risk_register': 'Registre des risques',
        'administration.v2.entity.knowledge_map': 'Carte des connaissances',
        'administration.v2.entity.strategy': 'Stratégie',
        'administration.v2.entity.objective': 'Objectif',
        'administration.v2.entity.priority_domain': 'Domaine prioritaire',
        'administration.v2.entity.roadmap_milestone': 'Jalon de feuille de route',
        'administration.v2.entity.kpi_target': 'Cible KPI',
        'administration.v2.entity.decision': 'Décision',
        'administration.v2.entity.meeting': 'Réunion',
        'administration.v2.entity.onboarding_item': "Élément d'intégration",
        'administration.v2.entity.contribution_routine': 'Routine de contribution',
        'administration.v2.entity.community': 'Communauté',
        'administration.v2.entity.disposal_record': 'Enregistrement de disposition',
        'administration.v2.entity.access_log': "Journal d'accès",
        'administration.v2.entity.legal_handling': 'Décision de traitement juridique',
        'administration.v2.entity.actor': 'Employé',
        # Administration v2 — misc (FR)
        'administration.v2.bootstrap_protection_banner': "Ceci est le compte d'amorçage du système et ne peut pas être modifié.",
        'administration.v2.btn.copy_to_clipboard': 'Copier dans le presse-papiers',
        'administration.v2.view_details_title': "Détails de l'entrée du journal d'audit",
        # Administration v2 chunk 2 — Disposal action bar + dialog (FR)
        'administration.v2.btn.new_disposal': 'Nouvelle entrée de disposition',
        'administration.v2.btn.open_disposal': 'Ouvrir la disposition',
        'administration.v2.btn.edit_disposal': 'Modifier la disposition',
        'administration.v2.confirm.edit_disposal': (
            "La modification d'un enregistrement de disposition change la piste d'audit. Continuer ?"
        ),
        'administration.v2.disposal.field.asset': 'Actif :',
        'administration.v2.disposal.field.approver': 'Approbateur :',
        'administration.v2.disposal.field.asset_id': "ID de l'actif (lié)",
        'administration.v2.disposal.validation.asset_required': 'Sélectionnez un actif à disposer.',
        'administration.v2.disposal.validation.reason_required': 'Motif requis.',
        'administration.v2.disposal.reason.replaced': 'Remplacé par une nouvelle PON',
        'administration.v2.disposal.reason.inaccurate': "Information n'est plus exacte",
        'administration.v2.disposal.reason.retired': 'Processus retiré',
        'administration.v2.disposal.reason.compliance': 'Exigence de conformité',
        'administration.v2.disposal.reason.other': 'Autre — préciser',
        # Administration v2 chunk 2 — Legal handling action bar + close menu (FR)
        'administration.v2.btn.open_decision': 'Ouvrir la décision',
        'administration.v2.btn.edit_decision': 'Modifier la décision',
        'administration.v2.btn.close_decision': 'Clôturer',
        'administration.v2.confirm.edit_decision': (
            "La modification d'une décision de traitement juridique change la piste d'audit. Continuer ?"
        ),
        'administration.v2.legal.status.active': 'Active',
        'administration.v2.legal.status.superseded': 'Remplacée',
        'administration.v2.legal.status.withdrawn': 'Retirée',
        'administration.v2.legal.field.status': 'Statut',
        'administration.v2.legal.field.status_rationale': 'Justification du statut',
        'administration.v2.legal.close.dialog.title': 'Définir le statut de la décision',
        'administration.v2.legal.close.dialog.prompt': 'Justification optionnelle (laisser vide pour ignorer) :',
        # Administration v2 chunk 2 — Access Log range filter + pagination (FR)
        'administration.v2.access_log.range_label': 'Période :',
        'administration.v2.access_log.from': 'De :',
        'administration.v2.access_log.to': 'À :',
        'administration.v2.access_log.range.24h': 'Dernières 24 heures',
        'administration.v2.access_log.range.7d': '7 derniers jours',
        'administration.v2.access_log.range.30d': '30 derniers jours',
        'administration.v2.access_log.range.90d': '90 derniers jours',
        'administration.v2.access_log.range.custom': 'Personnalisé',
        'administration.v2.btn.load_more': 'Charger plus',
        # Administration v2 chunk 2 — Access Groups (Employees tab, FR)
        'administration.v2.access_groups.label': "Groupes d'accès",
        'administration.v2.access_groups.empty': "Aucun groupe d'accès défini pour le moment.",
        'administration.v2.access_groups.tooltip.default': (
            "Accorde un accès en lecture supplémentaire aux éléments associés à ce groupe."
        ),
        'administration.v2.access_groups.help.title': "À propos des groupes d'accès",
        'administration.v2.access_groups.help.body': (
            "Les groupes d'accès accordent des autorisations supplémentaires sur des contenus classifiés "
            "spécifiques, en plus du rôle de base de l'utilisateur.\n\n"
            'Calcul des autorisations effectives :\n'
            "Un utilisateur peut accéder à un élément classifié SI :\n"
            '- Son rôle inclut la permission requise, OU\n'
            "- Il appartient à un groupe d'accès qui inclut cette permission\n\n"
            'Exemple :\n'
            "Un utilisateur avec le rôle 'Lecteur' (lecture seule sur le contenu non classifié) ajouté au groupe "
            "'Confidentiel RH' obtient un accès en lecture aux éléments Confidentiels RH — sans devenir Éditeur ou Administrateur.\n\n"
            'Conseils :\n'
            "- Utilisez les groupes d'accès pour les permissions spécifiques au contenu, pas pour les changements de rôle\n"
            "- Auditez régulièrement la composition des groupes — ajoutez-le à l'ordre du jour de votre revue de gouvernance\n"
            "- Retirer un utilisateur d'un groupe est immédiat ; son accès est révoqué au prochain chargement de page\n"
            "- La table 'access_groups' est configurée par les administrateurs via la base de données ou une sous-page Admin distincte (non implémentée dans cette version)"
        ),
        # Administration v2 chunk 2 — Roles help (Employees tab, FR)
        'administration.v2.roles.help.title': 'À propos des rôles',
        'administration.v2.roles.help.body': (
            'Le champ Rôle attribue un ensemble de permissions de base à l’employé. Quatre rôles existent :\n\n'
            '- Lecteur — Accès en lecture seule aux actifs de connaissance non classifiés, processus et tableaux de bord. '
            'Ne peut pas créer, modifier ni commenter.\n\n'
            '- Éditeur — Peut créer des brouillons de processus et d’actifs de connaissance, modifier ses propres brouillons, '
            'soumettre pour revue. Peut commenter et soumettre des retours.\n\n'
            "- Réviseur — Toutes les permissions de l'Éditeur, plus la possibilité de valider les éléments dans sa file de "
            'validation (Approuver la publication / Demander des modifications). Le Réviseur est généralement assigné par '
            'élément via le champ Validateur, pas par le rôle seul.\n\n'
            '- Administrateur — Accès complet au système, y compris toutes les pages de gouvernance, la page Administration, '
            "la possibilité de gérer les autres employés et les capacités de dérogation.\n\n"
            "Les rôles sont additifs avec les groupes d'accès — voir l'aide des groupes d'accès pour le modèle RBAC complet."
        ),
        'administration.v2.role.viewer': 'Lecteur',
        'administration.v2.role.editor': 'Éditeur',
        'administration.v2.role.reviewer': 'Réviseur',
        'administration.v2.role.admin': 'Administrateur',
        # Administration v2 chunk 2 — empty states (FR)
        'administration.v2.empty.audit_log.title': "Aucune entrée du journal d'audit ne correspond à vos filtres",
        'administration.v2.empty.audit_log.body': (
            'Essayez d’élargir la plage de temps, d’effacer les filtres, ou de chercher d’autres mots-clés.'
        ),
        'administration.v2.empty.disposal.title': 'Aucune disposition enregistrée pour le moment',
        'administration.v2.empty.disposal.body': (
            "Les dispositions sont enregistrées lorsqu'un actif obsolète ou remplacé est formellement retiré. "
            "Cliquez sur 'Nouvelle entrée de disposition' pour en enregistrer une."
        ),
        'administration.v2.empty.access_log.title': "Aucun événement d'accès ne correspond à vos filtres",
        'administration.v2.empty.access_log.body': (
            "Essayez une plage de temps plus large ou effacez les filtres Acteur et Classification."
        ),
        'administration.v2.empty.legal.title': 'Aucune décision de traitement juridique enregistrée',
        'administration.v2.empty.legal.body': (
            "Les décisions sont enregistrées lorsqu'une demande juridique entraîne une décision formelle de divulgation. "
            "Cliquez sur 'Nouvelle entrée' pour en enregistrer une."
        ),
        'administration.v2.empty.employees.title': 'Aucun employé trouvé',
        'administration.v2.empty.employees.body': (
            "C'est inhabituel — le compte Initial Admin devrait toujours être présent. "
            "Exécutez scripts/seed_demo_data_full.py --reset pour restaurer le démarrage."
        ),
        # Administration v2 chunk 2 — framework alignment footers (FR)
        'administration.v2.framework_note.audit_log': (
            'Cadre de référence : ISO 27001 §A.12.4 (Journalisation et surveillance) ; '
            'ISO 30401 §9.1 (surveillance, mesure, analyse, évaluation). '
            'Conservation : 5 ans pour les événements sur les actifs classifiés Confidentiel/Restreint ; '
            '1 an sinon (Annexe E §3).'
        ),
        'administration.v2.framework_note.settings': (
            "Cadre de référence : ISO 27001 §A.12.4 (Journalisation des événements) "
            "— les modifications de paramètres sont enregistrées dans le journal d'audit ; "
            "ISO 9001 §7.5.3 (Maîtrise des informations documentées). "
            "Utilisez l'aperçu en direct pour vérifier les modifications avant de sauvegarder."
        ),
        'administration.v2.framework_note.disposal': (
            'Cadre de référence : Annexe D §4 (Conservation et disposition) ; '
            'ISO 9001 §7.5.3 (Maîtrise des informations documentées). '
            'Chaque disposition doit avoir un approbateur et un motif enregistrés.'
        ),
        'administration.v2.framework_note.security': (
            "Cadre de référence : ISO 27001 §A.9 (Contrôle d'accès), §A.12.4 (Journalisation) ; "
            'ISO 30401 §7.5 (maîtrise des informations documentées) ; '
            'Annexe E §5 (Confidentialité et juridique).'
        ),
        'administration.v2.framework_note.employees': (
            'Cadre de référence : ISO 30401 §7.1 (Ressources), §7.2 (Compétence) ; '
            "ISO 27001 §A.9.2 (Gestion des accès utilisateur). "
            "Rôle + Groupe d'accès implémentent ensemble le modèle RBAC défini dans l'Annexe A §2."
        ),
        # Administration v2 chunk 2 — common hints (FR)
        'administration.v2.hint.select_to_act': 'Sélectionnez une ligne pour agir.',
        'administration.v2.hint.select_decision': 'Sélectionnez une décision pour agir.',
        # Administration v2 — Settings polish (per-category help popups, FR)
        # PART 6: friendly labels with technical names in parens for searchability.
        'administration.v2.settings.help.theme.title': "À propos de l'apparence",
        'administration.v2.settings.help.theme.body': (
            "Apparence contrôle l'apparence de l'application : arrière-plan clair ou sombre, le style "
            "prédéfini sous-jacent, votre couleur d'accent, et le contraste renforcé orienté accessibilité.\n\n"
            'Arrière-plan (nom technique : Mode) :\n'
            '- Clair — Arrière-plans blancs/neutres avec texte foncé. Idéal pour les environnements lumineux.\n'
            '- Sombre — Arrière-plans foncés avec texte clair. Plus reposant pour les yeux dans les environnements '
            "peu éclairés ; réduit la luminosité globale de l'écran.\n\n"
            'Style prédéfini (nom technique : Thème Bootstrap) :\n'
            'ProcessKMS utilise ttkbootstrap, qui fournit plusieurs thèmes de couleur/style prédéfinis. Chaque '
            'style prédéfini définit la palette de base des boutons, en-têtes et bordures. Exemples :\n'
            '- flatly — Net, moderne, légèrement atténué (clair par défaut)\n'
            '- darkly — Variante sombre moderne\n'
            '- cosmo — Lumineux, contraste élevé\n'
            '- lumen — Pastels doux\n'
            '- journal — Style éditorial\n\n'
            "Choisissez un style prédéfini adapté à votre environnement. L'aperçu en direct sur la droite montre "
            "le style choisi en action.\n\n"
            "Couleur d'accent (nom technique : Accent) :\n"
            "La couleur d'accent met en évidence les actions principales (boutons Enregistrer, onglets actifs, "
            "badges de statut). Choisissez une couleur qui contraste bien avec l'arrière-plan choisi et qui "
            "s'aligne avec l'identité de votre organisation. Utilisez la palette prédéfinie ou cliquez sur "
            "Personnalisée... pour choisir une autre couleur.\n\n"
            "Contraste renforcé pour l'accessibilité (nom technique : Contraste élevé) :\n"
            "Un mode d'accessibilité dédié qui augmente le contraste du texte, épaissit les bordures et améliore "
            "la visibilité de l'anneau de focus. Recommandé pour les utilisateurs malvoyants ou dans les "
            "environnements sujets aux reflets. Affecte toute l'application, pas seulement cette page."
        ),
        'administration.v2.settings.help.typography.title': 'À propos du texte',
        'administration.v2.settings.help.typography.body': (
            "Texte contrôle les polices et le dimensionnement pour toute l'application.\n\n"
            'Police (nom technique : Police de caractères) :\n'
            "La police de base utilisée pour tout le texte. Par défaut « Segoe UI » sous Windows. Autres choix "
            "courants : Inter, Roboto, Helvetica. Privilégiez les polices système pour le rendu le plus rapide.\n\n"
            'Taille du texte (nom technique : Taille de police de base) :\n'
            "La taille utilisée pour le texte du corps et les étiquettes de formulaire. Plage : 9 à 16 pixels. "
            "Recommandé : 11 à 13 pixels pour les écrans de bureau. Les tailles plus grandes améliorent la "
            "lisibilité sur les écrans haute résolution ; les tailles plus petites condensent plus d'informations.\n\n"
            "Taille des titres (nom technique : Échelle des en-têtes) :\n"
            "Combien les titres sont plus grands que le texte normal. Trois options :\n"
            "- Subtil (1,10) — Titres à peine plus grands ; hiérarchie aplatie\n"
            "- Standard (1,15) — Équilibre par défaut\n"
            "- Marqué (1,30) — Hiérarchie visuelle forte pour les longs documents\n\n"
            'Police pour code et données (nom technique : Police à chasse fixe) :\n'
            "Utilisée pour le contenu technique comme les détails du journal d'audit. Par défaut « Consolas ». "
            "Autres choix : Cascadia Code, Fira Code, Source Code Pro."
        ),
        'administration.v2.settings.help.tables.title': 'À propos des listes et tableaux',
        'administration.v2.settings.help.tables.body': (
            "Listes et tableaux contrôle l'apparence et la densité de tous les tableaux de données à travers "
            "l'application — File de validation, Liste des actifs de connaissance, Journal d'audit, chaque onglet "
            "avec un tableau.\n\n"
            'Taille du texte des lignes (nom technique : Taille de police du tableau) :\n'
            "La taille du texte dans les lignes du tableau. Plage : 9 à 14 pixels. Les valeurs plus petites vous "
            "permettent de voir plus de lignes à la fois ; les valeurs plus grandes sont plus faciles à lire.\n\n"
            "Taille des en-têtes de colonnes (nom technique : Taille de police d'en-tête) :\n"
            "La taille du texte des en-têtes de colonnes. Habituellement 1 à 2 pixels plus grande que le texte "
            "des lignes pour la hiérarchie visuelle.\n\n"
            'Espacement des lignes (nom technique : Hauteur de ligne) :\n'
            "L'espace vertical par ligne. Plage : 18 à 36 pixels. Les lignes plus hautes sont plus faciles à "
            "cliquer et à lire ; les lignes plus courtes affichent plus de données à la fois.\n\n"
            "Alterner la couleur des lignes pour faciliter la lecture (nom technique : Ombrage de lignes alternées) :\n"
            "Lorsqu'activé, une ligne sur deux a une teinte d'arrière-plan subtile, facilitant le balayage des "
            "tableaux larges. Recommandé pour les tableaux à nombreuses colonnes.\n\n"
            'Afficher les bordures de cellules (nom technique : Quadrillage) :\n'
            "Lorsqu'activé, des lignes horizontales et verticales séparent chaque cellule. Utile pour les données "
            "très denses ; peut sembler encombré pour les tableaux plus simples. Recommandé désactivé pour un "
            "usage typique."
        ),
        'administration.v2.settings.help.layout.title': 'À propos de la fenêtre et de la barre latérale',
        'administration.v2.settings.help.layout.body': (
            "Fenêtre et barre latérale contrôle la structure de la page : largeur de la barre latérale, "
            "visibilité des libellés et comportement de restauration de session.\n\n"
            'Largeur de la barre latérale :\n'
            "La largeur de la barre de navigation gauche en pixels. Plage : 180 à 320 pixels. Les barres latérales "
            "plus larges affichent des noms de pages plus longs ; les plus étroites laissent plus d'espace au "
            "contenu de la page.\n\n"
            'Masquer les libellés de la barre latérale (icônes uniquement) (nom technique : Barre latérale compacte) :\n'
            "Lorsqu'activée, seules les icônes sont affichées dans la barre latérale (pas de libellés). Le "
            "survol révèle le nom de la page. Économise un espace horizontal significatif sur les petits écrans.\n\n"
            'Rouvrir la dernière page au démarrage (nom technique : Restaurer la dernière page au démarrage) :\n'
            "Lorsqu'activée, l'application rouvre sur la même page qu'à la fermeture. Désactivez pour toujours "
            "démarrer sur le tableau de bord.\n\n"
            'Mémoriser la taille et la position de la fenêtre (nom technique : Restaurer la taille/position de la '
            'dernière fenêtre) :\n'
            "Lorsqu'activée, l'application mémorise les dimensions et la position d'écran entre les sessions. "
            "Désactivez pour utiliser les valeurs système par défaut à chaque lancement."
        ),
        'administration.v2.settings.help.advanced.title': "À propos de la langue et de l'espacement",
        'administration.v2.settings.help.advanced.body': (
            "Langue et espacement contrôle la langue, la densité d'espacement, la taille des boutons et la "
            "taille des icônes.\n\n"
            "Langue (nom technique : Langue de l'interface) :\n"
            "La langue utilisée pour la navigation, les libellés, les fenêtres contextuelles et tout le texte de "
            "l'interface. Actuellement, l'anglais et le français sont entièrement pris en charge. Le changement "
            "de langue prend effet immédiatement pour le texte statique ; certains contenus dynamiques peuvent "
            "nécessiter un redémarrage de l'application.\n\n"
            'Espacement (nom technique : Densité) :\n'
            "L'espace vertical entre les éléments (champs de formulaire, éléments de liste, sous-sections).\n"
            "- Serré — Espacement serré ; affiche plus de contenu à l'écran\n"
            '- Standard — Équilibré (par défaut)\n'
            '- Spacieux — Espacement généreux ; plus reposant pour les longues sessions\n\n'
            'Taille des boutons :\n'
            '- Petit — Actions secondaires serrées\n'
            '- Standard — Boutons standards (par défaut)\n'
            '- Grand — Actions principales mises en avant\n\n'
            "Taille des icônes (nom technique : Échelle des icônes) :\n"
            "La taille des icônes dans toute l'application (barre latérale, onglets, boutons d'action).\n"
            '- Petit — Subtil, moins attirant\n'
            '- Standard — Par défaut\n'
            "- Grand — Plus visible ; plus facile à reconnaître d'un coup d'œil\n\n"
            "Utilisez Serré + Petit si vous avez un petit écran ou souhaitez une densité d'information "
            "maximale. Utilisez Spacieux + Grand pour l'accessibilité ou les contextes de présentation."
        ),
        # Administration v2 — Settings polish (units, scale anchors, options, FR)
        'administration.v2.settings.unit.px': 'px',
        'administration.v2.settings.scale.density': 'Compact ← Normal → Confortable',
        'administration.v2.settings.scale.button_size': 'Petit ← Normal → Grand',
        'administration.v2.settings.scale.icon_scale': 'Petit ← Normal → Grand',
        'administration.v2.settings.option.compact': 'Compact',
        'administration.v2.settings.option.normal': 'Normal',
        'administration.v2.settings.option.comfortable': 'Confortable',
        'administration.v2.settings.option.small': 'Petit',
        'administration.v2.settings.option.large': 'Grand',
        # Administration v2 — Settings polish (action bar, indicators, FR)
        'administration.v2.settings.btn.reset_category': 'Réinitialiser la catégorie',
        'administration.v2.settings.btn.reset_all': 'Réinitialiser toutes les catégories',
        'administration.v2.settings.confirm.reset_all': (
            'Réinitialiser les 5 catégories de paramètres aux valeurs par défaut ? Cette action est irréversible.'
        ),
        'administration.v2.settings.indicator.saved': 'Enregistré',
        'administration.v2.settings.indicator.unsaved': 'Modifications non enregistrées',
        # Administration v2 — Settings polish (search box, FR)
        'administration.v2.settings.search.placeholder': 'Rechercher dans les paramètres...',
        'administration.v2.settings.search.found_in': 'Trouvé dans : {category} ({field})',
        # Administration v2.settings — friendly category names (PART 1, FR)
        'administration.v2.settings.category.look_and_feel': 'Apparence',
        'administration.v2.settings.category.text': 'Texte',
        'administration.v2.settings.category.lists_tables': 'Listes et tableaux',
        'administration.v2.settings.category.window_sidebar': 'Fenêtre et barre latérale',
        'administration.v2.settings.category.language_spacing': 'Langue et espacement',
        # Administration v2.settings — friendly field labels (PART 1, FR)
        'administration.v2.settings.field.background': 'Arrière-plan',
        'administration.v2.settings.field.style_preset': 'Style prédéfini',
        'administration.v2.settings.field.style_preset_sub': "Palettes de couleurs prédéfinies pour toute l'application",
        'administration.v2.settings.field.highlight_color': "Couleur d'accent",
        'administration.v2.settings.field.stronger_contrast': "Contraste renforcé pour l'accessibilité",
        'administration.v2.settings.field.stronger_contrast_sub': 'Augmente la visibilité du texte et des bordures pour les utilisateurs malvoyants',
        'administration.v2.settings.field.font': 'Police',
        'administration.v2.settings.field.text_size': 'Taille du texte',
        'administration.v2.settings.field.heading_size': 'Taille des titres',
        'administration.v2.settings.field.code_font': 'Police pour code et données',
        'administration.v2.settings.field.code_font_sub': "Utilisée pour le contenu technique comme les détails du journal d'audit",
        'administration.v2.settings.field.row_text_size': 'Taille du texte des lignes',
        'administration.v2.settings.field.column_heading_size': 'Taille des en-têtes de colonnes',
        'administration.v2.settings.field.row_spacing': 'Espacement des lignes',
        'administration.v2.settings.field.stripe_rows': 'Alterner la couleur des lignes pour faciliter la lecture',
        'administration.v2.settings.field.show_borders': 'Afficher les bordures de cellules',
        'administration.v2.settings.field.hide_sidebar_labels': 'Masquer les libellés de la barre latérale (icônes uniquement)',
        'administration.v2.settings.field.reopen_last_page': 'Rouvrir la dernière page au démarrage',
        'administration.v2.settings.field.remember_window': 'Mémoriser la taille et la position de la fenêtre',
        'administration.v2.settings.field.language': 'Langue',
        'administration.v2.settings.field.spacing': 'Espacement',
        'administration.v2.settings.field.button_size': 'Taille des boutons',
        'administration.v2.settings.field.icon_size': 'Taille des icônes',
        # Administration v2.settings — spacing/size option values (PART 1, FR)
        'administration.v2.settings.option.tight': 'Serré',
        'administration.v2.settings.option.standard': 'Standard',
        'administration.v2.settings.option.spacious': 'Spacieux',
        'administration.v2.settings.option.subtle': 'Subtil',
        'administration.v2.settings.option.bold': 'Marqué',
        # Administration v2.settings — Show advanced names toggle (FR)
        'administration.v2.settings.show_advanced_names': 'Afficher les noms techniques',
        # Administration v2.settings — inline ⓘ help popups (PART 3, FR)
        'administration.v2.settings.inline_help.style_preset.title': 'À propos des styles prédéfinis',
        'administration.v2.settings.inline_help.style_preset.body': (
            "Un style prédéfini est une palette de couleurs préconçue pour toute l'application — arrière-plans, "
            "boutons, en-têtes et bordures, tous coordonnés. Choisissez-en un selon votre environnement : "
            "« Flatly » est un style clair et épuré, « Darkly » est un style sombre moderne, « Cosmo » est "
            "lumineux et à fort contraste. Survolez chaque option dans l'aperçu en direct pour voir le rendu."
        ),
        'administration.v2.settings.inline_help.highlight_color.title': "À propos de la couleur d'accent",
        'administration.v2.settings.inline_help.highlight_color.body': (
            "La couleur d'accent est utilisée pour les actions principales — le bouton Enregistrer, les "
            "onglets actifs, les badges de statut. Choisissez une couleur qui contraste bien avec votre "
            "arrière-plan et qui reflète l'identité de votre organisation."
        ),
        'administration.v2.settings.inline_help.stronger_contrast.title': 'À propos du contraste renforcé',
        'administration.v2.settings.inline_help.stronger_contrast.body': (
            "Le contraste renforcé augmente la visibilité du texte, épaissit les bordures et intensifie les "
            "indicateurs de focus. Recommandé pour les utilisateurs malvoyants ou les environnements sujets "
            "aux reflets. Il ne change pas les couleurs, seulement leur intensité."
        ),
        'administration.v2.settings.inline_help.heading_size.title': 'À propos de la taille des titres',
        'administration.v2.settings.inline_help.heading_size.body': (
            "La taille des titres contrôle à quel point les titres sont plus grands que le texte normal. "
            "« Subtil » rend les titres à peine plus grands ; « Marqué » les rend beaucoup plus grands. "
            "Choisissez « Marqué » pour une hiérarchie visuelle plus marquée dans les longs documents."
        ),
        'administration.v2.settings.inline_help.spacing.title': "À propos de l'espacement",
        'administration.v2.settings.inline_help.spacing.body': (
            "L'espacement contrôle les écarts entre les éléments comme les champs de formulaire et les "
            "boutons. « Serré » affiche plus à l'écran ; « Spacieux » est plus reposant pendant les longues "
            "sessions."
        ),
        # Administration v2.settings — color picker labels (PART 2, FR)
        'administration.v2.settings.color_picker.preset_label': 'Couleurs prédéfinies',
        'administration.v2.settings.color_picker.custom': 'Personnalisée...',
        'administration.v2.settings.color_picker.current': 'Actuelle :',
        # Administration v2.settings — live preview labels (PART 4, FR)
        'administration.v2.settings.preview.sidebar_width_label': 'Largeur de la barre latérale : {n} px',
        'administration.v2.settings.preview.reduced_note': "(réduit pour l'aperçu)",
        'administration.v2.settings.preview.spacing_row': 'Espacement : {value}',
        'administration.v2.settings.preview.button_size_row': 'Taille des boutons : {value}',
        'administration.v2.settings.preview.icon_size_row': 'Taille des icônes : {value}',
    },
}


STATUS_KEY_BY_CODE = {
    'Draft': 'status.draft',
    'Under Review': 'status.under_review',
    'Published': 'status.published',
    'Superseded': 'status.superseded',
    'Retired': 'status.retired',
    'Active': 'status.active',
    'Archived': 'status.archived',
    'Pending Review': 'status.pending_review',
    'Accepted into Audit Backlog': 'status.accepted_audit_backlog',
}

ROLE_KEY_BY_CODE = {
    'Admin': 'role.admin',
    'Editor': 'role.editor',
    'Reviewer': 'role.reviewer',
    'Viewer': 'role.viewer',
}


@dataclass
class Localizer:
    language: str = DEFAULT_LANGUAGE
    fallback_language: str = DEFAULT_LANGUAGE

    def set_language(self, language: str) -> None:
        lang = (language or '').strip().lower()
        self.language = lang if lang in SUPPORTED_LANGUAGES else self.fallback_language

    def tr(self, key: str, default: str | None = None, **kwargs) -> str:
        current = TRANSLATIONS.get(self.language, {})
        fallback = TRANSLATIONS.get(self.fallback_language, {})
        template = current.get(key) or fallback.get(key)
        if template is None:
            template = default if default is not None else key
        if kwargs:
            try:
                return template.format(**kwargs)
            except Exception:
                return template
        return template

    def tr_status(self, code: str) -> str:
        key = STATUS_KEY_BY_CODE.get(code)
        return self.tr(key, default=code) if key else code

    def tr_role(self, code: str) -> str:
        key = ROLE_KEY_BY_CODE.get(code)
        return self.tr(key, default=code) if key else code
