# ProcessKMS 1.1.0

A local French and English desktop system for recording procedures, managing six types of supporting knowledge, assigning reviews and tracking decisions. Version 1.1.0 is a corrective line based on the immutable [v1.0.0 source](https://github.com/aminemohamedzegmout/processKMSv1/tree/3ce2854f34726555e5033c34c99c1a0bc0062c68).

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

The default profile is `~/.processkms/v1.1/` on Linux and macOS and `%APPDATA%\ProcessKMS\v1.1\` on Windows. The application stores `processkms.db`, settings and logs in this profile. It never automatically opens the previous default database. A new installation starts empty.

For an optional upgrade, close both applications. Back up the old database. Before starting 1.1 for the first time, use the following command with a trusted source file.

```sh
python -m scripts.import_v1 "/path/to/old/processkms.db"
```

This reads the source through SQLite in read-only mode, checks the copy and creates a new destination only if it is absent. The target filesystem must support hard links. The new app adds its tables when first opened. Protect the new profile during this initial setup. Credentials must be enrolled for its accounts. The old app must continue to use its own directory.

Recorded clone links can reconstruct ancestry. Inspect pre-existing invalid links, missing assignments and conflicting publications manually. The importer cannot infer data erased before the upgrade. It leaves historical approvals in place. As in the earlier version, startup may clean up aged empty drafts. Referenced drafts are protected.

## Review workflow

- The states are Draft, Under Review, Published, Superseded and Retired. Editors submit drafts. Assigned reviewers can request changes with an explanation, or approve the submitted version. Administrators have additional permissions, including retirement.
- Both review interfaces keep the ordered comments on the reviewed record. Resubmission records a distinct event. Each successor has a separate identity and history. Approving a successor supersedes its previous published version in the same transaction.
- A new procedure draft leaves the current procedure published. Publishing the successor or retiring the procedure opens impact reviews for linked active assets. Reviewers and administrators can use **Processes → Impact reviews**. Each decision needs a reason. Keep the historical link when appropriate or request a revision and verify it after review. The latter verification is a human judgement. The application preserves historical associations and keeps periodic dates independent.
- A completed periodic review advances the date and preserves the original assignment, access group, procedure and schedule. The review calendar distinguishes decision records, articles, procedures, checklists, frequently asked questions and lessons learned.
- Search uses SQLite full-text indexing where available and literal substring matching over all six content tables. Search filters distinguish type and status. By default each query fetches up to 100 procedures and 100 assets. Current publication, accessibility and text relevance are separate questions.

## Knowledge Health Score

For a scope containing published procedures, the diagnostic is `max(0, 100 − 5C − 5O − 3G)`. C counts each published procedure lacking a published article or decision record once. O counts overdue reviews. G counts the governance findings listed in the drill-down. Missing dates and missing validators are identified separately from overdue items. A missing validator may also constitute a governance finding. A scope without published procedures shows no score.

The weights are uncalibrated design choices. The score depends on volume, date, filters and access. It should not be used to compare institutions or establish standards conformity. Run the synthetic example and sensitivity analysis with `python -m scripts.health_example`. See the [verification guide](verification/README.md) for the fixtures, limitations and test commands.

## Licence and version identification

[MIT licence](LICENSE). For reproducibility, cite the exact commit, interpreter, dependencies, test selection and data dates used. Keep results for this version separate from those obtained with v1.0.0.
