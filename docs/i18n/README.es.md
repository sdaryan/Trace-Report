# Trace Report · Trazabilidad de materiales y lotes

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

El informe local contiene cuatro hojas en persa: consumo, totales por lote, rutas de semielaborados y búsqueda inversa. El original no cambia. Si un código tiene unidades incompatibles, se rechaza ese archivo.

## 1. Instalación y ejemplo

Descarga el ZIP desde Code → Download ZIP y extráelo en una carpeta nueva. Abre una terminal en la raíz con Python 3.11 o posterior, pip y un entorno virtual activo. La carpeta sample no debe existir.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. Verificación y uso real

En sample/raw-.xlsx escribe M1 en B2 de la cuarta hoja. Debe aparecer una ruta. Para datos reales, coloca un list.xlsx autorizado junto al script y copia exactamente los encabezados de la primera hoja del ejemplo.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

El modo carpeta no entra en subcarpetas y omite salidas existentes. Tampoco se sobrescriben archivos en modo individual. No publiques libros. El análisis local opcional resume solo dos recuentos.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ Proyecto personal e independiente, exclusivamente educativo, académico y de investigación. Todo uso comercial, reproducción industrial o monetización requiere autorización previa, expresa y escrita del editor original y del titular de las fuentes. El autor no responde de la explotación no autorizada ni del uso ajeno a la investigación.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
