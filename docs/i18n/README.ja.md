# Trace Report · 材料消費とロットの追跡

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

消費明細、ロット別集計、半製品の経路、逆引き検索の4シートをペルシャ語で作成します。元ファイルは変更しません。同一コードに複数の単位があるファイルは処理を中止します。

## 1. インストールとサンプル

Code → Download ZIP から取得し、新しいフォルダーに展開します。プロジェクト直下で Python 3.11 以降と pip を含む仮想環境を有効にします。sample はまだ作成しないでください。

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. 動作確認と利用方法

sample/raw-.xlsx の4枚目の B2 に M1 を入力します。経路が1件表示されます。実データでは使用許可のある list.xlsx をスクリプトと同じ場所に置き、サンプル先頭シートの列名を正確に使用してください。

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

フォルダー処理ではサブフォルダーと既存の出力を除外します。単一ファイルも上書きしません。ブックを公開しないでください。任意のオフライン分析では2つの件数のみを要約します。

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ 本プロジェクトは教育・学術・研究のみを目的とした独立した個人の取り組みです。商用利用、工業的複製、収益化には、原発行者と原資料の所有者による事前の明示的な書面許可が必要です。無断の商用展開や研究目的外の利用について、開発者は責任を負いません。
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
