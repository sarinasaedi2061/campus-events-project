# Campus Events

سامانه مدیریت و ثبت‌نام رویدادهای دانشگاهی، پیاده‌سازی‌شده با Django و PostgreSQL با رابط کاربری فارسی و راست‌چین.

## ویژگی‌ها

- مدیریت نقش‌های دانشجو، برگزارکننده و مدیر
- ایجاد، ویرایش و مدیریت رویدادها
- جستجوی رویدادها و فیلتر دسته‌بندی
- ثبت‌نام در رویداد و مدیریت ظرفیت
- صف انتظار و ارتقای خودکار افراد در صورت لغو ثبت‌نام
- مدیریت دسترسی برگزارکنندگان به رویدادهای خود
- حفظ تاریخچه رویدادهای لغوشده
- رابط کاربری واکنش‌گرا و فارسی

## فناوری‌های استفاده‌شده

- Python
- Django 5.2
- PostgreSQL
- Bootstrap 5 RTL
- GitHub Actions
- Render
- Neon PostgreSQL
- Gunicorn و WhiteNoise

## ساختار پروژه

- accounts/ : مدیریت کاربران، احراز هویت و نقش‌ها
- config/ : تنظیمات اصلی پروژه
- events/ : مدیریت رویدادها
- registrations/ : مدیریت ثبت‌نام‌ها
- services/ : منطق کسب‌وکار
- templates/ : قالب‌های صفحات
- static/css/ : فایل‌های استایل
- .github/workflows/ : تنظیمات GitHub Actions
- AGENTS.md : دستورالعمل‌ها و ساختار معماری پروژه
- PROMPTS.md : پرامپت‌های استفاده‌شده در توسعه پروژه

## اجرای محلی پروژه

ابتدا محیط مجازی را ایجاد کنید:

python -m venv .venv

نصب وابستگی‌ها:

.venv\Scripts\python.exe -m pip install -r requirements.txt

سپس متغیرهای محیطی موردنیاز، از جمله `DATABASE_URL`، را تنظیم کنید.

اجرای مهاجرت‌های پایگاه داده:

.venv\Scripts\python.exe manage.py migrate

اجرای سرور:

.venv\Scripts\python.exe manage.py runserver

پس از اجرا، برنامه از طریق نشانی زیر در دسترس است:

`http://127.0.0.1:8000/`

## متغیرهای محیطی

- DATABASE_URL : نشانی اتصال به پایگاه داده PostgreSQL
- DJANGO_SECRET_KEY : کلید محرمانه Django
- DJANGO_DEBUG : فعال یا غیرفعال‌کردن حالت توسعه
- ALLOWED_HOSTS : دامنه‌های مجاز
- CSRF_TRUSTED_ORIGINS : مبدأهای مجاز برای درخواست‌های CSRF
- SECURE_SSL_REDIRECT : تنظیم هدایت به HTTPS

در صورت استفاده از تنظیمات اتصال جداگانه، متغیرهای POSTGRES_DB`، `POSTGRES_USER`، `POSTGRES_PASSWORD`، `POSTGRES_HOST و POSTGRES_PORT نیز قابل استفاده هستند.

## تست‌ها

برای اجرای تست‌های پروژه:

.venv\Scripts\python.exe manage.py test

برای بررسی وضعیت تنظیمات Django:

.venv\Scripts\python.exe manage.py check

برای بررسی وضعیت مهاجرت‌ها:

.venv\Scripts\python.exe manage.py makemigrations --check --dry-run

تست هم‌زمانی ثبت‌نام‌ها برای بررسی ظرفیت، به پایگاه داده PostgreSQL نیاز دارد.

## حساب‌های آزمایشی نسخه آنلاین

- مدیر
  - نام کاربری: admin_demo
  - رمز عبور: Admin12345

- برگزارکننده
  - نام کاربری: organizer
  - رمز عبور: Organizer12345

- دانشجو
  - دانشجویان از طریق صفحه ثبت‌نام سایت حساب کاربری ایجاد می‌کنند.

## استقرار آنلاین

پروژه روی سرویس Render مستقر شده و از PostgreSQL میزبانی‌شده روی Neon استفاده می‌کند.

- نشانی برنامه: https://campus-events-project.onrender.com
- مخزن GitHub: https://github.com/sarinasaedi2061/campus-events-project
- وضعیت اجرای تست‌ها و GitHub Actions: https://github.com/sarinasaedi2061/campus-events-project/actions

تنظیمات استقرار در فایل render.yaml قرار دارد.

- Build Command: ./build.sh
- Start Command: gunicorn config.wsgi:application

## ابزار هوش مصنوعی

در توسعه پروژه از GitHub Copilot به‌عنوان دستیار کدنویسی استفاده شده است. کدهای پیشنهادی بررسی و در صورت نیاز اصلاح شده‌اند.
