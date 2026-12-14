# Trace Report · Materialverbrauch und Chargenrückverfolgung

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

Der lokale Bericht enthält vier persische Tabellenblätter: Verbrauch, Chargensummen, Wege der Halbfabrikate und Rückwärtssuche. Die Quelldatei bleibt unverändert. Unterschiedliche Einheiten für denselben Code führen zur Ablehnung der Datei.

## 1. Installation und Beispiel

Unter Code → Download ZIP herunterladen und in einen neuen Ordner entpacken. Im Projektstamm eine virtuelle Umgebung mit Python ab 3.11 und pip aktivieren. Der Ordner sample darf noch nicht vorhanden sein.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. Prüfung und Einsatz

In sample/raw-.xlsx auf Blatt vier M1 in B2 eingeben. Es sollte ein Weg erscheinen. Die freigegebene Zuordnung list.xlsx neben das Skript legen und die Überschriften des ersten Beispielblatts exakt übernehmen.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

Der Ordnerlauf überspringt Unterordner und bestehende Ausgaben. Auch Einzeldateien werden nicht überschrieben. Arbeitsmappen nicht veröffentlichen. Die optionale Offline-Auswertung fasst nur zwei Zählwerte zusammen.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ Dieses unabhängige Privatprojekt dient ausschließlich Lehre, Wissenschaft und Forschung. Gewerbliche Nutzung, industrielle Vervielfältigung und Monetarisierung erfordern die vorherige ausdrückliche schriftliche Genehmigung des ursprünglichen Herausgebers und des Eigentümers der Quellen. Der Autor haftet nicht für unerlaubte Vermarktung oder forschungsfremden Einsatz.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
