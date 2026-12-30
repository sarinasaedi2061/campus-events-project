from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from events.models import Event
from registrations.models import Registration


class Command(BaseCommand):
    help = 'ایجاد حساب‌ها و رویدادهای نمایشی سامانه'

    @transaction.atomic
    def handle(self, *args, **options):
        demo_password = 'Campus!2026'

        admin = self.get_user(
            'admin_demo',
            User.Role.ADMIN,
            demo_password,
            is_staff=True,
            is_superuser=True,
        )

        organizer = self.get_user(
            'organizer',
            User.Role.ORGANIZER,
            demo_password,
        )

        students = [
            self.get_user(f'student_demo_{i}', User.Role.STUDENT, demo_password)
            for i in range(1, 9)
        ]

        now = timezone.now()

        events_data = [
            {
                'title': 'کارگاه هوش مصنوعی',
                'description': 'کارگاه عملی آشنایی با هوش مصنوعی و کاربردهای آن.',
                'category': Event.Category.WORKSHOP,
                'days': 5,
                'capacity': 5,
                'status': Event.Status.ACTIVE,
                'confirmed': 2,
                'waitlisted': 0,
            },
            {
                'title': 'سمینار فناوری‌های نوین',
                'description': 'بررسی فناوری‌های جدید و آینده دنیای دیجیتال.',
                'category': Event.Category.SEMINAR,
                'days': 8,
                'capacity': 2,
                'status': Event.Status.ACTIVE,
                'confirmed': 2,
                'waitlisted': 0,
            },
            {
                'title': 'مسابقه برنامه‌نویسی',
                'description': 'رقابت برنامه‌نویسی دانشجویان در حل مسائل الگوریتمی.',
                'category': Event.Category.COMPETITION,
                'days': 12,
                'capacity': 2,
                'status': Event.Status.ACTIVE,
                'confirmed': 2,
                'waitlisted': 3,
            },
            {
                'title': 'بازدید علمی از مرکز فناوری',
                'description': 'بازدید گروهی از یک مرکز فعال در حوزه فناوری.',
                'category': Event.Category.SCIENTIFIC_VISIT,
                'days': 15,
                'capacity': 20,
                'status': Event.Status.ACTIVE,
                'confirmed': 0,
                'waitlisted': 0,
            },
            {
                'title': 'همایش علمی دانشگاه',
                'description': 'همایش علمی با حضور دانشجویان و استادان دانشگاه.',
                'category': Event.Category.OTHER,
                'days': 20,
                'capacity': 30,
                'status': Event.Status.CANCELLED,
                'confirmed': 0,
                'waitlisted': 0,
            },
        ]

        for data in events_data:
            event, created = Event.objects.get_or_create(
                title=data['title'],
                organizer=organizer,
                defaults={
                    'description': data['description'],
                    'category': data['category'],
                    'start_time': now + timedelta(days=data['days']),
                    'end_time': now + timedelta(days=data['days'], hours=2),
                    'location': 'دانشگاه - سالن اصلی',
                    'capacity': data['capacity'],
                    'status': data['status'],
                },
            )

            if not created:
                continue

            for student in students[:data['confirmed']]:
                Registration.objects.get_or_create(
                    student=student,
                    event=event,
                    defaults={'status': Registration.Status.CONFIRMED},
                )



            for student in students[
                data['confirmed']:data['confirmed'] + data['waitlisted']
            ]:
                Registration.objects.get_or_create(
                    student=student,
                    event=event,
                    defaults={'status': Registration.Status.WAITLISTED},
                )

        self.stdout.write(
            self.style.SUCCESS('حساب‌ها و رویدادهای نمایشی ایجاد شدند.')
        )

    def get_user(
        self,
        username,
        role,
        password,
        is_staff=False,
        is_superuser=False,
    ):
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@example.test',
                'role': role,
            },
        )
        user.role = role
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.set_password(password)
        user.save()
        return user
