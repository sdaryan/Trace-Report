# Trace Report v1.0.0 — candidate release notes

Trace Report brings local material traceability to a four-sheet Persian workbook. This first distribution of report design 4.1 includes a synthetic starter dataset generator, annual totals, searchable intermediate routes, unit validation and optional count-only summaries. The public layout is generated in Python. No original workbook, organization mapping or working macro host ships here.

## Downloads

Until the owner approves distribution, use only the candidate files from the maintainer. After publication choose **Releases → v1.0.0 → Assets** and download one ZIP plus `SHA256SUMS`. Python 3.11+ is required. Neither archive is an executable or a bundled Python interpreter.

- **Portable:** extract to a new directory. Use a prepared environment or `python -m pip install --require-hashes -r requirements.txt`. Run `python trace_report.py --demo sample`.
- **Setup:** extract, run `python install_runtime.py` once to create a fresh `.venv` and install hash-checked wheels. Run `.venv/bin/python trace_report.py --demo sample` or `.venv\Scripts\python.exe trace_report.py --demo sample` on Windows. Installation requires pip access to the wheels. Setup refuses an existing `.venv`.
- **Source:** use the repository ZIP for Node, developer tools, guides and tests. Read `QUICKSTART.md` in each runtime archive.

## SHA-256 · local candidate

| File | SHA-256 |
| --- | --- |
| Trace-Report-1.0.0-Portable.zip | `5d5b8f935251a4989ecda594c53b8b77f72769621eb85d3c073abed836c517c2` |
| Trace-Report-1.0.0-Setup.zip | `a56eea1053ab102727c75f397689067bc91e8c565c064986745effb5220f5d73` |

From the download directory run `sha256sum -c SHA256SUMS` with both ZIPs present, or `Get-FileHash -Algorithm SHA256 .\Trace-Report-1.0.0-Setup.zip` for one Windows download. Stop if the digest differs from the corresponding trusted manifest. The release workflow regenerates the table for the actual build. ZIP compression versions can change hashes. A checksum alone is not a publisher signature.

## Compatibility and open issues

Use Latin digits for significant leading zeros. Review ambiguous mappings; the sterile count is a proxy, not certified production. Excel desktop, the separate VBA host, the Windows batch launcher and live providers still need acceptance testing. The original MIT grant remains intact. Confirm rights before redistribution.
