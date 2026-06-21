# Governance Operating Model

## Purpose
This document defines the operational meaning of governance workflow for Process / ADR / KA entities and is the semantic source for queue logic, action gating, and My Work behavior.

## 1) Role definitions

### Admin
- **Primary purpose:** governance steward of the system-wide operating model.
- **Creates:** may create/edit content, but primarily governs policy and exception handling.
- **Validates:** may approve publish and request changes as an override.
- **Consumes:** all queues, including global exception views.
- **Governs:** assignments, metadata completeness, stuck items, governance gaps.
- **Periodic review:** can view review calendar globally; Mark Reviewed override is disabled by default.
- **Override powers:** yes for validation/publish and retire; constrained for periodic review by policy flag.

### Editor
- **Primary purpose:** content owner and drafter.
- **Creates:** Draft Process/ADR/KA and new versions.
- **Validates:** does not perform pre-publication validation decisions.
- **Consumes:** own drafts, returned-for-changes items, own submitted waiting items.
- **Governs:** own content quality and response to reviewer feedback.
- **Periodic review:** does not perform Mark Reviewed in current model.
- **Override powers:** none.

### Reviewer
- **Primary purpose:** independent validation and periodic freshness review assignee.
- **Creates:** typically none (may create in other app contexts but not governance role purpose).
- **Validates:** Approve Publish / Request Changes for assigned Under Review items.
- **Consumes:** Validation Queue + Review Calendar + Overdue Reviews.
- **Governs:** pre-publication decision quality and post-publication freshness.
- **Periodic review:** yes, for assigned items.
- **Override powers:** none.

### Viewer
- **Primary purpose:** knowledge consumer.
- **Creates/validates/governs:** none.
- **Consumes:** discoverable published knowledge based on classification access.
- **Periodic review:** none.
- **Override powers:** none.

## 2) Lifecycle state definitions

| State | Meaning | Editable | Reviewable for publication | Reviewable for periodic freshness | Broadly visible | Allowed transitions |
|---|---|---:|---:|---:|---:|---|
| Draft | Work in preparation owned by editor | Yes (owner/editor/admin) | Yes via Submit for Review | No | Limited by visibility rules | Draft → Under Review / Draft (edit) / Delete |
| Under Review | Awaiting pre-publication validation decision | No (until sent back) | Yes (Approve Publish / Request Changes) | No | Visible where allowed; actionable only for assigned validator/admin | Under Review → Published / Draft |
| Published | Official active knowledge | Not directly (new version instead) | No | Yes (Mark Reviewed for assigned periodic reviewer) | Broad per classification/access group | Published → Superseded / Retired |
| Superseded | Replaced by a newer published version | No | No | No | Broad historical visibility | Superseded → Retired |
| Retired | Withdrawn and inactive | No | No | No | Historical/admin visibility | Terminal |

## 3) Action definitions

| Action | Business meaning | Source state(s) | Resulting state | Who may perform | Required conditions |
|---|---|---|---|---|---|
| Edit | Modify draft content/metadata | Draft | Draft | Admin, owning Editor | View allowed; editor must own item |
| Submit for Review | Hand off draft for pre-publication validation | Draft | Under Review | Admin, owning Editor | Draft editable |
| Approve Publish | Validation decision to publish | Under Review | Published | Assigned Reviewer or Admin | validator assignment (unless admin override) + required metadata complete |
| Request Changes | Validation decision to return to editor | Under Review | Draft | Assigned Reviewer or Admin | validator assignment (unless admin override); feedback recorded |
| Create New Version | Start revision cycle from published content | Published | Draft (new version) | Admin, owning Editor | owner/editor authority |
| Mark Reviewed | Record periodic freshness/compliance review after publication | Published | Published | Assigned periodic reviewer (currently validator) | next_review_date set + assignment match |
| Retire | End-of-life withdrawal | Published, Superseded | Retired | Admin | governance authority |
| Delete | Remove draft item | Draft | Deleted (record removed) | Admin, owning Editor | draft + owner/editor authority |

### Validation vs periodic review
- **Approve Publish** = pre-publication gate while item is **Under Review**.
- **Mark Reviewed** = post-publication freshness/compliance checkpoint while item is **Published**.

## 4) Assignment definitions
- **owner:** editor accountable for drafting and fixing requested changes.
- **validator:** reviewer accountable for pre-publication validation and (currently) periodic review assignment.
- **periodic reviewer:** currently defaults to `periodic_reviewer_actor_id` if set, otherwise `validator_actor_id`.
- **admin override:** admin may override publish/retire; periodic review override is disabled by default.

## 5) Visibility vs actionability
- **Can view:** item appears/readable based on classification access and assignment override visibility.
- **Can edit:** only authorized draft owners/admin.
- **Can govern:** admin-level management of exceptions/gaps.
- **Can review:** reviewer/admin can take pre-publication decisions in Under Review when assigned.
- **Can publish:** only Approve Publish on Under Review per assignment rules.
- **Can mark reviewed:** only assigned periodic reviewer on Published item with next_review_date.

Visible does not imply actionable.

## 6) Queue semantics

### Validation Queue
- Why here: Under Review + assigned validator match.
- Who acts next: assigned reviewer (or admin override).
- Action: Approve Publish or Request Changes.
- Removal: status changes away from Under Review.

### Review Calendar
- Why here: Published + next_review_date present + assigned periodic reviewer.
- Who acts next: assigned periodic reviewer.
- Action: Mark Reviewed (or open for context).
- Removal: date refreshed / assignment changed / status changed.

### Overdue Reviews
- Why here: Review Calendar subset where next_review_date < today.
- Who acts next: assigned periodic reviewer.
- Action: Mark Reviewed.
- Removal: review completion updates next_review_date or status changes.

### Recently Reviewed
- Why here: actor performed publish or mark-reviewed event recently.
- Who acts next: informational.
- Action: none required.
- Removal: rolling time window.

### Returned for Changes
- Why here: Draft + owner match + pending feedback flag.
- Who acts next: owning editor.
- Action: Edit and Submit for Review.
- Removal: feedback addressed and resubmitted.

### Awaiting Reviewer
- Why here: Under Review + owner match (submitted by this editor, waiting decision).
- Who acts next: assigned reviewer.
- Action: reviewer decides.
- Removal: reviewer decision.

### Awaiting Editor
- Why here: Draft + owner match (especially after changes requested).
- Who acts next: owning editor.
- Action: edit/submit.
- Removal: submission to Under Review or delete.

### Stuck / Exception Items
- Why here: stale drafts, stale under-review, repeated ping-pong, missing required governance metadata.
- Who acts next: admin (or assigned actor where clear).
- Action: remediate assignment/state/metadata.
- Removal: item returns to normal lifecycle flow.

## 7) Policy-to-queue mapping

| Role + state + assignment + metadata | Queue memberships |
|---|---|
| Reviewer + Under Review + validator==actor | Validation Queue |
| Editor + Under Review + owner==actor | Awaiting Reviewer |
| Editor + Draft + owner==actor + has_pending_feedback=1 | Returned for Changes, Awaiting Editor |
| Editor + Draft + owner==actor + has_pending_feedback=0 | Awaiting Editor |
| Reviewer + Published + assigned periodic reviewer + next_review_date present | Review Calendar (and Overdue Reviews if due<today) |
| Any + Published + validator/periodic reviewer missing | Governance Gap / Exception |
| Admin + stale Draft/Under Review age threshold breached | Stuck / Exceptions |

## 8) Code alignment notes (this pass)
- Mark Reviewed action matrix now excludes Editor.
- My Work queue grouping uses centralized queue-membership evaluator with queue-debug reasons.
- Governance Validation Queue no longer mixes overdue periodic review items.
- Queue subtitles and governance tab helper text now clarify pre-publication vs periodic review semantics.
