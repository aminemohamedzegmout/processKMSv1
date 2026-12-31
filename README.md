# ProcessKMS 1.1.1

A local French and English desktop system for recording procedures, managing six types of supporting knowledge, assigning reviews and tracking decisions. Version 1.1.1 is a separate corrective release based on [v1.1.0](https://github.com/aminemohamedzegmout/processKMSv1/tree/142779b66ddd25ef4281f7362740eb39bb8b4f33). Both that release and the [v1.0.0 source](https://github.com/aminemohamedzegmout/processKMSv1/tree/3ce2854f34726555e5033c34c99c1a0bc0062c68) remain available.

## Start the application

Use a Tk-enabled Python interpreter with SQLite, a graphical desktop and a fresh virtual environment. Graphviz's separately installed `dot` executable is needed for diagrams. Run these commands from the extracted source directory.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows, activate the environment with `.venv\Scripts\activate.bat` in Command Prompt. On Linux the system Tk package may need to be installed separately. An additional display is only needed on a headless system.

For a reproducible laboratory environment, use the corresponding pins in [verification](verification/README.md) in place of the general requirements. Tk and SQLite come from the Python build.

### First sign-in

Have the trusted administrator perform the first launch. They set and confirm a password for the initial administrator. There is no preset password. Create other accounts in **Administration → Employees**. Select **Passwords** in the top bar, choose the account, re-enter the administrator password and set the new account's password. Each person can change their own password. Protect the administrator credentials and keep a recovery plan for the workstation.

The application prompts for credentials at each restart and when switching users. It does not treat the last selection as a sign-in. Five failed attempts pause verification for that account for a minute. **Sign out** closes the application. Sign out before leaving a shared workstation.

Local passwords use unique salts and PBKDF2-HMAC-SHA256 with 600,000 iterations. This is an application-level check. Anyone with write access to the underlying database or executable can change application data. Protect them with operating system permissions, restrict backups and use a trusted administrator. See [Python hashlib](https://docs.python.org/3/library/hashlib.html#hashlib.pbkdf2_hmac) and [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html#pbkdf2).

## Keep older data separate

The default profile is `~/.processkms/v1.1.1/` on Linux and macOS and `%APPDATA%\ProcessKMS\v1.1.1\` on Windows. The application stores `processkms.db`, settings and logs in this profile. It never automatically opens the previous default database. A new installation starts empty.

For an optional upgrade, close both applications. Back up the old database. Before starting 1.1.1 for the first time, use the following command with a trusted source file.

```sh
python -m scripts.import_v1 "/path/to/old/processkms.db"
```

This reads the source through SQLite in read-only mode, checks the copy and creates a new destination only if it is absent. The target filesystem must support hard links. The new app adds its tables when first opened. Protect the new profile during this initial setup. A v1.0.0 copy requires initial credential enrolment. A v1.1.0 copy retains its existing local accounts and credentials. Use a separate empty profile for each trial. The old app must continue to use its own directory.

Recorded clone links can reconstruct ancestry. Inspect pre-existing invalid links, missing assignments and conflicting publications manually. The importer cannot infer data erased before the upgrade. It leaves historical approvals in place. As in the earlier version, startup may clean up aged empty drafts. Referenced drafts are protected.

## Review workflow

- The states are Draft, Under Review, Published, Superseded and Retired. Editors submit drafts. Assigned reviewers can request changes with an explanation, or approve the submitted version. Administrators have additional permissions, including retirement.
- Both review interfaces keep the ordered comments on the reviewed record. Resubmission records a distinct event. Each successor has a separate identity and history. Approving a successor supersedes its previous published version in the same transaction.
- A new procedure draft leaves the current procedure published. Publishing a successor or retiring a procedure opens a review for each directly linked draft, submitted or published asset. Periodic dates remain independent.
- Reviewers and administrators use **Processes → Impact reviews**. A decision needs a reason. A request appears in the owning Editor’s **Processes → Corrections** inbox when the Editor can view the records. Approvers can retain a historical link with justification or verify an approved correction.
- To correct published guidance, create a successor, edit the type-specific content, link it to the new procedure and submit it. If the procedure was retired without replacement, remove the obsolete link. A draft can be corrected in place. The Reviewer must inspect the approved correction before recording verification. The application checks the version relationship, edit history, approval and link, then records the evidence. A person must still assess the meaning of the new text.
- Imported outstanding requests require fresh evidence of an edit and approval. Prior decisions retain their original evidence. When a draft with a completed review is deleted, authorised staff can still find the decision in review history.
- A completed periodic review advances the date and preserves the original assignment, access group, procedure and schedule. The review calendar distinguishes decision records, articles, procedures, checklists, frequently asked questions and lessons learned.
- Search restricts matches to records the current account may view. The reader displays all six content types. Both SQLite full-text search and the fallback handle tested accented terms, separated words and literal substrings. The unfiltered Knowledge Assets list can still contain anonymous locked placeholders. A placeholder reveals the existence of a record.
- The language switch preserves search text and filters within a session. Switching accounts clears that state.

## Knowledge Health Score

The diagnostic applies to a selection containing at least one published procedure.

`H = max(0, 100 − 5C − 5O − 5S − 3G)`

- **C** counts published procedures missing a published knowledge article or decision record. Count each procedure once.
- **O** counts overdue published records. **S** counts published records without a valid next review date. These categories are mutually exclusive. Removing an overdue date cannot remove the deduction. Dates due today or in the next 30 days are advisory.
- **G** counts distinct records with governance findings. The detail table lists all findings even when several affect the same record. A record may also have a coverage or scheduling problem.
- Draft inactivity uses the last update, including procedure task changes. A stalled review uses time since the latest submission. Thresholds are strictly over 30 and 14 days respectively. Unknown dates in older records are left unknown.

The coefficients express uncalibrated design choices. Use the breakdown to identify work to do. Scores depend on repository size, date, visibility and filters. The floor can mask further deterioration. Avoid institutional rankings or claims of maturity. Version 1.1.0 used different scoring rules. Run `python -m scripts.health_example` to reproduce the dated cases in the [verification guide](verification/README.md).

## Licence and version identification

[MIT licence](LICENSE). For reproducibility, cite the exact commit, interpreter, dependencies, test selection and data dates used. Keep results for this version separate from those obtained with v1.0.0.
