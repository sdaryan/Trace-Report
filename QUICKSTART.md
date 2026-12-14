# Trace Report 1.0.0 · Python 3.11+ and pip
Extract into a new folder. Setup: run `python install_runtime.py` once. Portable: supply a Python environment with `python -m pip install --require-hashes -r requirements.txt`. Internet or a local wheel cache is required for installation. No bundled Python, Office or private data.

After Setup replace `python` below with `.venv/bin/python` (Windows: `.venv\Scripts\python.exe`). Run `python trace_report.py --demo sample` with a new directory. Inspect `sample/raw-.xlsx`, sheet four, B2 = `M1`.

For real use place a trusted mapping named `list.xlsx` beside the script (headers `کد` and `مرکز کاری`). Follow `sample/raw.xlsx` exactly for the first sheet of each input. Run `python trace_report.py raw.xlsx`. Use a dedicated input directory for batch runs. Reject mixed units; check ambiguous centers manually. Use only trusted workbooks. Do not run concurrent jobs in the same folder. Never publish the workbooks. AI is separate and off by default. See LICENSE and LICENSE-MIT before use.
