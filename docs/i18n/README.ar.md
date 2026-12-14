# Trace Report · تتبّع استهلاك المواد والدُفعات

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

يُنشئ البرنامج محليًا تقريرًا بأربع أوراق بالفارسية: تفاصيل الاستهلاك، والإجماليات حسب الدفعة، ومسارات المنتجات نصف المصنّعة، والبحث العكسي. لا يتغيّر الملف الأصلي، ويُرفض الملف إذا اختلفت الوحدات للرمز نفسه.

## 1. التثبيت وتجربة المثال

نزّل الملف من Code → Download ZIP وفكّ الضغط في مجلد جديد. افتح الطرفية في جذر المشروع وفعّل بيئة افتراضية فيها Python 3.11 أو أحدث وpip. يجب ألّا يكون مجلد sample موجودًا.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. التحقق والتشغيل الفعلي

اكتب M1 في الخلية B2 بالورقة الرابعة من sample/raw-.xlsx. يُفترض ظهور مسار واحد. ضع المرجع المصرّح به list.xlsx بجانب البرنامج، والتزم بعناوين أعمدة الورقة الأولى كما وردت في المثال.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

لا يشمل وضع المجلد المجلدات الفرعية ويتخطّى المخرجات الموجودة. ولا يُستبدل الناتج في وضع الملف الواحد. لا تنشر المصنفات. يلخّص التحليل الاختياري دون اتصال عددين فقط.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ هذه مبادرة شخصية مستقلة لأغراض تعليمية وأكاديمية وبحثية حصرًا. يتطلّب أي استغلال تجاري أو استنساخ صناعي أو توظيف ربحي إذنًا صريحًا ومكتوبًا مسبقًا من الناشر الأصلي وصاحب المصادر. لا يتحمّل المطوّر مسؤولية التسويق غير المصرّح به أو الاستخدام لغير البحث.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
