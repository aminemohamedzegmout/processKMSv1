# Governance Operating Model Checklist

Use before shipping workflow changes (especially My Work 2.0 / Handoff Inbox).

- [ ] Can every queue explain why each item is present?
- [ ] Is the acting role for each queue explicit?
- [ ] Is the next action explicit for each queue?
- [ ] Is queue exit/removal condition explicit?
- [ ] Can we clearly distinguish validation (Approve Publish) from periodic review (Mark Reviewed)?
- [ ] Can an item be visible but still non-actionable for current actor?
- [ ] Is Mark Reviewed tied to periodic reviewer assignment and next_review_date?
- [ ] Are Returned-for-Changes items visible to the owning editor who must act?
- [ ] Are Awaiting Reviewer and Awaiting Editor conceptually distinct?
- [ ] Are admin global/exception queues distinct from personal actor queues?
- [ ] Do queue debug logs expose include/exclude reason with actor/state/assignment context?
- [ ] Do navigation labels/subtitles reinforce queue purpose (not just names)?
