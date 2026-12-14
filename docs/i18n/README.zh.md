# Trace Report · 物料消耗与批次追溯

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

本工具在本地生成四张波斯语工作表：消耗明细、分批汇总、半成品流向和反向查询。源文件保持不变。同一物料编码的单位不一致时，该文件将被拒绝。

## 1. 安装与示例

选择 Code → Download ZIP，解压到新目录，在项目根目录打开终端。使用 Python 3.11 以上版本和 pip，在已激活的虚拟环境中运行。请确保 sample 目录尚不存在。

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. 验证和实际使用

打开 sample/raw-.xlsx，在第四张表的 B2 输入 M1，应显示一条路径。处理实际数据前，请把获准使用的 list.xlsx 放在脚本旁，并严格沿用示例首张表中的列名。

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

目录模式仅扫描顶层并跳过已有输出。单文件模式也不会覆盖。请勿上传工作簿。可选的离线分析仅汇总两个计数。

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ 本项目是独立的个人项目，仅供教学、学术和研究使用。商业利用、工业复制或营利性部署须事先取得原发布者和源材料权利人的明确书面许可。作者不对未经授权的商业化或非研究用途承担责任。
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
