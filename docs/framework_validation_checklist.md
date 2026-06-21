# Framework Validation Checklist

Use this checklist with the seeded scenario dataset (`scenario_seed.py`) to validate the full KM lifecycle:

**CAPTURE → VALIDATE → PUBLISH → USE → REVIEW → IMPROVE**

## Dataset setup


> Path tip:
> - If your terminal is at repository root, run `python docs/scenario_seed.py ...`.
> - If your terminal is already inside `docs`, run `python scenario_seed.py ...` (or `python docs/scenario_seed.py ...` with the nested compatibility shim).

1. Run `python scenario_seed.py --db framework_scenarios.db` (or `python docs/scenario_seed.py --db framework_scenarios.db`).
2. Optional fast validation summary: `python scenario_seed.py --db framework_scenarios.db --validate` (or `python docs/scenario_seed.py --db framework_scenarios.db --validate`).

Seeded actors:
- `admin` (Admin)
- `editor` (Editor)
- `reviewer` (Reviewer)
- `viewer` (Viewer)

Seeded entities include:
- Processes: `Process Alpha`, `Process Beta`, `Process Gamma`, `Process Delta`, `Process Epsilon`, `Process Zeta`
- ADR: `ADR Login Choice`, `ADR Data Residency Guardrail`
- KA: `KA Printer Issue`

---

## S1 — Process Capture and Validation

- **Actors:** Editor, Reviewer, Viewer
- **Steps:**
  1. Open `Process Alpha` as Editor (Draft).
  2. Confirm required metadata and tasks are present.
  3. Submit for review.
  4. As Reviewer, locate item in Validation Queue.
  5. Approve publication.
  6. As Viewer, find and open the published process (if authorized).
- **Expected outcome:**
  - Transitions: Draft → Under Review → Published.
  - Validation Queue reflects only Under Review state.
  - Only Editor/Admin submit; only assigned Reviewer/Admin approve.
  - Viewer can open published Internal process.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S2 — Request Changes Loop

- **Actors:** Editor, Reviewer
- **Steps:**
  1. Open `Process Epsilon` (seeded as Draft with pending feedback).
  2. Verify feedback message is visible.
  3. Confirm pending feedback flag is set.
  4. Update and resubmit.
  5. Confirm pending feedback is cleared after resubmission handling.
  6. Reviewer approves.
- **Expected outcome:**
  - Feedback comment stored and readable.
  - Pending feedback flag behavior is correct.
  - Resubmission path clears pending feedback when appropriate.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S3 — ADR Capture to Publication

- **Actors:** Editor, Reviewer, Viewer
- **Steps:**
  1. Open `ADR Login Choice`.
  2. Validate governance metadata (owner, validator, effective date).
  3. Verify it is in Published state.
  4. Confirm Viewer/search access according to visibility policy.
- **Expected outcome:**
  - ADR follows same governance model as Process.
  - Visibility/actions consistent with Process/KA policy.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S4 — KA Use and Feedback

- **Actors:** Editor, Viewer
- **Steps:**
  1. Search for `printer spooler`.
  2. Open `KA Printer Issue`.
  3. Mark Helpful / Not Helpful.
  4. Check telemetry and KA feedback summary.
- **Expected outcome:**
  - KA is discoverable in search.
  - Helpful/not helpful feedback persists.
  - Retrieval telemetry + KA feedback loop is recorded.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S5 — Periodic Review Workflow

- **Actors:** Editor, Reviewer, Admin
- **Steps:**
  1. Check `Process Delta` (Published + overdue).
  2. As Admin, verify it appears in global Review Calendar.
  3. As assigned Reviewer, verify it appears in assigned Review Calendar.
  4. As non-assigned Editor, verify Mark Reviewed is disallowed.
  5. As assigned Reviewer, execute Mark Reviewed.
  6. Confirm `last_reviewed_at` and `next_review_date` updates.
- **Expected outcome:**
  - Review calendar scoping is correct.
  - Assignment-aware permissions enforced.
  - Non-assigned actor cannot mark reviewed.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S6 — Role Visibility Consistency

- **Actors:** Admin, Editor, Reviewer, Viewer
- **Steps:**
  1. Switch Acting As through all roles.
  2. Verify sidebar pages and tabs per role.
  3. Compare visible process/asset rows.
  4. Verify forbidden actions are hidden/disabled.
- **Expected outcome:**
  - Role experience coherent across sidebar, tabs, rows, queues, and action controls.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S7 — Search / Model / My Work Consistency

- **Actors:** Editor, Reviewer, Viewer
- **Steps:**
  1. Track same entity across Search, Model, My Work, and queues.
  2. Validate visible-in-one implies visible where policy allows elsewhere.
  3. Validate restricted items remain hidden consistently.
- **Expected outcome:**
  - No contradictions between list membership, search results, and action permissions.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

## S8 — Access Group / Classification Control

- **Actors:** Users with and without access-group membership
- **Steps:**
  1. Verify `Process Delta` (Restricted) and `ADR Data Residency Guardrail` (Confidential).
  2. Test visibility as `reviewer` (has group) and `viewer` (no group).
  3. Validate action permissions align with visibility.
- **Expected outcome:**
  - Confidential/Restricted policy enforced consistently across entity types.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**
