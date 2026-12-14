# Trace Report · ردیابی مصرف مواد و بهرها

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

گزارش فارسی چهارشیتی شامل مصرف تفصیلی، جمع مواد به تفکیک بچ، مسیر نیمه‌ساخته‌ها و جست‌وجوی معکوس است. فایل خام تغییر نمی‌کند و ناسازگاری واحدهای یک کد، همان ورودی را متوقف می‌کند.

## 1. نصب و اجرای نمونه

از Code → Download ZIP بگیرید، در پوشه‌ای تازه استخراج و ترمینال را در ریشه باز کنید. پایتون ۳٫۱۱ یا جدیدتر و pip لازم است. در محیط مجازی فعال اجرا کنید؛ پوشهٔ sample نباید از قبل موجود باشد.

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. کنترل نتیجه و اجرای واقعی

در شیت چهارم فایل sample/raw-.xlsx در B2 عبارت M1 را وارد کنید؛ یک مسیر باید پیدا شود. برای گزارش واقعی، مرجع مجاز list.xlsx را کنار اسکریپت قرار دهید. عنوان ستون‌های شیت اول را دقیقاً مطابق نمونه بنویسید.

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

در حالت پوشه فقط سطح اول پردازش و خروجی موجود رد می‌شود. اجرای تکی نیز خروجی قبلی را حفظ می‌کند. فایل‌ها را منتشر نکنید. تحلیل هوشمند اختیاری است و اجرای آفلاین فقط دو شمارش را خلاصه می‌کند.

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ **سلب مسئولیت و شرایط بهره‌برداری تجاری:**
> این پروژه یک ابتکار مستقل و شخصی است که صرفاً با اهداف آموزشی، علمی و پژوهشی (Research & Academic Purposes) توسعه یافته است. هرگونه بهره‌برداری تجاری، بازتولید صنعتی یا به‌کارگیری در سامانه‌های انتفاعی منوط به اخذ مجوز رسمی، صریح و مکتوب از ناشر و صاحب منابع اصلی این پروژه است. توسعه‌دهنده هیچ‌گونه مسئولیتی در قبال استفاده‌های خارج از اهداف پژوهشی یا تجاری‌سازی غیرمجاز نمی‌پذیرد.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
