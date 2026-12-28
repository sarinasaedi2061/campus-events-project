from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from events.models import Event
from registrations.models import Registration


class Command(BaseCommand):
    help = 'ایجاد داده‌های نمایشی امن و حساب‌های نقش‌های سامانه'

    def handle(self, *args, **options):
        demo_password = 'Campus!2026'

        admin, _ = User.objects.get_or_create(
            username='admin_demo',
            defaults={'email': 'admin@example.test', 'is_staff': True, 'is_superuser': True, 'role': User.Role.ADMIN},
        )
        admin.role = User.Role.ADMIN
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password(demo_password)
        admin.save()

        organizer, _ = User.objects.get_or_create(
            username='organizer_demo',
            defaults={'email': 'organizer@example.test', 'role': User.Role.ORGANIZER},
        )
        organizer.role = User.Role.ORGANIZER
        organizer.set_password(demo_password)
        organizer.save()

        student, _ = User.objects.get_or_create(
            username='student_demo',
            defaults={'email': 'student@example.test', 'role': User.Role.STUDENT},
        )
        student.role = User.Role.STUDENT
        student.set_password(demo_password)
        student.save()

        now = timezone.now()
        Event.objects.get_or_create(
            title='کارگاه هوش مصنوعی',
            organizer=organizer,
            defaults={
                'description': 'یک کارگاه عملی درباره مفاهیم هوش مصنوعی و کاربردهای آن.',
                'category': Event.Category.WORKSHOP,
                'start_time': now + timedelta(days=5),
                'end_time': now + timedelta(days=5, hours=2),
                'location': 'سالن فناوری اطلاعات',
                'capacity': 2,
                'status': Event.Status.ACTIVE,
            },
        )

        event = Event.objects.filter(title='کارگاه هوش مصنوعی', organizer=organizer).first()
        if event:
            Registration.objects.get_or_create(
                student=student,
                event=event,
                defaults={'status': Registration.Status.CONFIRMED},
            )

        self.stdout.write(self.style.SUCCESS('داده‌های نمایشی و حساب‌ها ایجاد شدند.'))
