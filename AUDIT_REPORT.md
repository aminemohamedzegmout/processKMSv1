# Full Project Audit — ProcessKMS (Current State)

## 1. HIGH-LEVEL PURPOSE OF THE APP

### What this application is supposed to do
This application is a desktop KM (Knowledge Management) and governance system for modeling business processes, attaching governed knowledge (ADRs and KAs), routing those items through controlled lifecycle states, and supporting periodic review after publication.

### What business/problem it is solving
It addresses a common organizational problem: process knowledge and operational decisions exist in fragmented, informal places. The app centralizes:
- process modeling (actors, tasks, interactions),
- decision/knowledge artifact capture (ADR/KA),
- publication controls,
- periodic freshness review,
- auditability and role-based access.

### Relation to the KM framework implemented here
The framework is implemented explicitly as lifecycle stages: **Capture → Validate → Publish → Use → Review → Improve**. The Framework page operationalizes these stages as cards with metrics, “needs attention,” and navigation/actions.

### Main lifecycle model
Current lifecycle represented in policy and data model:
- Capture (Draft creation/editing)
- Validate (Under Review + reviewer decision)
- Publish (Published baseline)
- Use (Search/discovery/consumption)
- Review (periodic Mark Reviewed on published items)
- Improve (feedback, search telemetry, insights-driven revisions)

### Core governed entities
- **Process** (with tasks and governance metadata)
- **ADR** (Architectural Decision Record)
- **KA** (Knowledge Asset / troubleshooting knowledge)
- Related operational objects: actors (users), access groups, review comments, bookmarks/recent activity, audit log, search telemetry.

---

## 2. CURRENT USER-FACING STRUCTURE

### Sidebar pages
The app sidebar currently contains:
1. Home
2. Framework
3. User Guide
4. Knowledge Audit
5. My Work
6. Model
7. Visualize
8. Insights
9. Search
10. Governance
11. Admin

### Major tabs/subtabs by page
- **Home**: no tabs; KPI/ADR/KA snapshots + quick actions.
- **Framework**: no tabs; lifecycle cards (Capture/Validate/Publish/Use/Review/Improve).
- **User Guide**: no tabs; role-aware in-app documentation describing pages, workflows, concepts, and next actions for the acting role.
- **Knowledge Audit**: no tabs; structured audit sections/tables.
- **My Work**: role-specific tab set (dynamic per role).
- **Model** tabs: Employees, Process Form, Knowledge Assets, Capture Wizard, Process Wizard (role-dependent).
- **Visualize** tabs: BPMN, Interactions, Institution, Departments, System Map.
- **Insights** tabs: Reports, Monthly Review, Analysis (role-dependent).
- **Search**: no tabs; ask/query + results.
- **Governance** tabs: Validation Queue, Review Calendar.
- **Admin** tabs: Audit Log, Settings.

### User navigation flow (typical)
- Start at **Home** (snapshot + quick action).
- Move to **Model** to create/edit Process/ADR/KA drafts.
- Submit to governance via **Under Review** state.
- Reviewer uses **Governance** and/or **My Work** review queues to approve or request changes.
- Published items are consumed in **Search** and explored via **Visualize**.
- Freshness and performance monitored in **Insights** and **Knowledge Audit**.
- Admin supervises exceptions and traceability via **Admin / Audit Log**.

### Visibility by role (high-level)
- **Viewer**: Home, Framework, User Guide, Search, My Work, Visualize, Insights (restricted tabs).
- **Editor**: Home, Framework, User Guide, Knowledge Audit, My Work, Model, Visualize, Insights, Search.
- **Reviewer**: Home, Framework, User Guide, Knowledge Audit, My Work, Governance, Visualize, Insights, Search, Model (limited model tabs).
- **Admin**: all pages and tabs.

---

## 3. ROLE MODEL

### Admin
- **Access**: all pages/tabs.
- **Actions**: full governance supervision; can approve publish/request changes; can retire; can access audit log/settings; can handle broken/stuck governance queues.
- **Operational purpose**: governance steward and exception owner.
- **Lifecycle participation**: can intervene at all stages.
- **Not supposed to do**: routine drafting as primary function (possible technically, but semantically not primary role).

### Editor
- **Access**: authoring surfaces (Model + wizards), Knowledge Audit, My Work, etc.; no Governance/Admin page access.
- **Actions**: create/edit drafts, submit for review, respond to feedback, create new versions from published items.
- **Operational purpose**: content producer/owner.
- **Lifecycle participation**: Capture + response loop from Validate.
- **Not supposed to do**: approve publish, request changes as reviewer, formal governance supervision.

### Reviewer
- **Access**: Governance page (Validation Queue/Review Calendar), Knowledge Audit, My Work, plus read-oriented model pages.
- **Actions**: approve publish, request changes, mark reviewed for periodic review (when assigned).
- **Operational purpose**: independent validator and freshness reviewer.
- **Lifecycle participation**: Validate + Review stages.
- **Not supposed to do**: primary drafting ownership workflows.

### Viewer
- **Access**: consumption surfaces (Home, Framework, Search, Visualize, limited Insights, My Work consumer tabs).
- **Actions**: open/search published accessible knowledge; manage bookmarks/recent usage.
- **Operational purpose**: knowledge consumer.
- **Lifecycle participation**: Use stage only.
- **Not supposed to do**: edit, submit, publish, request changes, retire, admin governance.

---

## 4. LIFECYCLE / GOVERNANCE MODEL

### States
- **Draft**: working version; editable by owner/editor/admin.
- **Under Review**: pre-publication validation stage.
- **Published**: approved baseline for consumption.
- **Superseded**: replaced by newer published version.
- **Retired**: end-of-life terminal state.

### Transitions and who can do them
- Draft → Under Review: Admin/owning Editor (submit).
- Under Review → Published: assigned Reviewer or Admin (approve/publish; requires metadata completeness).
- Under Review → Draft: assigned Reviewer or Admin (request changes + feedback).
- Published → Draft (new entity version): Admin/owning Editor (create new version).
- Published/Superseded → Retired: Admin.
- Published periodic checkpoint: Mark Reviewed by assigned periodic reviewer (currently validator fallback).

### Metadata required for publication transition
Policy enforces required governance metadata before publish:
- owner,
- validator,
- effective_date.
(plus assignment constraints)

### Validation review vs periodic review
- **Validation review**: Under Review decision gate before first publication.
- **Periodic review**: Published freshness/compliance checkpoint with next_review_date.

### “Request changes” operational meaning
A reviewer/admin returns an Under Review item to Draft and records feedback in review comments; pending feedback flags are set for the item owner to address.

### “Mark reviewed” operational meaning
For a Published item with review schedule, assigned reviewer confirms periodic review, updates `last_reviewed_at`, and advances `next_review_date` when frequency is configured.

---

## 5. GOVERNED OBJECTS / DATA MODEL

### Plain-language model
- **Actors**: people using the system (with roles).
- **Processes**: governed process definitions.
- **Tasks**: steps in a process linked to actors.
- **ADRs / KAs**: governed knowledge records; ADR for decisions, KA for operational troubleshooting knowledge.
- **Governance fields**: status/version/owner/validator/effective/review scheduling/classification/access groups/feedback flags.
- **Access groups**: group-based restrictions for confidential/restricted assets.
- **Review comments**: formal reviewer feedback trail.
- **Feedback**: search solved/not solved and KA helpful/not helpful telemetry.
- **Bookmarks / recent activity**: personalized consumption/work surface support.
- **Audit log**: immutable event history of actions and status changes.
- **Search telemetry**: query success and retrieval performance metrics.
- **Timeline/history**: item-level event timeline composed from audit + review comments.

### Technical organization
- SQLite with migration-style setup in `init_db()`.
- Core tables: `actors`, `processes`, `tasks`.
- Governance extensions: lifecycle columns on process/asset tables.
- Knowledge tables: `knowledge_assets`, `adr_content`, `ka_content`, `ka_feedback`.
- Governance feedback table: `review_comments`.
- System telemetry tables: `audit_log`, `search_feedback`, `retrieval_metrics`.
- Personal workspace tables: `recent_activity`, `bookmarks`.
- Full-text search: FTS virtual tables for processes/assets when available.
- Queue builders derive My Work, Governance, and Review Calendar rows from canonical entity data and policy rules.

---

## 6. WHAT IS ALREADY IMPLEMENTED

### Navigation
- Sidebar with all key pages, role-aware page filtering, and tab-level filtering is implemented and tested. **Status: fully implemented**.
- Added a top-level **User Guide** page with role-aware explanatory content for onboarding and day-to-day self-service guidance. **Status: implemented**.

### Role-based access
- Centralized role normalization, page/tab policy, and lifecycle action gating (governance policy matrix). **Status: mostly fully implemented**.
- Some semantic overlap remains between visibility and actionable states in UI wording. **Status: implemented but semantically unclear in spots**.

### Process modeling
- Process CRUD, task CRUD, governance metadata fields, cloning/new version workflow, status transitions, audit events. **Status: fully implemented core**.
- Some edge behavior depends on UI state and can be brittle (large monolithic UI class). **Status: implemented but potentially unstable edges**.

### Knowledge asset management (ADR/KA)
- ADR/KA creation, metadata, content sections, status workflows, version clone, feedback summaries, FTS indexing. **Status: fully implemented core**.

### Governance actions
- Validation queue, request changes, approve/publish, mark reviewed checks, retire rules in policy layer. **Status: mostly implemented**.
- Admin mark-reviewed override intentionally disabled by flag. **Status: implemented by design constraint**.

### Review calendar
- Canonical Review Calendar builder with role scope (reviewer assigned-only, editor/viewer excluded). **Status: implemented**.
- There are extensive debug prints and role-scope assumptions that may need hardening for production UX. **Status: implemented but operationally rough**.

### My Work
- Role-adaptive queue sets (Viewer/Editor/Reviewer/Admin) with queue-specific actions and reasons. **Status: strong partial-to-near-full implementation**.
- Some queues are semantically transitional and may need final alignment with governance docs. **Status: partially implemented at product-polish level**.

### Framework page
- Lifecycle-card UX with stage metrics and linked actions. **Status: implemented**.
- Primarily dashboard/orchestration; less evidence drill-down depth than other pages. **Status: implemented but conceptually high-level**.

### Insights
- Reports + Monthly Review + Analysis (heatmap/path analysis, KPI snapshots, CSV export). **Status: implemented**.
- KPI semantics are meaningful but may need calibrated baselines and scenario validation. **Status: implemented but semantically maturing**.

### Search
- Unified process/asset search + solved/not-solved feedback + helpful/not helpful for KA + open/bookmark integration. **Status: implemented**.
- Query understanding remains keyword/FTS-oriented (not advanced semantic retrieval). **Status: partial in “intelligence” dimension**.

### Visualize
- BPMN, interaction graphs, institution/department/system map visualizations with render pipeline. **Status: implemented**.
- Relies on graph rendering dependencies and runtime environment robustness. **Status: implemented with dependency sensitivity**.

### Knowledge Audit
- Multi-section audit page: coverage gaps, review gaps, dependency risk, search supply gaps, governance gaps, recommendations. **Status: implemented and valuable**.
- Heuristic quality of recommendations can still be tuned. **Status: implemented but evolving**.

### Admin/settings/audit
- Audit log page, filters, settings panel/UI tuning controls present. **Status: implemented**.

### Timeline/history
- Unified timeline panel pulling audit/review events with filtering/sorting. **Status: implemented**.

---

## 7. WHAT HAS BEEN ACHIEVED CONCEPTUALLY

1. **Role-adaptive interface as first-class architecture**: pages, tabs, and queues vary by role.
2. **Governed lifecycle codified in policy**: action gating is centralized, not only UI-constrained.
3. **Validation vs periodic review separation**: explicit semantic split in policy/docs/queues.
4. **Visibility vs actionability distinction**: policy differentiates read access from transition authority.
5. **Request-changes loop formalization**: review comments + pending feedback flags + owner queues.
6. **Evidence of KM governance maturity**: audit logs, timeline, telemetry, review calendar, exception queues.
7. **Knowledge Audit direction established**: gap-oriented quality dashboard beyond CRUD.
8. **Role-specific work surfaces**: My Work queues operationalize who acts next.

Overall: significant architectural progress beyond a simple process editor; this is a governance-oriented KM system with an explicit operating model.

---

## 8. KNOWN WEAKNESSES / CURRENT GAPS

1. **Semantic clarity gaps still exist in places**
   - Some queue labels/actions and cross-page wording still require tighter conceptual consistency.

2. **My Work is strong but not fully “product-finished”**
   - Queue intent is good, but final coherence across all edge cases (especially exception/fix flows) is still maturing.

3. **Review calendar and periodic-review reliability edge cases**
   - Logic is solid but heavily role/assignment dependent; missing/invalid metadata can produce noisy behavior.

4. **Cross-page behavior consistency risk**
   - Similar concepts (validation/review/actionability) are represented in multiple places; drift is possible.

5. **Evidence layer still thin for advanced governance decisions**
   - Telemetry exists, but richer causality/explanation and outcome tracking are still limited.

6. **Export/reporting depth is partial**
   - Some exports exist (monthly review CSV), but broader governance exports/snapshots are limited.

7. **Large monolithic UI class introduces fragility**
   - `ui.py` is very large and contains many responsibilities; increases regression risk and lifecycle coupling.

8. **Potential duplication and debug-noise debt**
   - Debug print paths and queue derivation pathways suggest ongoing stabilization rather than fully hardened production behavior.

9. **Controlled scenario testing is present but should expand**
   - Good unit coverage for policy/queues exists; full end-to-end scenario validation remains a likely next gap.

---

## 9. WHAT IS STABLE VS WHAT IS STILL FRAGILE

### A) Stable parts
- Core data schema and migrations.
- Lifecycle role-action matrix in governance policy.
- Role/page/tab visibility policy.
- Core CRUD for processes and knowledge assets.
- Audit/timeline foundations.
- Basic queue generation and role-specific work surfaces.

### B) Fragile parts
- Cross-surface consistency (Governance vs My Work vs Framework messaging/action semantics).
- Large UI orchestration layer with many interdependent refresh paths.
- Review-calendar and queue edge conditions under imperfect metadata.
- Environment-dependent visualization rendering behavior.

### C) Needs conceptual clarification before more coding
- Final product semantics for “fix,” “exception,” and “actionability” states in My Work.
- Exact governance evidence model and what constitutes decision-quality proof.
- Unified language for user mental model across all pages (to reduce governance ambiguity).

---

## 10. CURRENT DEVELOPMENT STAGE

**Best fit judgment: “Governance workflow MVP moving toward framework implementation beta.”**

Why:
- More than prototype: real role model, lifecycle transitions, review workflow, telemetry, audit, and queueing exist.
- Not fully operational-hard: semantic consistency, edge-case alignment, and UI modularity/hardening are not yet complete.
- Strong conceptual architecture already present; remaining work is coherence, hardening, and production-grade reliability.

---

## 11. RECOMMENDED NEXT STEPS

### What should come next
1. **Stabilize governance semantics across pages**
   - Align labels, action names, and queue definitions across Governance/My Work/Framework.
2. **Harden review/queue edge-case behavior**
   - Focus on missing assignment/metadata, stale item handling, and deterministic queue explanations.
3. **Add end-to-end scenario tests**
   - Role x state x assignment x metadata matrix as scenario suites (beyond unit-policy checks).
4. **Modularize UI incrementally**
   - Extract page controllers/services from monolithic `ui.py` to reduce coupling.
5. **Strengthen evidence/report layer**
   - Expand governance and audit exports; include queue health and SLA-like indicators.

### What should NOT come next yet
- Advanced AI/semantic search upgrades before governance semantics are fully stabilized.
- Major feature expansion without first normalizing lifecycle language and queue consistency.
- Deep UI redesign while core governance behavior still being harmonized.

### Biggest immediate value
- **Coherence pass + test pass** on governance semantics/queues will yield the highest leverage and lowest regression risk.

---

## 12. OUTPUT FORMAT NOTE
This report is intentionally audit-style, separating implemented code behavior from product coherence maturity.

---

## 13. IMPORTANT CANDID NOTES
- Findings are derived from code, policy, docs, and tests in the current repository snapshot.
- Where semantics are ambiguous, they are flagged as such (not assumed complete).
- Distinction is maintained between “implemented in code” and “coherent as product behavior.”

---

## Where We Are Now
The project is a **substantive KM governance application** with strong lifecycle and role policy foundations, broad feature coverage, and meaningful operational pages. It is beyond prototype, but still in a **stabilization/coherence phase** before it can be considered fully operationally hardened.

## What We Have Already Achieved
- End-to-end governed entities (Process/ADR/KA)
- Role-adaptive navigation and work queues
- Validation workflow + periodic review workflow separation
- Auditability, timeline, telemetry, and quality/audit pages
- Multi-surface operational workflow (Model, Governance, My Work, Insights, Search)

## What Must Be Fixed or Clarified Before the Next Major Step
- Tighten cross-page semantics and queue consistency.
- Harden edge-case logic and scenario tests for lifecycle transitions.
- Reduce UI fragility by modularizing `ui.py` responsibilities.
- Expand evidence/reporting outputs for governance decision confidence.

---

## Architecture & Modularization Audit (Current Snapshot)

This section captures a strict structural audit focused on modularization status, monolith hotspots, and next refactor targets.

Key findings:
- `ui.py` remains the dominant monolith (6,517 LOC) and still owns the entire Model stack (Process Form, Knowledge Assets, Capture Wizard, Process Wizard) plus shell/navigation/settings orchestration.
- Page extraction is real for Framework/Knowledge Audit/Visualize/Insights/Search/My Work/Governance/Admin, but page modules still carry broad imports and shell coupling.
- `database.py` is a second monolith (3,529 LOC) spanning schema/migrations + repositories + queue builders + telemetry + evidence exports.
- `governance_policy.py` and `navigation_policy.py` are comparatively clean policy modules with clearer responsibility boundaries.

Immediate next refactor target:
1) Extract Model tab sections out of `ui.py` into `pages/model/`.
2) Split `database.py` into focused repositories/services after Model extraction stabilizes.
3) Reduce wildcard imports and redundant import blocks across page mixins.

---

## 13. TARGETED SCENARIO PARITY + EVIDENCE CORRECTNESS PASS (THIS PHASE)

### Scope of this phase
Focused trust-surface hardening only:
- unify **Mark Reviewed** semantics across policy/wrapper/UI/tested behavior,
- correct evidence actionability and queue mapping truth,
- tighten parity expectations between Validation Queue and Review Calendar surfaces,
- clarify wording to reduce revision-vs-periodic-review confusion.

### Trust issues addressed
1. **Mark Reviewed semantic contradiction removed**
   - Compatibility wrapper no longer grants Editor success path for Published items.
   - Behavior now aligns with policy/operating model: periodic Mark Reviewed is reviewer/admin-governed (assignment-gated, admin override flag controlled).

2. **Evidence actionability correctness fixed**
   - `is_actionable_by_current_actor` now reflects actionable workflow actions (excluding plain `view`) rather than dict truthiness.
   - Evidence now reports `actionable_actions` explicitly.

3. **Evidence queue mapping canonicalized**
   - Queue naming canonicalization added to avoid alias drift.
   - Queue priority list now includes canonical governance queues (including Governance Gap).

4. **Cross-surface parity locked in with focused test**
   - Added scenario test asserting an Under Review item appears in reviewer Validation Queue + Governance Validation source, and does not leak into periodic Review Calendar before publication.

5. **Wording clarity improved**
   - Editor queue wording changed from “Due for Revision” to “Needing Content Revision,” with explicit note that this is separate from reviewer periodic Mark Reviewed workflow.

### Remaining small caveats intentionally unchanged
- Governance and My Work still use separate composition pipelines in places; this pass did not re-architect that.
- Queue/action parity was hardened with targeted tests and canonical semantics rather than full pipeline unification.

### Recommended next step after this pass
Run a short seeded end-to-end scenario validation sweep (UI-driven) using the framework checklist to confirm user-facing parity in live workflow transitions and empty-state messaging.

---

## 14. UX TRUST WORDING + DEMO POLISH PASS (THIS PHASE)

### Why this phase now
After scenario parity and evidence correctness hardening, the main remaining risk was demo confidence: wording consistency, edge-state clarity, and noisy console output during normal flows.

### What was polished
- **My Work clarity updates**
  - Refined empty-state language for editor/reviewer/viewer/admin queues to be calmer and more action-oriented.
  - Improved no-selection/read-only status text to clarify what users can do next.

- **Governance + timeline readability updates**
  - Improved status text for Validation Queue and Review Calendar empty states.
  - Timeline snapshot now shows owner/validator names instead of only raw actor IDs where available.
  - No-selection and no-events timeline messages are clearer and less mechanical.

- **Search denied/empty-state messaging**
  - No-results copy now suggests broader queries.
  - Restricted-access warning now uses calmer, stakeholder-friendly wording with clear next step.

- **Insights wording polish (demo-facing)**
  - Reworded low-data states to sound operational and intentional rather than abrupt or placeholder-like.

- **Evidence wording polish**
  - Evidence actionability and queue-relevance fallback messages now read as user-facing trust guidance.

### Debug-noise reduction completed
- Replaced normal-path `print(...)` debugging in queue/evidence/governance/insights touched surfaces with `logging` debug calls.
- Normal demo runs are now quieter while preserving diagnostics when DEBUG logging is enabled.

### What was intentionally not changed
- No workflow/lifecycle rule changes.
- No role-permission model changes.
- No queue-membership semantics changes.
- No evidence model redesign.

### Demo-readiness status after this pass
The app now reads more consistently and calmly in high-visibility demo flows, with materially less console chatter. Remaining risk is mostly minor wording tuning in lower-traffic surfaces, not workflow correctness.

### Recommended next step
Run a concise guided end-to-end demo rehearsal using seeded scenario data and capture final copy tweaks from stakeholder-style narration dry-runs.

---

## Phase Update — Wiki-Style Read View + Viewer Consultation Access + Mouse Wheel Scroll Fix

### What was implemented in this stabilization phase
- Extended **Visualize** with two new consultation tabs:
  - **Process Read** (wiki-style narrative read view for processes)
  - **Knowledge Asset Read** (wiki-style narrative read view for ADR/KA assets)
- Added structured read sections for process/asset overview, governance metadata, readable narrative content, and related context.
- Integrated existing process visuals by embedding the app’s existing BPMN render output in read views when available.
- Added a clean, explicit **Viewer-friendly read path** for knowledge assets through Visualize.
- Fixed mouse-wheel scrolling reliability by improving shared wheel dispatch and enabling wheel handling in shared scrollable frames.

### Consultation capability improvement
- Visualize is now not only diagram-centric: it also supports article-style consultation for both processes and knowledge assets.
- The reading mode is read-oriented and suitable for non-editing users while preserving governance and access checks.

### Viewer access improvement
- Search result opening for ADR/KA now routes into **Visualize → Knowledge Asset Read** instead of relying on model-edit pages.
- Access/classification checks remain enforced via existing policy functions.

### Scroll fix summary
- Shared wheel dispatcher now supports both `<MouseWheel>` and Linux-style `<Button-4>/<Button-5>` events.
- Active scroll target tracking was hardened to avoid dropping focus during pointer transitions inside scrollable regions.
- `ScrollableFrame` now binds to shared wheel dispatch and provides explicit wheel handlers.

### Recommended next step
- Add lightweight UX tests for Visualize read-tabs selection/open flows and a focused regression test for wheel event routing in scrollable containers.

---

## Phase Correction — Article-Style Read View Redesign (Process / Knowledge Asset)

### Why this correction was needed
The first read-view implementation delivered policy-safe read-only access, but its presentation still resembled a record inspector (field/value emphasis). The consultation goal required a wiki/article reading experience.

### What was redesigned
- Reworked **Process Read** into an article-style flow:
  - title + narrative summary paragraph
  - integrated visual section with explanatory intro + caption
  - readable process-flow narrative bullets
  - related knowledge assets as reference-style reading list
  - compact governance summary paragraph at the end (secondary role)
- Reworked **Knowledge Asset Read** into an article-style flow:
  - title + narrative context paragraph
  - content-first section rendering (ADR/KA body as readable subsections + paragraphs)
  - linked process context paragraph
  - integrated existing process visual in context section
  - compact document info/governance summary at the end (secondary role)

### Consultation UX change
The read pages now prioritize top-to-bottom reading and explanation first, while preserving governance/access context as supporting information rather than dominant layout.

### What remains for later
- Optional actor-name enrichment in governance summary text (currently actor IDs remain explicit for traceability in this pass).
- Optional hyperlink-style navigation from related assets/process references.

### Follow-up correction: mouse-wheel readability in article view
- Adjusted embedded read-view visuals to behave like inline article figures (no local wheel capture / no local scrollbars) so mouse-wheel scrolling consistently controls the page-level reading flow.
- Rebound wheel scope after article content render to ensure newly created read-view widgets remain wheel-scrollable.
- Increased article-view visual readability by giving embedded BPMN figures a taller default viewport and an automatic initial zoom boost when fit-scale would otherwise make labels too small.
- Tuned read-view visual auto-zoom to a gentle adaptive range and reset image pan after auto-zoom to prevent cropped/oversized initial framing in article pages.


## 9. RECENT STABILIZATION UPDATE

- Introduced a top-level **User Guide** page (not Admin-only) that adapts to the current acting role (Viewer/Editor/Reviewer/Admin).
- The guide now explains app purpose, role scope, accessible pages, lifecycle stages, key terminology, practical role-specific how-to steps, and quick navigation links.
- This improves onboarding/demo/pilot usability by reducing ambiguity around queues, responsibilities, and 'what to do next.'
- Recommended next step: add lightweight instrumentation (e.g., guide-open and quick-link click metrics) to measure guide adoption and continuously refine wording.
