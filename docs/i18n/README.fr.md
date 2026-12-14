# Trace Report · Traçabilité des matières et des lots

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

Le rapport local comporte quatre feuilles en persan : consommation, totaux par lot, parcours des produits semi-finis et recherche inversée. Le fichier source reste intact. Des unités différentes pour un même code entraînent le rejet du fichier.

## 1. Installation et exemple

Sélectionnez Code → Download ZIP et décompressez dans un nouveau dossier. Depuis la racine, utilisez un environnement virtuel actif avec Python 3.11 ou ultérieur et pip. Le dossier sample ne doit pas encore exister.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. Vérification et utilisation

Saisissez M1 en B2 sur la quatrième feuille de sample/raw-.xlsx. Un parcours doit apparaître. Placez le référentiel autorisé list.xlsx près du script et reprenez exactement les en-têtes de la première feuille de l’exemple.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

Le traitement par dossier ignore les sous-dossiers et les sorties existantes. Aucun écrasement en mode individuel. Ne publiez pas les classeurs. La synthèse hors ligne facultative utilise uniquement deux compteurs.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ Projet personnel indépendant réservé à l’enseignement et à la recherche universitaire et scientifique. Toute exploitation commerciale, reproduction industrielle ou monétisation nécessite l’autorisation écrite, expresse et préalable de l’éditeur d’origine et du propriétaire des sources. L’auteur décline toute responsabilité en cas de commercialisation non autorisée ou d’usage hors recherche.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
