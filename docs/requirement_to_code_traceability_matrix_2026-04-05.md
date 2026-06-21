# Requirement-to-Code Traceability Matrix (Document-Aware Final Truth-Lock Pass)
Date: 2026-04-05

## Document access note (strict)
- Requested framework source files for this pass (white paper + Annex A–G + glossary) were **not present in the runtime filesystem** at analysis time.
- File discovery was attempted for exact filenames across `/workspace` and system paths; no `.docx` artifacts were found.
- Therefore, this matrix is **document-aware by annex intent** (using the provided framework document set as the source model), but **not clause-quoted**.
- Where requirement wording likely depends on exact section text, status is conservatively reduced to **Partial / Weak / Not verified**.

---

## PART 1 — Updated executive verdict

The application is a **governance-capable KM prototype with strong workflow controls and evidence exports**, but it is **not an annex-complete implementation** of the framework package.

High-confidence implementation zones:
- governance lifecycle controls (role-state-action, owner/validator, review scheduling),
- structured knowledge capture (process, ADR, KA),
- repository search + retrieval telemetry,
- evidence/audit exports,
- strategy and sharing modules with improvement-loop integration.

High-risk or incomplete zones:
- retention/disposal formalization,
- privacy/legal handling depth beyond RBAC + classification + access groups,
- full multilingual governance (especially Arabic UI),
- KPI governance formalization (formula ownership/cadence/threshold governance),
- deployment maturity staging automation.

**Bottom line:** safe to write as a **framework-aligned PoC with explicit limitations**; unsafe to claim full annex conformance or production-grade legal/compliance maturity.

---

## PART 2 — Updated requirement-to-code traceability matrix

| Requirement ID / short label | Source document + section/annex | Requirement expectation from document set | Implementation status | Code evidence (file + module/function/page/test) | Proof note | Article claim status | Gap / future work note |
|---|---|---|---|---|---|---|---|
| WP-01 Six-step KM flow | KM White Paper v2 (core method) | Implement stepwise KM lifecycle (audit → strategy → capture → repository → sharing → improvement) | **Partial (overall)** | `pages/framework_page.py` (`build_framework_tab`); module pages for each stage | All six stages exist in UI/modules, but not all annex-depth controls are implemented | **Claim carefully / qualify** | Claim framework alignment, not full framework completion |
| B-01 Knowledge audit workflow | Annex B (Knowledge Audit Toolkit) | Operational audit identifying governance/findability/review gaps and recommendations | **Implemented** | `pages/knowledge_audit_page.py` (`refresh_knowledge_audit` flows), tests `tests/test_framework_scenarios.py` | Dedicated page computes and surfaces actionable gap rows and recommendations | **Safe to claim** | Extend to clause-level toolkit fields once annex text is available |
| A-01 RACI role model enforcement | Annex A (Governance RACI) | Role-responsibility model enforced in actions and navigation | **Implemented** | `policy/navigation_policy.py`; `policy/governance_policy.py`; `policy/strategy_policy.py`; `policy/sharing_policy.py` | Permissions gated by role and context across key modules | **Safe to claim** | Exact RACI table parity not clause-verified |
| A-02 State/action governance matrix | Annex A | Explicit role-state-action transition control | **Implemented (strong)** | `policy/governance_policy.py` (`_ACTION_MATRIX`, `can_actor_*`), tests `tests/test_governance_policy.py` | Canonical transition matrix with deterministic checks and tests | **Safe to claim** | Keep scope to app-level governance engine |
| A-03 Owner / validator accountability | Annex A + Annex C/D references | Mandatory owner and validator controls for publish/review lifecycle | **Implemented** | `policy/governance_policy.py` (`_missing_publish_fields`, publish checks); `database.py` metadata columns | Publish/review pathways blocked when mandatory governance fields are missing | **Safe to claim** | Add approver-identity distinction if annex expects separate approver role |
| D-01 Repository metadata baseline | Annex D (Repository Rules & Metadata v5) | Metadata fields incl. classification, version, owner, validator, review dates, tags, synonyms, acronyms | **Implemented (core fields)** | `database.py` (`knowledge_assets` + `processes` schema); `pages/model/capture_wizard_section.py`; `pages/model/process_form_section.py` | Core metadata fields are persisted, edited, and used in search/governance | **Safe to claim** | Need exact mandatory-vs-optional annex parity verification |
| D-02 Retention code + disposal date | Annex D v5 retention | Formal retention code, disposal date, and disposal evidence trail | **Missing** | `database.py` lifecycle fields show retire timestamps but no retention schedule/disposal policy tables | No explicit retention code field or disposal authorization/execution workflow | **Do not claim** | Add retention taxonomy + disposal workflow + evidence artifacts |
| D-03 Official version/lifecycle control | Annex D | Versioned lifecycle with supersession and retirement traceability | **Partial** | `database.py` (`version`, `supersedes_process_id`, `retired_at`); `pages/model/process_form_section.py` (new version actions) | Versioning and supersession exist, but no formal “official copy” flag/governance policy layer | **Claim carefully / qualify** | Add official-version flag and supersession governance policy |
| D-04 Approver / validator distinction | Annex D + Annex A | Separate accountable approver/validator semantics | **Weak** | `database.py` has `validator_actor_id`; governance checks rely mainly on validator assignment | Validator is implemented; explicit distinct “approver authority model” is not clearly separated | **Claim carefully / qualify** | Add separate approver field/role if required by annex wording |
| E-01 RBAC + access groups | Annex E (Security and Access) | Access controlled by role + group constraints | **Implemented** | `policy/rbac.py`; `policy/governance_policy.py`; `database.py` (`access_groups`, `actor_access`) | Classification + access-group checks enforced in view/edit logic | **Safe to claim** | Not equivalent to enterprise IAM/SSO |
| E-02 Classification-linked protection | Annex E + Annex D | Confidential/Restricted items require stronger visibility constraints | **Implemented** | `policy/governance_policy.py` (`_can_view_by_classification`); wizard validations in `services/workflows/process_wizard.py` | Restricted/confidential access is blocked without group membership and enforced during creation | **Safe to claim** | Add policy exception handling/reporting if annex requires |
| E-03 Security logging/auditability | Annex E + Annex F evidence | Security/governance events logged for audit and evidence | **Implemented** | `database.py` (`audit_log`, `log_audit`, `record_item_event`); `data/evidence_repo.py` | Audit timeline and evidence outputs include governance actions | **Safe to claim** | Add tamper-evidence controls for stronger compliance claims |
| E-04 Privacy/legal handling rules | Annex E retention/privacy | Explicit privacy/legal controls (PII/legal basis/handling constraints) | **Weak** | No dedicated privacy/legal policy module; controls mostly access-centric | App has access control but lacks explicit legal/privacy workflow controls | **Do not claim** | Add privacy rule catalog, legal basis fields, and compliance checks |
| E-05 MFA / strong authentication controls | Annex E (stronger control profile) | MFA or equivalent stronger authentication assurance | **Missing** | No MFA/IdP/SSO integration modules found | Authentication hardening is not implemented in codebase | **Do not claim** | Integrate identity provider/MFA or narrow deployment claims |
| C-01 Structured knowledge templates | Annex C (Asset templates, legal fields) | Process/ADR/KA structured templates with governed fields | **Implemented (template core)** | `database.py` (`adr_content`, `ka_content`); `pages/model/knowledge_assets_section.py`; `pages/model/capture_wizard_section.py` | Structured content templates and metadata capture are present and persisted | **Safe to claim** | Legal-field completeness against Annex C is not fully verified |
| G-01 Bilingual terminology capture | Glossary v3 + Annex C | AR/FR terminology fields and terminology normalization support | **Partial** | `database.py` (`preferred_term_ar`, `preferred_term_fr`, `synonyms`, `acronyms`); FTS indexing | AR/FR term fields exist and are searchable; governance normalization workflow is limited | **Claim carefully / qualify** | Add glossary-governed terminology validation workflow |
| G-02 UI localization scope | Glossary + White Paper multilingual expectation | Arabic/French default public-administration orientation in UI and terminology | **Partial/Weak** | `ui_infra/localization.py` (EN/FR only); tests `tests/test_localization.py` | French UI is substantial; Arabic UI localization is absent; AR exists mainly as terminology fields | **Claim carefully / qualify** | Add full Arabic UI pack + bilingual workflow UX |
| F-01 KPI formulas (implemented) | Annex F (Measurement/KPIs/Evidence) | Computable KPI formulas with data-backed outputs | **Implemented (subset)** | `analytics/kpi.py` (`get_monthly_review_snapshot`); `database.py` (`retrieval_metrics`, `search_feedback`) | Search success, median retrieval, freshness are explicitly computed and exported | **Safe to claim** | Position as subset KPI implementation |
| F-02 KPI formulas (not fully implemented) | Annex F | Broader KPI suite (metadata completeness, classification correctness, compliance exceptions, reuse maturity) | **Weak/Partial** | No full KPI dictionary or complete formula engine across all framework KPIs | Some proxies exist, but complete annex KPI coverage is not implemented | **Claim carefully / qualify** | Add KPI catalog with formulas/owners/thresholds |
| F-03 Evidence export capability | Annex F | Exportable evidence for audits/reviews/decision traceability | **Implemented (strong)** | `data/evidence_repo.py`; `services/evidence_service.py`; `pages/insights_page.py` export actions | Item evidence, queue evidence, governance snapshots, unified summaries are exportable | **Safe to claim** | Add signed/immutable evidence packaging for stronger assurance |
| G-03 Deployment maturity staging | Annex G (Deployment Maturity) | Software-supported maturity staging (phase criteria, progression gates, readiness checks) | **Weak** | No dedicated maturity-stage engine/workflow in app code; mostly documentation/checklist support | Pilot support exists, but staged maturity orchestration is not implemented | **Do not claim** | Add maturity model state machine and deployment governance artifacts |
| G-04 Pilot readiness support | Annex G | Pilot-operable validation support and scenario-based readiness checks | **Implemented (pilot level)** | `docs/framework_validation_checklist.md`; tests `tests/test_framework_scenarios.py`; seed scripts | Scenario/checklist assets support pilot evaluation and demonstration | **Safe to claim** | Keep claim as pilot readiness only |
| X-01 Clause-level section conformance | White paper + Annex A–G + Glossary exact sections | Exact per-clause traceability against actual section text | **Not verified** | `.docx` source files unavailable in runtime filesystem | Cannot confirm section-by-section wording fidelity | **Do not claim** | Re-run once source documents are directly accessible |

---

## PART 3 — Document-verified claim boundaries

### 1. SAFE CLAIMS
- The app implements governed KM workflows with explicit role/action/state controls and lifecycle gating.
- The app includes structured Process/ADR/KA capture with persistent governance metadata.
- The app enforces classification + access-group access controls and keeps audit logs.
- The app computes and exports a concrete KPI subset (search success, retrieval time median, freshness).
- The app exports evidence artifacts (item timeline sheets, governance snapshots, queue exports, unified snapshots).
- The app supports a pilot-oriented validation posture through scenario tests/checklists.

### 2. QUALIFIED CLAIMS
- “Framework-aligned implementation”: valid only as **partial annex coverage** with explicit gaps.
- “Multilingual support”: valid only as **strong French UI + AR/FR terminology fields**, not full Arabic UI.
- “Security/privacy support”: valid as **RBAC + classification + access groups + audit log**, not comprehensive privacy/legal compliance.
- “KPI support”: valid as **operational subset KPIs**, not full annex KPI governance framework.
- “Lifecycle/records support”: valid as **version/review/retire workflow support**, not complete retention/disposal compliance.

### 3. CLAIMS TO AVOID
- Full implementation of all white paper and annex requirements.
- Legal-grade retention/disposal compliance automation.
- Comprehensive privacy/legal compliance coverage.
- Enterprise-grade IAM/security maturity (MFA/SSO/advanced controls) implemented in-app.
- Full Arabic/French multilingual governance UI support.
- Full Annex G maturity staging implemented in software.

---

## PART 4 — Exact mismatches between framework documents and app

1. **Framework expects Arabic/French default multilingual governance; app supports French UI strongly, Arabic mostly as term fields only.**
   - Mismatch: governance workflows and full page UI are not Arabic-localized.

2. **Framework expects retention/disposal formalization; app mainly supports retirement timestamps and lifecycle states.**
   - Mismatch: no explicit retention code model, disposal date engine, disposal authorization chain, or disposal evidence ledger.

3. **Framework security/privacy annex implies broader controls; app primarily enforces RBAC/classification/access groups + audit logs.**
   - Mismatch: no MFA/SSO, no explicit privacy/legal basis workflow, no dedicated legal-handling rules engine.

4. **Framework KPI annex implies broader governed KPI catalog; app implements a measurable subset.**
   - Mismatch: search success/retrieval/freshness are formula-backed, but metadata completeness/classification correctness/compliance exceptions are not fully codified as governed KPIs.

5. **Framework deployment maturity annex is broader than current software support.**
   - Mismatch: pilot evidence and scenario validation exist, but staged maturity progression/gates are not operationalized in an application module.

6. **Framework repository rules imply richer “official version / lifecycle governance semantics.”**
   - Mismatch: version/supersede/retire exist, but explicit official-record designation and disposal linkage are under-specified.

7. **Framework annexes likely define exact legal fields; app captures many governance fields but clause-level legal-field parity remains unverified.**
   - Mismatch: cannot certify one-to-one legal-field completeness without direct annex text in environment.

---

## PART 5 — Minimum final hardening items before writing

1. **Add a minimal retention/disposal layer**
   - retention code field,
   - disposal due date computation,
   - disposal authorization + execution event logs,
   - evidence export rows for disposal decisions.

2. **Publish KPI dictionary in-repo**
   - KPI name, SQL/formula, source tables, cadence, owner, threshold, interpretation,
   - include “implemented vs planned” tagging.

3. **Add explicit privacy/legal handling baseline**
   - privacy classification handling checklist,
   - legal handling notes field(s) and evidence export,
   - explicit “not compliant by default” warning language in docs/UI if needed.

4. **Close multilingual truth gap**
   - either implement core Arabic UI localization for governance-critical screens,
   - or freeze article wording to “French UI + AR/FR terminology fields.”

5. **Run one clause-level annex crosswalk pass once source `.docx` files are mounted**
   - replace remaining Not verified rows with section-cited evidence or permanent gap flags.

---

## PART 6 — Final recommendation:

**DO ONE TINY PASS FIRST**

Tiny pass = strictly one evidence-hardening cycle before manuscript finalization:
- load the actual white paper + annex `.docx` files into the repo/runtime,
- perform a clause-level crosswalk for the 6–8 high-risk rows (retention, privacy, multilingual, KPI breadth, maturity staging),
- freeze final claim wording directly from that crosswalk.

This pass is small but high-impact: it removes residual “Not verified” risk and prevents over-claiming during peer review.

---

## WRITING DECISION

**DO ONE TINY PASS FIRST**

Reason (concise):
1. Core workflow/governance claims are strong enough for writing.
2. But annex-critical claims (retention, privacy/legal, Arabic UI, KPI breadth, maturity staging) remain partially evidenced.
3. The requested source `.docx` files were not available in this runtime, blocking section-level proof.
4. A short clause-level crosswalk pass will materially de-risk reviewer challenge.
5. After that pass, the article can proceed with stable claim boundaries and low overstatement risk.
