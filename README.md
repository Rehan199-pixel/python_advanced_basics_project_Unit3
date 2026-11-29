# Server Log Analyzer

Read a UTF-8 log, filter ERROR/CRITICAL records using a lambda with `filter()`, calculate counts and timestamp ranges, and write a clear `error_report.txt`. The included sample has 8 valid records, 1 malformed nonblank line, 2 ERROR records, and 1 CRITICAL record.

## Requirements and local setup

Python **3.10+** (3.11 recommended). Open this folder in VS Code, PyCharm, or a terminal. In VS Code, choose the `.venv` interpreter using **Python: Select Interpreter**.

```bash
python --version
python -m venv .venv
```

Activate the environment:
- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- Windows Command Prompt: `.venv\Scripts\activate.bat`

No third-party libraries are required. `requirements.txt` is intentionally dependency-free:

```bash
python -m pip install -r requirements.txt
```

Run from this repository's root:

```bash
python log_analyzer.py
```

If your system uses `python3` or `py` instead of `python`, substitute that command consistently. If PowerShell blocks activation, use `.venv\Scripts\python.exe` directly instead of changing your system security policy.

## Assignment requirements covered

- `os.path.exists` checks the source; `with open(...)` manages both files.
- `parse_log_line(line)` validates date, time, status, and message.
- `generate_report(data)` returns formatted text and handles no-error input safely.
- `len`, `min`, `max`, and string methods demonstrate built-in functions.
- CLI `try`/`except` handles missing files, permissions, UTF-8 decoding, invalid paths, and other OS failures without an unhandled traceback.

## Usage notes and testing scope

### Input format
```text
2026-01-15 08:06:00 ERROR Database connection timeout
```
One record per line: `YYYY-MM-DD HH:MM:SS LEVEL message`. Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL (case-insensitive). Blank lines are ignored. Malformed lines are counted and skipped. Timestamps are naive local values with no timezone conversion; messages retain internal spaces. Records are sorted chronologically in the report.

### Required success and missing-file demonstrations
From the repository root:
```bash
python log_analyzer.py
python log_analyzer.py --input definitely_missing.txt
```
The first creates/replaces `error_report.txt` and exits 0. The second prints a friendly error to stderr, exits 1, and does not create or modify a report. Automated tests exercise both scenarios. Tests also simulate read/write permission failures without depending on the current OS user permissions.

Custom paths:
```bash
python log_analyzer.py --input server_logs.txt --output my_report.txt
```
Relative paths are relative to your current working directory. The output parent directory must exist. The selected output file **is replaced** on success; do not point it at a valuable file. Source/output identity checks reject identical paths, symlinks resolving to the same source, and hard links. This is a local trusted-file utility, not a security boundary against concurrent hostile filesystem changes. Report writes are not atomic; a disk/write failure can leave a partial output. Records are held in memory, suitable for the assignment's small daily logs.

Tests cover parsing, malformed dates/statuses, empty/no-error logs, chronological summary, missing files, permission errors, undecodable bytes, and same-file/hard-link protection.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

Tests use the standard-library `unittest` runner and run without interactive input. `.github/workflows/tests.yml` is configured to run the tests on Python 3.10, 3.11, 3.12, and 3.13 for pushes and pull requests. The delivered code was tested locally on Python 3.13.18; remote Actions runs have not been started or verified.

## Repository contents

- `log_analyzer.py` — implementation and entry point.
- `tests/` — automated regression tests.
- `requirements.txt` — setup dependencies.
- `.github/workflows/tests.yml` — continuous-integration configuration.
- `README.md` — setup, usage, scope, and limitations.

## Learning note

Prepared from the supplied Unit 3 assignment brief. Study the code, run the tests, and adapt it as needed under your course's submission and AI-assistance rules. No author name, license, GitHub account, or institutional affiliation has been invented.

Additional deliverable: `server_logs.txt` provides the sample input required by the brief.
