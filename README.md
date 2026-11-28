# CinemaTicket V3 — fonts and bilingual movie titles

### Changes in this version
- Estedad font for headings, Vazirmatn for all other Persian text, delivered via Google Fonts (requires internet; fallback fonts are provided).
- Every displayed number is in English digit form (0–9), with Latin numeral styling; quantity inputs also use Latin fonts.
- Both Persian and English movie names appear in movie cards, film details, and reservations.
- All six movies, existing database tables, bookings, and sign-in functionality remain intact.

### Running on Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```
Browse to http://127.0.0.1:5000

**Database protection:** The project ZIP contains no `instance/cinema.db`. If you already have a database, copy your existing `instance/cinema.db` into the extracted project's `instance` folder *before* launching the server; otherwise it creates sample data automatically. Never overwrite your old database during an upgrade.

---

# CinemaTicket | سینماتیکت

پروژه ساده دانشجویی رزرو بلیت سینما با **Python + Flask + SQLite**.

## ظاهر جدید

- تم مشکی و قرمز سینمایی، بنر فیلم ویژه و ۶ فیلم انتخابی
- فونت فارسی Vazirmatn (از Google Fonts؛ در صورت قطع اینترنت Tahoma نمایش داده می‌شود)
- آیکون‌های برداری SVG محلی، بدون ایموجی
- پوسترهای آنلاین بر اساس لینک‌های ارسالی کاربر؛ اگر باز نشوند، پوستر گرافیکی محلی نمایش داده می‌شود
- سازگار با موبایل و دسکتاپ

## راه‌اندازی با PowerShell در ویندوز

ابتدا پوشه `CinemaTicket` را در VS Code باز کنید و ترمینال را داخل همان پوشه اجرا کنید.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

سپس http://127.0.0.1:5000 را باز کنید.

**مهم:** قبل از اجرای نسخه جدید، سرور قبلی را با `Ctrl+C` متوقف کنید. فایل `instance/cinema.db` قدیمی را پاک نکنید. نسخه جدید هنگام شروع، ستون‌های لازم و ۶ فیلم منتخب را اضافه می‌کند و رزروهای قبلی را حذف نمی‌کند.

## مسیرهای مهم

- `app.py`: مسیرهای Flask، ورود، ثبت نام و رزرو
- `database.py`: ساخت و ارتقای دیتابیس + ۶ فیلم
- `templates/index.html`: صفحه اصلی و بنر
- `templates/_movie_cards.html`: کارت فیلم‌ها
- `templates/movie_detail.html`: جزئیات و سانس‌ها
- `templates/base.html`: سربرگ، منو و فوتر
- `static/css/style.css`: رنگ‌ها، فونت و طراحی واکنش‌گرا
- `static/icons/`: آیکون‌های SVG
- `static/images/`: پوسترهای جایگزین SVG

## توجه

- قیمت‌ها و سانس‌ها **نمونه و آزمایشی** هستند و به اکران واقعی مرتبط نیستند.
- تصاویر پوستر از URLهای خارجی بارگیری می‌شوند و ممکن است بعضی از آنها در دسترس نباشند. پوستر جایگزین داخل پروژه تعبیه شده است.
- برای استفاده از پوسترهای دانلود شده به‌صورت آفلاین، می‌توانید آنها را با نام‌های `odyssey.jpg`، `spiderman.jpg`، `johnwick.jpg`، `fightclub.jpg`، `batman.jpg` و `oppenheimer.jpg` در `static/images` ذخیره کنید و `poster_url` را به مسیر محلی تغییر دهید.
- برای انتشار عمومی، `SECRET_KEY` مناسب تنظیم کنید و `FLASK_DEBUG` را فعال نکنید.
