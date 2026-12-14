# Trace Report · Прослеживаемость материалов и партий

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

Локальный отчёт содержит четыре листа на персидском языке: расход, итоги по партиям, маршруты полуфабрикатов и обратный поиск. Исходник не меняется. Если единицы измерения одного кода различаются, файл отклоняется.

## 1. Установка и пример

Выберите Code → Download ZIP и распакуйте архив в новую папку. В корне проекта откройте терминал и активируйте виртуальное окружение с Python 3.11 или новее и pip. Папки sample ещё не должно быть.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. Проверка и обработка

Введите M1 в B2 четвёртого листа sample/raw-.xlsx. Должен появиться один маршрут. Для своих данных поместите разрешённый справочник list.xlsx рядом со скриптом и точно повторите заголовки первого листа примера.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

Вложенные папки не обрабатываются, готовые отчёты пропускаются. В одиночном режиме замена также запрещена. Не публикуйте книги. Необязательная автономная сводка использует лишь два счётчика.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ Независимый личный проект только для образования и научных исследований. Коммерческое использование, промышленное воспроизведение и монетизация требуют предварительного прямого письменного разрешения первоначального издателя и владельца исходных материалов. Автор не отвечает за неразрешённую коммерциализацию и применение вне исследований.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
