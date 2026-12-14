# Trace Report · Rastreabilidade de materiais e lotes

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

O relatório local contém quatro planilhas em persa: consumo, totais por lote, trajetos de produtos semiacabados e busca inversa. O original é preservado. Unidades diferentes para o mesmo código invalidam o arquivo.

## 1. Instalação e exemplo

Escolha Code → Download ZIP e extraia em uma pasta nova. Abra o terminal na raiz do projeto com Python 3.11 ou superior, pip e um ambiente virtual ativo. A pasta sample ainda não deve existir.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. Verificação e uso

Digite M1 em B2 na quarta planilha de sample/raw-.xlsx. Deve aparecer um trajeto. Para dados reais, coloque a referência autorizada list.xlsx ao lado do script e mantenha os cabeçalhos da primeira planilha do exemplo.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

O modo de pasta ignora subpastas e resultados existentes. O modo individual também preserva os resultados existentes. Não publique planilhas. A análise opcional sem conexão resume somente duas contagens.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ Esta iniciativa pessoal independente destina-se exclusivamente à educação e à pesquisa acadêmica e científica. Exploração comercial, reprodução industrial ou monetização exigem autorização prévia, expressa e por escrito do editor original e do proprietário das fontes. O autor não se responsabiliza pela comercialização não autorizada nem pelo uso fora da pesquisa.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
