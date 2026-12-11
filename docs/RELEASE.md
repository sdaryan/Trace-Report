# انتشار دستی در GitHub Releases

این پروژه اسکریپت Python با قالب XLSX کنار آن است. ZIP سورس آمادهٔ اجرا مناسب است؛ فایل exe یا Python و فونت همراه آن نیست. این فرایند خودکار چیزی را push یا منتشر نمی‌کند.

1. مجوز کد و مستندات [MIT](../LICENSE) است. پیش از انتشار، حق توزیع قالب و قواعد کاری را تأیید کنید. متن مجوز را در بسته نگه دارید و فایل خام یا گزارش واقعی را اضافه نکنید.
2. در GitHub مخزن خالی بسازید. اگر این اولین commit است، از **داخل ریشهٔ همین پروژه، نه پوشهٔ داده‌ها** اجرا کنید. `REPOSITORY_URL` را با نشانی واقعی مخزن عوض کنید. پیش از commit فهرست فایل‌ها را بازبینی کنید.

```sh
git init -b main
git add .
git diff --cached --stat
git commit -m "Prepare Trace_Report for release"
git remote add origin REPOSITORY_URL
git push -u origin main
```

3. در محیط مجازی آماده (نصب طبق README)، از commit نهایی و تمیز بسازید. `v0.1.0-rc.1` **مثال نامزد انتشار** است؛ شمارهٔ مصوب خود را در همهٔ دستورها یکسان بگذارید. برای انتشار پایدار مثلاً `v0.1.0` بگذارید.

```sh
python -m unittest discover -s tests -v
python scripts/build_release.py v0.1.0-rc.1
git status --short
git tag -a v0.1.0-rc.1 -m "Trace_Report release candidate"
git push origin v0.1.0-rc.1
```

4. در **Releases → Draft a new release**، همان tag را انتخاب کنید. در Assets هر دو فایل `dist/Trace_Report-v0.1.0-rc.1.zip` (ابزار، قالب، مستندات و تست‌ها) و فایل همراه `.zip.sha256` (کنترل سلامت دانلود) را بارگذاری کنید. CI سه سیستم‌عامل را بررسی می‌کند؛ نتیجه را قبل از انتشار ببینید. BAT را روی Windows هم دستی آزمایش کنید. برای نسخهٔ آزمایشی **Set as a pre-release** را علامت بزنید.
5. در توضیح نسخه بنویسید: تغییر نسبت به نسخهٔ قبل، نسخهٔ Python، روش نصب، سیستم‌های واقعاً آزموده‌شده و محدودیت‌های شناخته‌شده. نمونه: «تولید گزارش سه‌شیتی فارسی از فایل خام XLSX؛ Python 3.10+ لازم است. ZIP را استخراج و در Windows فایل Run_Report.bat را اجرا کنید. برای سیستم‌های دیگر README را ببینید.» سپس **Publish release**. کاربر از بخش Assets دانلود می‌کند؛ Source code خودکار GitHub جای ZIP آماده را نمی‌گیرد.

### بررسی فایل دانلودشده

در پوشهٔ حاوی هر دو فایل (نام نسخه را تطبیق دهید):

```sh
# Linux
sha256sum -c Trace_Report-v0.1.0-rc.1.zip.sha256
# macOS
shasum -a 256 -c Trace_Report-v0.1.0-rc.1.zip.sha256
```

در PowerShell خروجی اول را با ابتدای خط فایل دوم مقایسه کنید:

```powershell
(Get-FileHash .\Trace_Report-v0.1.0-rc.1.zip -Algorithm SHA256).Hash
Get-Content .\Trace_Report-v0.1.0-rc.1.zip.sha256
```

هیچ‌وقت محیط مجازی، ورودی/خروجی مشتری، کلید یا پوشهٔ دانلودهای محلی را در Assets قرار ندهید. ZIP با فهرست صریح فایل‌ها ساخته می‌شود؛ برای افزودن فایل ضروری جدید، `FILES` را هم به‌روز کنید.
