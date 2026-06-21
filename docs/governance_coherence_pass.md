# Governance Coherence Pass Report

## Scope
This pass audited and normalized governance semantics across:
- My Work
- Governance (Validation Queue)
- Governance (Review Calendar)
- Framework/detail action guidance and shared status guidance
- Queue row semantics (`why_here`, `next_actor`, `primary_action`, allowed actions)

## 1) Contradictions Found
- Validation-stage and periodic-review actions were mixed in places (for example, `Approve & Publish` and `Request changes` were present in Review Calendar action controls even though Review Calendar is a periodic-review surface).
- Reviewer/action labels used inconsistent capitalization and wording (`Request changes` vs `Request Changes`, `Approve & Publish` vs other publish phrasing).
- Some informational/read-only queues implied workflow ownership via `next_actor="You"` even when no workflow task existed.
- One queue name used slash semantics (`Submitted / Waiting on Reviewer`) while related surfaces used `Awaiting ...` language.

## 2) Wording Inconsistencies Found
- Publish approval label used ampersand phrasing in some places and plain wording in others.
- Request-changes action casing was inconsistent.
- Reviewer assigned queue empty-state text was ambiguous (`No reviews currently assigned to you.`) and did not explicitly indicate validation-stage scope.
- Subtitles did not consistently distinguish pre-publication validation from post-publication periodic review.

## 3) Queue Semantics Mismatches Found
- Informational queues (`Recent Items`, `Saved Items`, `Recently Reviewed by Me`) were represented as if `You` were the next workflow actor.
- Submission handoff queue naming was inconsistent (`Submitted / Waiting on Reviewer`) relative to the controlled queue vocabulary.
- `Awaiting Submission Fixes` used a system-centric `next_actor` phrase instead of a concrete workflow actor.

## 4) Action Semantics Mismatches Found
- Review Calendar wording could imply validation actions, while the intended semantic is periodic review.
- Shared guidance text used publish wording inconsistent with normalized action labels.
- My Work reviewer subtitles sometimes used “review” without clearly denoting validation vs periodic review.

## 5) What Was Normalized
- Standardized action labels to:
  - `Approve Publish`
  - `Request Changes`
  - `Mark Reviewed`
  - `Submit for Review`
  - `Create New Version`
  - `Open`
- Standardized queue naming and handoff wording:
  - `Submitted / Waiting on Reviewer` → `Awaiting Reviewer`
- Standardized why/next semantics:
  - Informational/view-only queues now use `next_actor="No workflow action"`.
  - Submission-fix queue now uses `next_actor="Editor"`.
- Added coherence logs for governance/queue normalization paths:
  - row-level normalization logs in queue row builder
  - governance validation-tab terminology normalization log
  - review-calendar periodic normalization log
- Clarified subtitles/empty states to separate:
  - **Validation review (Under Review, pre-publication)**
  - **Periodic review (Published, post-publication)**

## Outcome
The app now uses a more controlled and consistent governance vocabulary and better distinguishes:
- openable vs workflow-actionable
- validation workflow vs periodic review workflow
- visibility vs responsibility (`who acts next`)

---

## Phase: My Work + Governance Handoff Stabilization (Current Pass)

### Scope
Focused hardening was applied to the workflow trust surface across:
- `My Work` action enablement and row semantics
- `Governance` (Validation Queue + Review Calendar action semantics)
- `Evidence`/queue-evidence next-actor semantics
- queue row normalization helpers used by these surfaces

Out of scope (intentionally unchanged):
- governance policy rule definitions
- lifecycle status model
- large UI redesign or architecture migration

### Problems Addressed
1. **My Work action parity drift**
   - Request Changes pre-check in My Work was lighter than execution checks.
   - Process submit/publish checks in My Work did not use actor-specific execution-equivalent checks.

2. **Create New Version semantic drift**
   - My Work used `Create New Version` label for a navigation-only action (open item), while other surfaces use true version-creation semantics.

3. **Who acts next semantic trust gaps**
   - Evidence queue exports used an oversimplified next-actor heuristic (`Under Review => Validator else Owner`) that blurred periodic review and no-action states.

4. **Review Calendar action-surface ambiguity**
   - Review Calendar action-state logic still computed validation-only actions (publish/request-changes) that were not exposed there.
   - Reviewer-only scope control semantics were ambiguous.

### What Was Normalized
- **My Work action enablement now better mirrors executable checks**
  - Request Changes now uses `can_request_changes_entity(...)` for both process and assets.
  - Process Submit for Review and Approve Publish now use actor-aware checks used by execution semantics.
- **Create New Version honesty restored in My Work**
  - My Work navigation-only action is now labeled `Open for Revision` (no false promise of immediate version creation).
  - Queue row primary action was updated to match (`Open for Revision`).
- **Who acts next semantics hardened**
  - Reviewer queues now distinguish validation vs periodic-review handoff wording.
  - Evidence next-actor now derives from status + schedule + assignment (`Validator (validation)`, `Periodic reviewer`, `No scheduled periodic action`, etc.).
- **Review Calendar cleanup**
  - Removed non-exposed publish/request-changes state calculations from Review Calendar action-state updates.
  - Reviewer role now has an enforced assigned-only scope control in Review Calendar (toggle disabled for reviewer), clarifying periodic-review ownership semantics.

### Remaining Caveats (Intentional)
- This pass did not alter policy semantics or role/lifecycle rules; some late-failure edge cases may still occur if item state changes between render and click.
- `Create New Version` remains a true action in model-edit surfaces; this pass only corrected My Work’s previously ambiguous label/intent.

### Next Recommended Step
- Add a lightweight shared action-reason presenter (single wording source) consumed by My Work, Governance, and Evidence so disable reasons stay textually aligned with policy outcomes across all surfaces.

---

## Phase: Bookmark Logic Fix for Consultation Surfaces

### Root Cause
Bookmarking was wired to model-edit/detail surfaces and search context actions, but not to the primary read-only consultation surfaces used by Viewer users (`Visualize > Process Read`, `Visualize > Knowledge Asset Read`). This created a role/surface mismatch: viewers could consult content but had no reliable in-context bookmark affordance where they actually read. Search also allowed bookmark attempts for rows already marked as access-restricted, making the action appear available even when it should not be actionable.

### What Was Fixed
- Added explicit bookmark actions to both read-only consultation surfaces:
  - `Visualize > Process Read`
  - `Visualize > Knowledge Asset Read`
- Bookmark UI now reflects current item state (`☆ Bookmark` / `⭐ Bookmarked`) and enables only when a concrete readable item is open.
- Search now blocks bookmark attempts for restricted rows and disables bookmark context-menu action for those rows.
- Search open behavior for process results now routes to `Process Read` so consultation and bookmarking are aligned on the same surface.
- Read-only/open fallback from Governance/My Work now routes to the visualize read views (`open_process_read_view`, `open_asset_read_view`) so saved items reopen on consistent consultation surfaces.
- Read-view open helpers now fail safely with a clear warning when an item is missing or outside the actor’s access scope.

### Bookmarkable Consultation Surfaces (after fix)
- Search result rows (when row is readable and not restricted)
- Visualize Process Read (active process)
- Visualize Knowledge Asset Read (active asset)
- Existing model/edit surfaces that already supported bookmarks remain unchanged
- My Work Saved Items remains the reopen list for bookmark entries

### Access/Permission Semantics
- Bookmark remains a personal shortcut only; it does not grant access.
- Open/reopen flows still enforce `can_view_process` / `can_view_asset` checks.
- Missing/inaccessible items are now surfaced with safe, explicit warning messages when opened from bookmark-linked flows.

### Remaining Caveat (Intentional)
- Non-concrete informational rows (summary/search-history-only rows) remain non-bookmarkable because they do not provide a stable reopen target entity.

---

## Phase: Final Interaction Trust Hardening Pass

### Why this pass
The functional stability audit concluded that core workflows are stable and trustworthy, and that highest-value remaining risk is interaction trust drift in three concentrated areas: stale action execution windows, wording inconsistency in denial/disabled messaging, and residual runtime debug noise in active UI paths.

### Scope (tight)
- In scope: My Work, Governance, Review Calendar action execution hardening; reason/denial wording consistency on those paths; active-path debug noise cleanup in Visualize and Process Form.
- Out of scope: policy semantics, lifecycle model, architecture redesign, new features.

### What was hardened
- **Stale action revalidation at execution time**
  - My Work now re-checks entity existence and authoritative actionability immediately before submit/publish transitions.
  - Governance publish/request-changes now treats missing entities as stale-state failures with explicit user guidance.
- **Reason/denial wording consistency**
  - Added shared interaction messaging helpers for action unavailable, stale state, missing item, and access denied wording.
  - Updated My Work, Governance, and Search/Governance open paths to use consistent message style.
- **Runtime noise reduction**
  - Replaced normal-path `print(...)` diagnostics in Visualize and Process Form with structured `logging` debug calls.
  - Normal runtime is calmer while retaining diagnostics under debug logging.

### Outcome
- Action surfaces now fail more gracefully when rows become stale between render and click.
- Denial and unavailable explanations are more uniform across primary operational surfaces.
- Demo and pilot runs present as calmer and more production-like.

### Remaining minor caveat
- A small amount of context-specific wording still exists by surface (intentional), but high-impact action-denial and stale-state messages are now aligned.
