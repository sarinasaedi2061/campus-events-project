
سامانه مدیریت و ثبت‌نام رویدادهای دانشگاهی
این پروژه یک سامانه تحت وب برای مشاهده، ایجاد و ثبت‌نام رویدادهای دانشگاهی است که با رابط فارسی و راست‌چین طراحی شده است.
ویژگی‌ها
نقش‌های دانشجو، برگزارکننده و مدیر
جستجوی عنوان و فیلتر دسته‌بندی
ثبت‌نام تأییدشده و صف انتظار با ارتقای خودکار
مدیریت مالکیت رویدادها توسط برگزارکننده
حفظ تاریخچه رویدادهای لغوشده
رابط واکنش‌گرا با Bootstrap RTL
محدودیت‌های پایگاه‌داده و تست هم‌زمانی PostgreSQL
فناوری‌ها
Python و Django 5.2
PostgreSQL
Bootstrap 5 RTL
GitHub Actions
Render و Neon PostgreSQL
WhiteNoise و Gunicorn
ابزار هوش مصنوعی
در توسعه پروژه از GitHub Copilot به‌عنوان دستیار کدنویسی استفاده شده است. کدهای پیشنهادی بررسی و در صورت نیاز اصلاح شده‌اند.
ساختار پروژه
config/ — تنظیمات و مسیریابی پروژه
accounts/ — مدیریت کاربران، احراز هویت و داشبوردها
events/ — مدیریت رویدادها و منطق ثبت‌نام
.github/ — تنظیمات GitHub Actions
templates/ — قالب‌های صفحات
static/ — فایل‌های CSS و استاتیک
اجرای محلی
ابتدا محیط مجازی را ایجاد و وابستگی‌ها را نصب کنید:
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
پس از راه‌اندازی PostgreSQL و تنظیم متغیرهای محیطی، دستورات زیر را اجرا کنید:
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
متغیرهای محیطی
متغیر
توضیح
DATABASE_URL
نشانی اتصال به PostgreSQL
DJANGO_SECRET_KEY
کلید محرمانه Django
DJANGO_DEBUG
فعال یا غیرفعال‌کردن حالت توسعه
ALLOWED_HOSTS
هاست‌های مجاز
CSRF_TRUSTED_ORIGINS
مبدأهای مجاز برای CSRF
SECURE_SSL_REDIRECT
فعال‌سازی هدایت HTTPS
در صورت تنظیم‌نشدن DATABASE_URL، تنظیمات پایگاه‌داده می‌توانند از متغیرهای POSTGRES_DB، POSTGRES_USER، POSTGRES_PASSWORD، POSTGRES_HOST و POSTGRES_PORT استفاده کنند.
مقادیر محرمانه نباید در مخزن عمومی منتشر شوند.
مهاجرت‌ها و تست‌ها
برای بررسی پروژه و اجرای تست‌های خودکار:
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.venv\Scripts\python.exe manage.py test
تست هم‌زمانی ثبت‌نام باید روی PostgreSQL اجرا شود و اجرای آن با SQLite جایگزین نمی‌شود.
تست‌ها در هر بار Push از طریق GitHub Actions اجرا می‌شوند.
حساب‌های آزمایشی نسخه آنلاین
نقش
نام کاربری
رمز عبور
مدیر
admin_demo
Admin12345
برگزارکننده
organizer
Organizer12345
دانشجو
ثبت‌نام از طریق سایت
—
استقرار روی Render و Neon
پروژه روی Render مستقر شده و از PostgreSQL استفاده می‌کند.
Build Command:
./build.sh
Start Command:
gunicorn config.wsgi:application
متغیرهای محیطی موردنیاز باید در تنظیمات سرویس Render تعریف شوند.
لینک‌ها
مخزن GitHub:
https://github.com/sarinasaedi2061/campus-events-project
نسخه آنلاین:
https://campus-events-project.onrender.com
GitHub Actions:
https://github.com/sarinasaedi2061/campus-events-project/actions
