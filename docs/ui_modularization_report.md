# UI Modularization Refactor Report

## Previous state (before this pass)
- `ui.py` was **6,517 lines** and still contained the full Model stack.
- Remaining hotspot inside `ui.py` included:
  - Model page notebook wiring
  - Employees tab implementation
  - Process Form implementation
  - Knowledge Assets implementation
  - Capture Wizard implementation
  - Process Wizard implementation

## What this pass changed (Model Stack Extraction + Shell Slimming)

### 1) Introduced `pages/model/` package
Created dedicated Model package and split responsibilities by section:

```text
pages/model/
  __init__.py
  page.py
  employees_section.py
  process_form_section.py
  knowledge_assets_section.py
  capture_wizard_section.py
  process_wizard_section.py
```

### 2) Extracted Model page notebook orchestration out of `ui.py`
Moved Model page/tab wiring logic into `pages/model/page.py`:
- Model notebook build
- role-aware Model tab registration
- tab change handling
- Model tab refresh dispatch

### 3) Extracted Model section implementations out of `ui.py`
Moved section stacks into dedicated modules:
- `employees_section.py`: Employees tab build/refresh/actions
- `process_form_section.py`: Process Form build, list/detail logic, task sequence handling, process lifecycle actions
- `knowledge_assets_section.py`: KA/ADR list/detail, status transitions, feedback hooks
- `capture_wizard_section.py`: Capture Wizard UI and flow
- `process_wizard_section.py`: Process Wizard UI and flow

### 4) Rewired shell composition
`ProcessKMSApp` now composes dedicated Model mixins from `pages/model/` and keeps shell/navigation orchestration in `ui.py`.

## Size impact
- `ui.py` before this pass: **6,517 lines**
- `ui.py` after this pass: **2,826 lines**
- Net reduction: **3,691 lines moved out of `ui.py`**

## Boundary hygiene in new Model modules
- New `pages/model/*` modules use **explicit imports only**.
- No wildcard imports were used in newly added Model modules.

## What remains in `ui.py` (intentionally, for now)
- App shell/bootstrap/theme/settings orchestration
- Sidebar/navigation/role-switch orchestration
- Shell-level page opening and refresh scheduling
- Cross-page helpers not limited to Model

## Next recommended phase
1. Stabilize and refine Model boundaries (further reduce implicit `self` contracts where practical).
2. Split `database.py` into domain repositories/services (process, assets, queues, timeline/evidence).
3. Reduce wildcard imports in older non-Model page mixins (`pages/*.py`) as a follow-up hygiene pass.

---

## Shell–DB Decoupling Spine (current pass)

### Why this phase
This pass starts the structural spine identified in the architecture audit: decouple high-impact UI/page workflow composition from direct broad `database.py` usage by introducing repository and service boundaries.

### Package structure introduced

```text
data/
  __init__.py
  db_core.py
  queue_repo.py
  evidence_repo.py

services/
  __init__.py
  my_work_service.py
  governance_service.py
  evidence_service.py

policy/
  __init__.py
  governance_policy.py
  navigation_policy.py
```

### DB split summary (this pass)
- Introduced `data/db_core.py` as the dedicated DB-core entrypoint (connection + init/migration entry API).
- Introduced repository adapters for queue/review and evidence/timeline access:
  - `data/queue_repo.py`
  - `data/evidence_repo.py`
- `database.py` remains the persistence compatibility surface in this pass; high-impact callers are now rewired through services/repositories instead of directly invoking broad queue/evidence APIs.

### Service layer summary (this pass)
- `services/my_work_service.py`
  - role-adaptive work queue assembly entrypoint: `build_role_work_queues(actor_id, role)`.
- `services/governance_service.py`
  - governance review calendar/snapshot composition entrypoints.
- `services/evidence_service.py`
  - timeline/evidence/export composition entrypoints.

### High-impact rewiring completed
- `pages/my_work_page.py`
  - moved queue acquisition to `services.my_work_service.build_role_work_queues`.
  - removed wildcard imports in this touched module; switched to explicit imports.

### Size snapshot after this pass
- `database.py`: **3,529 lines**
- `ui.py`: **2,824 lines**

### Remaining monolith hotspots
- `database.py` still contains many legacy composition functions and remains a major monolith compatibility surface.
- `ui.py` still carries embedded feature logic beyond pure shell orchestration.
- `pages/model/process_form_section.py` remains a mini-monolith and needs deeper decomposition in a dedicated follow-up.

### Next recommended structural phase
**Database Composition Evacuation**
1. Move queue/review/evidence/export composition bodies out of `database.py` into services/repositories (not only call-site rewiring).
2. Keep `database.py` as a thin compatibility facade, then progressively retire that facade from page/shell imports.
3. Continue thinning `ui.py` by extracting embedded home/reports/process lifecycle logic into page/service modules.

---

## Database Monolith Decomposition + Import Contract Hardening (current pass)

### What changed
- Added a real repository package under `data/repositories/`:
  - `process_repo.py`
  - `task_repo.py`
  - `asset_repo.py`
  - `governance_repo.py`
  - `search_repo.py`
  - `activity_repo.py`
- Added/strengthened service modules:
  - `services/process_service.py`
  - `services/asset_service.py`
  - `services/search_service.py`
  - `services/activity_service.py`
  - `services/admin_service.py`
- Added transitional compatibility contract:
  - `services/database_compat.py`
  - Purpose: remove direct page/shell coupling to `database.py` while preserving behavior during staged migration.

### Import-contract hardening completed in this pass
- Rewired `ui.py` and page/model modules to stop importing `database.py` directly.
- Eliminated direct `database.py` imports in touched shell/page modules.
- Replaced broad direct DB dependencies with service/repository-facing imports via narrowed compatibility contract.

### Resulting structure after this phase
```text
data/
  db_core.py
  queue_repo.py
  evidence_repo.py
  repositories/
    process_repo.py
    task_repo.py
    asset_repo.py
    governance_repo.py
    search_repo.py
    activity_repo.py

services/
  process_service.py
  asset_service.py
  governance_service.py
  my_work_service.py
  evidence_service.py
  search_service.py
  activity_service.py
  admin_service.py
  database_compat.py  (transitional)
```

### Remaining coupling hotspots (honest)
- `database.py` still contains most legacy function bodies; this pass established boundaries and rewired imports first.
- Several legacy page modules still contain non-database wildcard imports (`analysis_utils`, `governance`, `ui_safe`).
- `services/database_compat.py` is intentionally transitional and should be thinned/replaced by direct service imports per page in follow-up passes.

### Transitional wrappers left
- `services/database_compat.py` is a deliberate transition layer to preserve behavior while breaking direct shell/page dependency on `database.py`.
- `database.py` remains compatibility-heavy for now, pending function-body evacuation into repositories.

### Next recommended structural phase
**Database Body Evacuation + Compat Thinning**
1. Move function bodies (not just call sites) from `database.py` into `data/repositories/*` by domain.
2. Reduce `services/database_compat.py` surface and migrate each page to direct service imports.
3. Remove remaining wildcard imports from page modules and lock explicit contracts.

---

## Root Utility + Policy Ownership Migration Pass (current pass)

### Why this phase
Root/package ownership was still ambiguous: policy implementation and most reusable utilities lived at repository root while packages were acting as wrappers. This pass moved real implementation ownership into package locations and rewired imports to canonical paths.

### Canonical ownership changes
- Policy ownership moved to `policy/` as canonical implementation:
  - `policy/governance_policy.py` (real implementation)
  - `policy/navigation_policy.py` (real implementation)
  - `policy/rbac.py` (legacy RBAC compatibility logic relocated from root)
- UI/shared utility ownership moved to package paths:
  - `ui_shared/shared_ui.py`
  - `ui_shared/tokens.py`
  - `ui_shared/forms/process_fields.py`
- UI infrastructure ownership moved under `ui_infra/`:
  - `ui_infra/config.py`
  - `ui_infra/theme_apply.py`
  - `ui_infra/cache.py`
  - `ui_infra/jobs.py`
- Rendering and analytics ownership moved out of root:
  - `rendering/graph.py`
  - `rendering/widgets.py`
  - `analytics/metrics.py`
  - `analytics/kpi.py`
- Workflow/search/tooling/script ownership moved to package paths:
  - `services/workflows/process_wizard.py`
  - `services/search/nlp.py`
  - `devtools/perf.py`
  - `scripts/scenario_seed.py`
  - `scripts/seed_demo_data.py`
  - `scripts/reset_demo_data.py`

### New package roots introduced
```text
ui_shared/
ui_shared/forms/
analytics/
rendering/
services/workflows/
services/search/
scripts/
devtools/
```

### Import contract updates
- Rewired shell/pages/tests/helpers to canonical package imports (examples):
  - `from policy.governance_policy import ...`
  - `from policy.navigation_policy import ...`
  - `from ui_shared.tokens import ...`
  - `from ui_infra.config import ...`
  - `from rendering.graph import ...`
  - `from analytics.metrics import ...`
- Removed package-wrapper-over-root anti-pattern in `policy/`; package now owns implementation.

### Root reduction outcome
- Root Python files before this pass: **25**
- Root Python files after this pass: **4**
- Remaining root Python files:
  - `app.py` (entrypoint)
  - `ui.py` (intentional shell holdout)
  - `database.py` (intentional monolith holdout for later decomposition)
  - `governance.py` (compatibility/deprecation bridge still consumed by shell/scripts)

### Transitional compatibility shims
- No heavy utility implementation remains at root for migrated modules.
- `governance.py` remains as explicit compatibility layer while policy consumers finish migration.

### Remaining root-level debt
- `ui.py` still contains significant shell + feature orchestration and should be thinned in a dedicated later pass.
- `database.py` still contains monolith persistence/composition logic and requires a dedicated decomposition pass.

### Next recommended structural phase
**Database Body Evacuation + Compatibility Thinning**
1. Move function bodies (not just imports/call-sites) from `database.py` into `data/repositories/*` by domain.
2. Thin/retire transitional compatibility surfaces (`services/database_compat.py`, `governance.py`) as call-sites adopt direct canonical imports.
3. Continue shell thinning in `ui.py` after data ownership is materially relocated.

---

## Contract Tightening & Import Hygiene Lockdown (current pass)

### Why this phase now
Before deeper database body evacuation and shell thinning, import contracts needed to be made explicit so dependency ownership is easier to reason about and safer to change.

### What changed
- Removed wildcard imports from major page modules touched in this pass:
  - `pages/framework_page.py`
  - `pages/knowledge_audit_page.py`
  - `pages/visualize_page.py`
  - `pages/insights_page.py`
  - `pages/search_page.py`
  - `pages/governance_page.py`
  - `pages/admin_page.py`
- Replaced `from governance import *` with explicit governance imports per-module where governance compatibility calls are still required.
- Replaced `from ui_infra.ui_safe import *` with explicit `ui_safe` imports in touched modules.
- Replaced `from analytics.metrics import *` with explicit metrics imports in `pages/insights_page.py` and removed unused metrics wildcard imports elsewhere.

### Import hygiene outcome
- Wildcard imports were eliminated from all touched page modules listed above.
- Dependency surfaces in touched pages are now explicit and easier to audit.
- Canonical package paths remain in use for navigation/ui infrastructure/shared UI modules.

### Compatibility-surface reduction status
- Reliance on broad wildcard imports from `governance.py` and `ui_infra.ui_safe` was reduced in touched pages by moving to explicit symbol imports.
- `services/database_compat.py` remains a transitional dependency hub in shell/page flows for behavior stability during migration.
- `governance.py` remains a compatibility surface for UI-facing policy calls; this pass did not remove it, but made usage explicit in touched modules.

### Remaining hotspots (honest)
- `ui.py` still has `from ttkbootstrap.constants import *` and remains a shell holdout.
- Some modules not touched in this pass may still carry broad import surfaces and should be included in the shell-thinning/database-evacuation follow-up.

### Next recommended phase
**Database Body Evacuation**
1. Move remaining function bodies out of `database.py` into domain repositories/services.
2. Continue reducing `services/database_compat.py` by migrating page/shell imports directly to service/domain modules.
3. Follow with shell thinning once DB boundaries are stronger.

---

## Database Body Evacuation (current pass)

### Why this phase now
`database.py` remained the largest structural blocker by combining DB-core concerns with queue composition, review-calendar logic, timeline/evidence construction, and governance snapshot/export workflows. This pass evacuates those bodies into repository ownership without changing behavior.

### What moved out of `database.py`
- **Queue/review calendar + My Work composition** moved to `data/queue_repo.py` as real implementation owners:
  - review calendar builders (`build_review_calendar_rows`, process/asset review-calendar adapters)
  - My Work candidate shaping and role queue builders (`build_editor_work_queues`, `build_reviewer_work_queues`, `build_admin_work_queues`, `build_viewer_work_queues`)
  - shared queue helpers (`_my_work_candidates`, `_queue_row`, date/scope helpers)
- **Timeline/evidence/compliance composition** moved to `data/evidence_repo.py` as real implementation owners:
  - timeline normalization/retrieval
  - item evidence payload composition and exports
  - queue evidence exports
  - governance compliance snapshot + export

### Database footprint change
- `database.py` before this phase: **3529 lines**
- `database.py` after this phase: **2546 lines**
- Net reduction: **983 lines removed from the monolith**

### Ownership map after this pass
- `database.py`: DB path/connection, migrations/schema, base domain CRUD + legacy compatibility wrappers.
- `data/queue_repo.py`: canonical owner for review calendar and My Work queue composition.
- `data/evidence_repo.py`: canonical owner for timeline/evidence/compliance composition.
- `data/repositories/governance_repo.py`: now imports review calendar/evidence snapshot from canonical queue/evidence repositories (not directly from `database.py`).
- `services/database_compat.py`: reduced direct DB coupling for queue and audit passthroughs by importing queue/activity repository ownership paths.

### Transitional debt still present (intentional)
- `database.py` still provides compatibility wrappers for evacuated functions so existing callers continue to work during migration.
- Some services/pages still consume `services/database_compat.py` to avoid high-risk shell/page rewrites in this phase.

### Next recommended phase
**Shell Thinning & Orchestration Hardening**
1. Continue moving page/shell callers from broad compat imports to focused service contracts.
2. Further reduce `services/database_compat.py` surface by page/module.
3. Thin `ui.py` orchestration and state hotspots once data boundaries are now stronger.


---

## Shell Thinning & Orchestration Hardening (current pass)

### Why this phase
After prior import-hygiene and database-body evacuation passes, `ui.py` remained the largest structural blast-radius point because it still owned process-form lifecycle orchestration and page-internal tab-opening behavior.

### What changed
- Moved Process Form draft/session/save lifecycle logic out of `ui.py` into `pages/model/process_form_section.py`:
  - `_current_user_name`, `_default_draft_process_fields`, `_draft_has_changes`, `_sync_draft_tasks_from_loaded`
  - `start_draft_session`, `show_new_process_options`, `_run_new_process_choice`
  - `open_process_wizard_new`, `reset_process_wizard_draft`, `_next_untitled_process_name`
  - `new`, `save`
- Removed duplicate Process Form permission/task-builder helper overrides from `ui.py` so the shell now uses the owning `ProcessFormSectionMixin` implementation directly.
- Moved page-specific tab-opening methods out of shell and into owning page mixins:
  - `pages/model/page.py`: `show_model`
  - `pages/visualize_page.py`: `show_visualize`
  - `pages/insights_page.py`: `show_insights`
  - `pages/governance_page.py`: `show_governance`
  - `pages/admin_page.py`: `show_admin`, `show_govern`
- Hardened refresh orchestration in `ui_infra/ui_refresh.py`:
  - centralized refresh dispatch mapping for shell-driven page refresh
  - `schedule_page_refresh(app, page_name, delay_ms)` extracted from shell
  - role-change refresh for tabbed pages now uses a notebook map instead of brittle page-by-page branching

### Size impact
- `ui.py` before this pass: **2,480 lines**
- `ui.py` after this pass: **1,880 lines**
- Net reduction this pass: **600 lines**

### Legitimate shell responsibilities now remaining
`ui.py` continues to own shell-valid concerns:
- app bootstrap/window/theme/settings coordination
- sidebar/top-level navigation and forbidden-page redirection
- page registry/build activation
- role-switch orchestration and stale-widget-safe top-level coordination
- high-level refresh coordination entrypoints

### Transitional shell debt still remaining
- `ui.py` still contains some shared cross-page helpers (formatting and selector refresh helpers) that can be extracted incrementally later.
- Older non-model page modules still carry broad import sets and implicit contracts that should be tightened in subsequent hygiene passes.

### Acceptance proximity
This pass materially thinned the shell and clarified shell↔page ownership; the codebase is now close to modularization acceptance, with remaining work primarily incremental cleanup rather than another structural migration.


---

## Final Structural Stabilization Pass (current pass)

### Why this final pass
The codebase had reached late-stage architectural transition: functional workflows were strong, but `database.py` and `services/database_compat.py` still acted as broad dependency centers.

### What changed in this pass
1. **Database body evacuation (targeted):**
   - Moved concrete search query + search telemetry write logic out of `database.py` into `data/repositories/search_repo.py`.
   - Moved audit filter query + actor-filter query ownership into `data/repositories/governance_repo.py`.
   - Kept `database.py` wrappers for backward compatibility, but reduced in-file multi-domain logic.

2. **Compatibility thinning:**
   - Rebuilt `services/database_compat.py` into a narrow bridge used only by remaining not-yet-migrated callers.
   - Reduced broad export surface from 80 lines to 44 lines.

3. **Service ownership hardening:**
   - Added `services.search_service.run_unified_search()` for page-facing orchestration.
   - Added `services.admin_service.load_audit_log_rows()` as canonical admin audit retrieval entrypoint.

4. **High-impact caller rewiring to canonical boundaries:**
   - `ui.py` no longer imports the broad compatibility module; now imports from explicit service/repository/domain modules.
   - `pages/search_page.py` switched to `services.search_service` and `services.asset_service`.
   - `pages/governance_page.py` switched to governance/process/asset/evidence/admin canonical modules.
   - `pages/insights_page.py` switched to process/governance/evidence/task canonical modules.
   - `pages/admin_page.py`, `pages/visualize_page.py`, `pages/my_work_page.py`, and key model sections narrowed imports away from compatibility usage where safe.

### Measured reduction
- `database.py`: **2546 → 2439** lines.
- `services/database_compat.py`: **80 → 44** lines.

### Remaining role after this pass
- **`database.py`**: DB core/migration/lifecycle/data primitives + compatibility wrappers still required by legacy modules.
- **`services/database_compat.py`**: narrow temporary bridge for a small remaining set of modules pending direct rewiring.

### Acceptable transitional debt (intentionally left)
- Some non-critical page modules still import the compatibility bridge to avoid destabilizing UI behavior in this final structural pass.
- `database.py` still contains legacy domain functions not yet fully evacuated; wrapper-first compatibility is preserved to avoid behavioral regressions.

### Structural readiness assessment
After this pass, boundaries are substantially more real and dependency paths are narrower in high-impact callers. The project is close enough to stop major structural refactoring and shift primary focus to product hardening and scenario stabilization.
