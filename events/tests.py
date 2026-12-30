
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import timedelta

from django.db import close_old_connections, connection
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from registrations.models import Registration
from services.event_service import EventValidationError, cancel_event, create_event, update_event
from services.registration_service import RegistrationError, register_student

from .models import Event

class BusinessRuleTests(TestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(
            username='organizer',
            password='Pass!12345',
            role=User.Role.ORGANIZER,
        )
        self.student = User.objects.create_user(
            username='student',
            password='Pass!12345',
            role=User.Role.STUDENT,
        )
        self.event = Event.objects.create(
            title='کارگاه برنامه‌نویسی',
            description='توضیح',
            category=Event.Category.WORKSHOP,
            start_time=timezone.now() + timedelta(days=2),
            end_time=timezone.now() + timedelta(days=2, hours=2),
            location='سالن ۱',
            capacity=1,
            organizer=self.organizer,
        )

    def test_r1_capacity_never_exceeded_by_waiting_registration(self):
        first = register_student(student=self.student, event_id=self.event.id)
        second_user = User.objects.create_user(
            username='student2',
            password='Pass!12345',
            role=User.Role.STUDENT,
        )
        second = register_student(student=second_user, event_id=self.event.id)
        confirmed = Registration.objects.filter(
            event=self.event,
            status=Registration.Status.CONFIRMED,
        ).count()
        self.assertEqual(confirmed, 1)
        self.assertEqual(first.status, Registration.Status.CONFIRMED)
        self.assertEqual(second.status, Registration.Status.WAITLISTED)

    def test_r2_waiting_list_adds_to_end_in_registration_order(self):
        users = [
            User.objects.create_user(
                username=f'waiter{i}',
                password='Pass!12345',
                role=User.Role.STUDENT,
            )
            for i in range(3)
        ]
        register_student(student=self.student, event_id=self.event.id)
        registrations = [
            register_student(student=user, event_id=self.event.id)
            for user in users
        ]
        waiting = list(
            Registration.objects.filter(
                event=self.event,
                status=Registration.Status.WAITLISTED,
            ).order_by('created_at', 'id')
        )
        self.assertEqual([item.id for item in waiting], [item.id for item in registrations])

    def test_r3_cancelling_confirmed_registration_promotes_first_waiter(self):
        waiter = User.objects.create_user(
            username='waiter',
            password='Pass!12345',
            role=User.Role.STUDENT,
        )
        register_student(student=self.student, event_id=self.event.id)
        promoted = register_student(student=waiter, event_id=self.event.id)
        from services.registration_service import cancel_registration
        cancel_registration(student=self.student, event_id=self.event.id)
        promoted.refresh_from_db()
        self.assertEqual(promoted.status, Registration.Status.CONFIRMED)

    def test_r4_duplicate_registration_blocked_at_service_and_database(self):
        register_student(student=self.student, event_id=self.event.id)
        with self.assertRaises(RegistrationError):
            register_student(student=self.student, event_id=self.event.id)
        with self.assertRaises(Exception):
            Registration.objects.create(
                student=self.student,
                event=self.event,
                status=Registration.Status.CONFIRMED,
            )

    def test_r5_past_event_register_and_cancel_are_blocked(self):
        self.event.start_time = timezone.now() - timedelta(minutes=1)
        self.event.save()
        with self.assertRaises(RegistrationError):
            register_student(student=self.student, event_id=self.event.id)

        future = Event.objects.create(
            title='رویداد قابل لغو',
            description='توضیح',
            category=Event.Category.SEMINAR,
            start_time=timezone.now() + timedelta(hours=2),
            end_time=timezone.now() + timedelta(hours=3),
            location='سالن',
            capacity=2,
            organizer=self.organizer,
        )
        register_student(student=self.student, event_id=future.id)
        future.start_time = timezone.now() - timedelta(minutes=1)
        future.save()
        from services.registration_service import cancel_registration
        with self.assertRaises(RegistrationError):
            cancel_registration(student=self.student, event_id=future.id)

    def test_cancel_button_is_available_for_registered_student_before_start(self):
        register_student(student=self.student, event_id=self.event.id)
        self.client.force_login(self.student)
        response = self.client.get(reverse('event_detail', args=[self.event.id]))
        self.assertContains(response, 'لغو ثبت‌نام')

    def test_registration_history_cannot_be_removed_after_event_cancellation(self):
        from services.registration_service import cancel_registration

        register_student(student=self.student, event_id=self.event.id)
        cancel_event(organizer=self.organizer, event_id=self.event.id)
        with self.assertRaises(RegistrationError):
            cancel_registration(student=self.student, event_id=self.event.id)
        self.assertTrue(Registration.objects.filter(student=self.student, event=self.event).exists())

    def test_r6_capacity_cannot_drop_below_confirmed_count(self):
        register_student(student=self.student, event_id=self.event.id)
        with self.assertRaises(EventValidationError):
            update_event(
                organizer=self.organizer,
                event_id=self.event.id,
                data={
                    'title': self.event.title,
                    'description': self.event.description,
                    'category': self.event.category,
                    'start_time': self.event.start_time,
                    'end_time': self.event.end_time,
                    'location': self.event.location,
                    'capacity': 0,
                },
            )

    def test_r7_cancelled_event_hidden_from_public_but_visible_in_history(self):
        register_student(student=self.student, event_id=self.event.id)
        cancel_event(organizer=self.organizer, event_id=self.event.id)
        self.client.force_login(self.student)
        public = self.client.get(reverse('event_list'))
        self.assertNotContains(public, self.event.title)
        history = self.client.get(reverse('my_events'))
        self.assertContains(history, self.event.title)


class PermissionTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='Pass!12345', role=User.Role.ORGANIZER)
        self.other = User.objects.create_user(username='other', password='Pass!12345', role=User.Role.ORGANIZER)
        self.student = User.objects.create_user(username='student', password='Pass!12345', role=User.Role.STUDENT)
        self.event = Event.objects.create(
            title='رویداد',
            description='توضیح',
            category=Event.Category.OTHER,
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=1),
            location='مکان',
            capacity=10,
            organizer=self.owner,
        )

    def test_organizer_cannot_edit_another_organizers_event(self):
        self.client.force_login(self.other)
        response = self.client.post(reverse('event_edit', args=[self.event.id]), {
            'title': 'تغییر نام',
            'description': 'توضیح',
            'category': Event.Category.OTHER,
            'start_time': (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),
            'end_time': (timezone.now() + timedelta(days=2, hours=1)).strftime('%Y-%m-%dT%H:%M'),
            'location': 'مکان',
            'capacity': 10,
        })
        self.event.refresh_from_db()
        self.assertEqual(self.event.title, 'رویداد')
        self.assertIn(response.status_code, (403, 302))

    def test_student_cannot_access_create_event(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse('event_create'))
        self.assertEqual(response.status_code, 403)


class EventCreationTests(TestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(
            username='creating-organizer',
            password='Pass!12345',
            role=User.Role.ORGANIZER,
        )
        self.client.force_login(self.organizer)

    def test_organizer_can_create_event_with_datetime_local_values(self):
        response = self.client.post(reverse('event_create'), {
            'title': 'رویداد تازه',
            'description': 'توضیحات رویداد',
            'category': Event.Category.WORKSHOP,
            'start_time': '2027-01-10T10:00',
            'end_time': '2027-01-10T12:00',
            'location': 'سالن اصلی',
            'capacity': '20',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Event.objects.filter(title='رویداد تازه', organizer=self.organizer).exists())

    def test_invalid_event_dates_show_visible_validation_error(self):
        response = self.client.post(reverse('event_create'), {
            'title': 'رویداد نامعتبر',
            'description': 'توضیحات رویداد',
            'category': Event.Category.WORKSHOP,
            'start_time': '2027-01-10T12:00',
            'end_time': '2027-01-10T10:00',
            'location': 'سالن اصلی',
            'capacity': '20',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'رویداد ذخیره نشد')
        self.assertContains(response, 'زمان پایان باید پس از زمان شروع باشد')

class ConcurrentRegistrationTests(TransactionTestCase):

    def setUp(self):
        self.organizer = User.objects.create_user(
            username='concurrent-organizer',
            password='Pass!12345',
            role=User.Role.ORGANIZER,
        )

        self.students = [
            User.objects.create_user(
                username=f'concurrent-student-{i}',
                password='Pass!12345',
                role=User.Role.STUDENT,
            )
            for i in range(2)
        ]

        self.event = Event.objects.create(
            title='رویداد ثبت‌نام هم‌زمان',
            description='تست ظرفیت هم‌زمان',
            category=Event.Category.WORKSHOP,
            start_time=timezone.now() + timedelta(days=2),
            end_time=timezone.now() + timedelta(days=2, hours=2),
            location='سالن تست',
            capacity=1,
            organizer=self.organizer,
        )

    def test_concurrent_registrations_do_not_exceed_capacity(self):
        if connection.vendor != 'postgresql':
            self.skipTest(
                'این تست باید روی PostgreSQL اجرا شود.'
            )

        barrier = Barrier(2)

        def register(student_id):
            close_old_connections()
            try:
                student = User.objects.get(pk=student_id)
                barrier.wait(timeout=20)

                registration = register_student(
                    student=student,
                    event_id=self.event.id,
                )
                return registration.status
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    register,
                    [student.id for student in self.students],
                )
            )

        confirmed_count = Registration.objects.filter(
            event=self.event,
            status=Registration.Status.CONFIRMED,
        ).count()

        waiting_count = Registration.objects.filter(
            event=self.event,
            status=Registration.Status.WAITLISTED,
        ).count()

        self.assertEqual(confirmed_count, 1)
        self.assertEqual(waiting_count, 1)
        self.assertCountEqual(
            results,
            [
                Registration.Status.CONFIRMED,
                Registration.Status.WAITLISTED,
            ],
        )
