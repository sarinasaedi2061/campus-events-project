# Campus Events

سامانه مدیریت و ثبت‌نام رویدادهای دانشگاهی، پیاده‌سازی‌شده با Django، PostgreSQL و رابط فارسی RTL.

## ویژگی‌ها
- نقش‌های دقیق دانشجو، برگزارکننده و مدیر
- جستجوی عنوان و فیلتر دسته‌بندی
- ثبت‌نام تأییدشده و صف انتظار با ارتقای خودکار
- مدیریت مالکیت رویدادها توسط برگزارکننده
- حفظ تاریخچه رویدادهای لغو شده
- رابط واکنش‌گرا با Bootstrap RTL
- محدودیت‌های پایگاه‌داده و تست همزمانی PostgreSQL

## فناوری‌ها
- Python و Django 5.2
- PostgreSQL
- Bootstrap 5 RTL
- GitHub Actions
- Render و Neon PostgreSQL
- WhiteNoise و Gunicorn

## ساختار
```text
config/           تنظیمات و routing
accounts/         کاربر سفارشی، احراز هویت و داشبوردها
events/           مدل، فرم و مدیریت رویدادها
registrations/    مدل و عملیات ثبت‌نام
services/         منطق کسب‌وکار و تراکنش‌ها
templates/        قالب‌های فارسی
static/           CSS و فایل‌های استاتیک
tests/            تست‌های اپ‌ها
```

## اجرای محلی
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
docker run -d --name campus-postgres \
  -e POSTGRES_DB=campus_events \
  -e POSTGRES_USER=campus \
  -e POSTGRES_PASSWORD=campus \
  -p 5432:5432 postgres:16-alpine
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py runserver
```

## متغیرهای محیطی
| متغیر | توضیح |
|---|---|
| `DATABASE_URL` | نشانی PostgreSQL؛ برای Neon یا Render کامل است |
| `DJANGO_SECRET_KEY` | کلید محرمانه Django |
| `DJANGO_DEBUG` | `True` برای توسعه، `False` برای تولید |
| `ALLOWED_HOSTS` | هاست‌های مجاز جداشده با کاما |
| `CSRF_TRUSTED_ORIGINS` | مبدأهای HTTPS مجاز برای CSRF |
| `SECURE_SSL_REDIRECT` | هدایت HTTPS در تولید |

بدون `DATABASE_URL`، تنظیمات از `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` و `POSTGRES_PORT` استفاده می‌کند.

## مهاجرت‌ها و تست
```bash
.venv/bin/python manage.py makemigrations
.venv/bin/python manage.py migrate
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py test
```

تست همزمانی روی PostgreSQL نیاز به PostgreSQL دارد و نباید با SQLite تفسیر شود.

## حساب‌های نمایشی
نمونه‌داده فقط برای توسعه و استقرار آزمایشی است:

| نقش | نام کاربری | رمز عبور |
|---|---|---|
| دانشجو | `student_demo` | `Campus!2026` |
| برگزارکننده | `organizer_demo` | `Campus!2026` |
| مدیر | `admin_demo` | `Campus!2026` |

دستور ایجاد: `python manage.py seed_demo`

## استقرار روی Render و Neon
1. یک پایگاه Neon بسازید و `DATABASE_URL` را بگیرید.
2. پروژه را به GitHub متصل کنید.
3. در Render از گزینه Web Service و فایل `render.yaml` یا تنظیم دستی استفاده کنید.
4. Build Command را `./build.sh` و Start Command را `gunicorn config.wsgi:application` قرار دهید.
5. متغیرهای `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `ALLOWED_HOSTS` و `SECURE_SSL_REDIRECT=True` را تنظیم کنید.
6. یک بار `python manage.py migrate` و در صورت نیاز `python manage.py seed_demo` اجرا کنید.

استقرار واقعی یا اثبات آن اجرا نشده است؛ Deployment فقط آماده‌سازی شده است.
