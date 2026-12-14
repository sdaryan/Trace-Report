# Trace Report · Excel lot traceability

![Local pipeline](docs/assets/local.gif)
[![CI](https://img.shields.io/badge/CI-not%20linked-64748b?logo=githubactions)](.github/workflows/ci.yml)
[![Terms](https://img.shields.io/badge/terms-research%20%2B%20MIT-cd8134)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)
![Languages](https://img.shields.io/badge/guides-EN%20%2B%2010-286b77)
![npx](https://img.shields.io/badge/npx-local-cb3837?logo=npm)
![AI](https://img.shields.io/badge/AI-opt--in-076755)

[فارسی](docs/i18n/README.fa.md) · [简体中文](docs/i18n/README.zh.md) · [Español](docs/i18n/README.es.md) · [العربية](docs/i18n/README.ar.md) · [Русский](docs/i18n/README.ru.md) · [Français](docs/i18n/README.fr.md) · [Deutsch](docs/i18n/README.de.md) · [日本語](docs/i18n/README.ja.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md)

Trace Report turns consumption records into a Persian, right-to-left Excel workbook. It links material lots to product lots, totals quantities by material and work center, and lets a reviewer trace a lot back from a single search cell. Report generation runs locally without Excel, macros or an AI account. Distribution **1.0.0** implements the **4.1** report design with a newly drawn public layout, not the private template.

[Release notes](RELEASE.md) · [Quick start](QUICKSTART.md) · [Security](SECURITY.md) · [Contribute](CONTRIBUTING.md) · [Developer map](AGENTS.md)

![Animation: read two Excel inputs, validate units, group lots and write four sheets](docs/assets/schematic-demo.gif)

## What to inspect

1. **Consumption** — expand product lots, centers and materials. Column H is a group total, not an annual total. The sterile-stage count estimates packaged units consumed, not certified production.
2. **Materials** — per-lot quantities and total consumption. Conflicting units for the same code reject that input; no conversion is guessed.
3. **Intermediate routes** — one path per material code starting with 4, valid material lot and product lot. Text subtotals do not duplicate numeric consumption.
4. **Reverse search** — type a code, name or lot into **B2**. Open in a spreadsheet with automatic recalculation. Output sheets stay in Persian regardless of guide language.

## Download and run

1. Use **Code → Download ZIP**, or clone the approved repository URL. Extract to a new directory. For the smaller Python archives see [Portable and Setup](RELEASE.md). Keep workbooks outside Git.
2. Install Python 3.11+ with pip and venv. Node.js 22+ with npm is optional. From the extracted source root:

```sh
python -m venv .venv
# Linux / macOS
. .venv/bin/activate
# Windows PowerShell instead: .\.venv\Scripts\Activate.ps1
python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

3. `sample` must be new. Open `sample/raw-.xlsx`, enter `M1` in sheet four, cell B2, and expect one matching route. The synthetic example has ten paths across five lots. Delete only your sample directory to reset.
4. For your own trusted data put `list.xlsx` beside `trace_report.py` or set `TRACE_DATA_DIR` to its folder. The first sheet needs `کد` and `مرکز کاری`. Match product codes to centers; review unknown or ambiguous mappings. In the raw workbook the first row of the first sheet must contain these **literal headers** (any order):

```text
نام محصول | کد محصول | بچ محصول | کد ماده | نام ماده | بچ ماده | شماره آزمایشگاه ماده | Quantity | uname
```

An optional `مرکز کاری` or `ایستگاه کاری` can disambiguate a valid mapping. Use text for identifiers and Latin digits for significant leading zeros. Use one consistent unit per material, a decimal point for fractional quantities and no unevaluated input formulas. Only process trusted files. Never submit a private workbook with an issue.

## CLI

```sh
python trace_report.py --help
python trace_report.py "raw.xlsx"
python trace_report.py "one.xlsx" "second file.xlsx"
python trace_report.py incoming/
```

The output is a sibling, `raw.xlsx` → `raw-.xlsx`. Single-file mode refuses existing outputs. Use a writable filesystem with hard links (e.g. NTFS or ext4); unsupported filesystems fail safely. Batch mode skips existing outputs and recognized reports, ignores nested directories, and continues after an individual failure. A missing mapping stops the group. Nonzero status means a failure or cancellation. Avoid concurrent writes in one directory. Check `Missing required` against the exact headers above. For Windows drag-and-drop see `Run_Report.bat` (desktop testing pending).

### Node launcher

From a source checkout, no global package install:

```sh
npx --offline trace-report-xlsx --demo example-node
# POSIX project-local compatibility command, not an npm package runner
PATH="$PWD/bin:$PATH" mpx trace-report-xlsx --help
```

`npx trace-report-xlsx` resolves locally **in this checkout** with modern npm. From elsewhere use `npx --package=/absolute/path/to/checkout trace-report-xlsx --help` only with a trusted local source. Do not fetch an unverified registry namesake. npm publication is disabled. `mpx` is not a standard npm command; if a ZIP extractor drops execute bits use `chmod +x bin/mpx bin/trace-report.cjs` first. The launcher defaults the mapping directory to the working directory. Set `TRACE_PYTHON` to override the interpreter. If the pinned wheels are missing, pip fetches them into a temporary directory, then removes that directory. `--offline` above applies to npm, not pip. Preinstall the locked runtime for fully offline processing.

## Architecture and plugins

![Local data pipeline with a separate aggregate-only provider branch](docs/assets/architecture.svg)

The report engine never calls an AI service. A separate reader extracts only **path count and represented lot count** from sheet three. Model text goes to stdout, never back to Excel. Results are advisory and may be incorrect. No credentials are needed for the report or offline summary.

```sh
python -m ai_plugins.example_plugin sample/raw-.xlsx
python -m ai_plugins.example_plugin sample/raw-.xlsx --provider density
# Set TRACE_MODEL first; run the chosen local server yourself.
python -m ai_plugins.example_plugin sample/raw-.xlsx --provider ollama
python -m ai_plugins.example_plugin sample/raw-.xlsx --provider hf-local
```

Local targets: Ollama on loopback port 11434 or a Hugging Face model served with an OpenAI-compatible chat endpoint on port 8000. Hosted options: `openai` → `OPENAI_API_KEY`, `claude` → `ANTHROPIC_API_KEY`, `huggingface` → `HF_TOKEN`. Set `TRACE_MODEL` to an available chat model ID. Export credentials securely in your process environment; `.env.example` is documentation, not auto-loaded. Only after data-owner approval add `--provider openai --allow-cloud` (or another hosted provider) to the offline command. Counts and model name leave the machine; fees and provider terms may apply. Keep local model servers offline where required.

To add a trusted plugin, pass a Python callable; no registration or directory scanning is needed:

```python
from ai_plugins import Counts, enrich

def describe(counts: Counts) -> str:
    return f"Review {counts.paths} paths across {counts.lots} lots."

print(enrich(Counts(10, 5), describe))
```

See [the reader](ai_plugins/example_plugin.py) and [mocked adapter tests](tests/test_plugins.py). Plugins execute arbitrary Python; audit code before use. No live API validation is claimed.

## Synthetic benchmark

Linux x86-64, Python 3.11.16, openpyxl 3.1.5. Median of three warm-process `run()` calls including reference loading and saving, excluding input generation, startup and AI. Five product lots, one material, one distinct path per input row. Local observations, not throughput guarantees.

| Input rows | Median seconds |
| ---: | ---: |
| 100 | 0.347 |
| 1,000 | 1.223 |

Reproduce with `python -m tools.benchmark`. Large route sets add search formulas and can increase Excel recalculation time.

## Roadmap and rights

- Validate Windows printing, BAT and the separate VBA host; investigate Excel name collisions. `TraceTools.bas` alone is not a working host.
- Verify Persian leading zeros in sheet one; extend regression coverage before changing identifiers.
- Obtain distribution approval, review translations, connect the live CI badge, and validate the draft release on GitHub. The current CI badge is intentionally neutral. After approval run `python tools/bind_badge.py OWNER/REPO`. See [release gates](docs/RELEASE.md).

[Research terms](LICENSE) apply to newly approved material only. The notice below cannot revoke the [original MIT permissions](LICENSE-MIT). No private template, organization mapping, real input, font or XLSM host is distributed.


> [!WARNING]
> ⚠️ **سلب مسئولیت و شرایط بهره‌برداری تجاری:**
> این پروژه یک ابتکار مستقل و شخصی است که صرفاً با اهداف آموزشی، علمی و پژوهشی (Research & Academic Purposes) توسعه یافته است. هرگونه بهره‌برداری تجاری، بازتولید صنعتی یا به‌کارگیری در سامانه‌های انتفاعی منوط به اخذ مجوز رسمی، صریح و مکتوب از ناشر و صاحب منابع اصلی این پروژه است. توسعه‌دهنده هیچ‌گونه مسئولیتی در قبال استفاده‌های خارج از اهداف پژوهشی یا تجاری‌سازی غیرمجاز نمی‌پذیرد.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
