# Framework Scenario Validation Checklist

## Dataset reset/setup

1. `python seed_demo_data.py --db demo_framework.db`
2. Optional status dump: `python seed_demo_data.py --db demo_framework.db --validate`

This creates an isolated, repeatable demo dataset with explicit actors and entities.

## Seeded actors

- Admin User (`admin`)
- Editor User (`editor`)
- Reviewer User (`reviewer`)
- Viewer User (`viewer`)
- Editor Two User (`editor_2`)
- Reviewer Two User (`reviewer_2`)
- Restricted Viewer User (`restricted_with_group`)
- Unrestricted Viewer User (`restricted_without_group`)

## Scenarios

### S1. Editor sees owned Draft in My Drafts
- **Actors:** Editor User
- **Setup:** Process Alpha Draft (`p1_draft_editor`)
- **Expected behavior:** appears in Editor My Work > Drafts.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S2. Reviewer sees assigned Under Review item in Validation Queue
- **Actors:** Reviewer User
- **Setup:** Process Beta Under Review (`p2_under_review_reviewer`)
- **Expected behavior:** appears in Reviewer My Work > Validation Queue.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S3. Reviewer can approve assigned Under Review item
- **Actors:** Reviewer User
- **Setup:** Process Beta Under Review (`p2_under_review_reviewer`)
- **Expected behavior:** Approve/Publish action enabled for reviewer and disabled for viewer.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S4. Request Changes returns item to Draft and feedback is visible to editor
- **Actors:** Reviewer User, Editor User
- **Setup:** ADR Procurement Return Loop (`a4_returned`) and KA Password Reset Return Loop (`k4_returned`)
- **Expected behavior:** item state is Draft with pending feedback; comments visible in feedback history/timeline.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S5. Published due item assigned to reviewer appears in Reviewer Review Calendar
- **Actors:** Reviewer User
- **Setup:** Process Gamma Review Due Reviewer (`p3_due_reviewer`)
- **Expected behavior:** appears in Reviewer Review Calendar (assigned scope).
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S6. Published due item assigned to editor does NOT appear in Reviewer assigned calendar
- **Actors:** Reviewer User
- **Setup:** Process Delta Review Due Editor (`p4_due_editor`)
- **Expected behavior:** excluded from reviewer-assigned calendar; visible to Admin global review calendar.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S7. Viewer can open visible published item but cannot act on it
- **Actors:** Viewer User
- **Setup:** Process Epsilon Viewer Visible (`p5_viewer_visible`)
- **Expected behavior:** open/read allowed; edit/submit/approve/review actions not allowed.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S8. Restricted item visible only to matching access group
- **Actors:** Restricted Viewer User, Unrestricted Viewer User
- **Setup:** KA Restricted Lab Procedure (`k3_restricted`)
- **Expected behavior:** matching-group actor can view; non-group actor cannot view.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S9. Admin sees governance exception item
- **Actors:** Admin User
- **Setup:** Process Eta Governance Gap (`p7_broken_governance`)
- **Expected behavior:** admin governance/audit views reveal missing validator and/or missing next_review_date.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**

### S10. Timeline/history correctness
- **Actors:** Editor User, Reviewer User
- **Setup:** Process Alpha Draft (`p1_draft_editor`) and ADR Procurement Return Loop (`a4_returned`)
- **Expected behavior:** timeline includes status transition events + feedback event records.
- **Pass/Fail:** ☐ Pass ☐ Fail
- **Notes:**
