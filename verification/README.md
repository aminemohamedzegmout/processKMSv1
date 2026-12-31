# Verification guide for ProcessKMS 1.1.1

Use a fresh directory with no working data. Install the pin file matching your interpreter and its linked Tcl/Tk runtime. The pins include the test tools. Tests with a display exercise native Tk controls. Use a desktop or a virtual X server on Linux, for example by starting the shell under `xvfb-run -a bash`.

| Environment file | Python | SQLite | Tk | ttkbootstrap |
| --- | --- | --- | --- | --- |
| python312-tk9.txt | 3.12.14 | 3.53.1 | 9.0 | 2.2.12 |
| python312-tk9-legacy.txt | 3.12.14 | 3.53.1 | 9.0 | 1.20.4 |
| python313-tk86.txt | 3.13.5 | 3.46.1 | 8.6 | 1.20.4 |

## Reproduce the checks

Run from the repository root in a fresh virtual environment. The commands use a POSIX shell. When using an existing X session, preserve XAUTHORITY if replacing HOME. The example uses a temporary application folder to avoid modifying existing profiles. The storage module opens its default database on import.

```sh
python -m pip install -r verification/python312-tk9.txt
export APPDATA="$(mktemp -d)"
export LOCALAPPDATA="$APPDATA"
python -m pytest -q
python -m scripts.seed_demo_data --db "$APPDATA/scenario.db" --validate
python -m scripts.health_example
python -m scripts.health_example --seed-day 2026-05-01 --reference-day 2026-06-30
```

The short demonstration uses seven processes and eight linked assets and exercises ten checks. The full example uses eight procedures and fifteen assets. It fixes draft activity and review submission times to the supplied seed day. On 30 June 2026 the same-day fixture scores 40 points. It has four coverage gaps, one overdue asset, four missing schedules and five records with governance issues. Setting the seed day to 1 May yields 31 points. The 13 governance findings then affect eight distinct records. These controlled snapshots are independent of wall-clock time.

To create a separate full demonstration database, run `python -m scripts.seed_demo_data_full --all --db new-demo.db`. Seeders refuse an existing target. The demo files are separate from the default application database.

## Coverage protocol

Run the commands below in separate fresh application directories. The list in original-tests.txt selects the 34 original test modules from v1.0.0, including two image assertions updated to avoid a deprecated Pillow API. The next run selects every test. The wider run includes interface code, utilities and demonstration scripts. Each run overwrites the local coverage data file, so keep its JSON export. The separate scenario checks, supplementary desktop checks and child processes are outside these in-process statement measurements.

```sh
export APPDATA="$(mktemp -d)"
python -m coverage run --source=services,policy,data,analytics,governance,database -m pytest -q $(cat verification/original-tests.txt)
python -m coverage json -o original.json
export APPDATA="$(mktemp -d)"
python -m coverage run --source=services,policy,data,analytics,governance,database -m pytest -q
python -m coverage json -o expanded.json
export APPDATA="$(mktemp -d)"
python -m coverage run --source=. --omit='*/tests/*,*/conftest.py' -m pytest -q
python -m coverage json -o wider.json
```

## Reading the results

- The release tests exercise controlled local records. No public administration deployment or human usability study is implied.
- The six-type regressions exercise real form callbacks and SQLite using simulated inputs. The desktop test drives actual sign-in prompts in separate application processes. The French impact test exercises the real Tk panel.
- Procedure impact decisions preserve historical references. A reviewer who chooses to require a revised instruction must check the revision before recording the final disposition. A typed correction, an appropriate link, publication and a matching record are required. Software cannot certify the semantic adequacy of the change.
- Use the policy-checked application services for interactive work. The low-level database layer exists for trusted local operations, including compatibility with the original direct-write tests. It is not a network or authentication boundary.
- Missing legacy metadata, unrecorded links and ambiguous existing versions require inspection. A passing migration test demonstrates preservation of the synthetic records that were checked.
