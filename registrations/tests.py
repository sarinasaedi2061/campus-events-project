import threading

from django.db import close_old_connections
from django.test import TransactionTestCase
from django.utils import timezone
from datetime import timedelta

from accounts.models import User
from events.models import Event

from .models import Registration
from services.registration_service import register_student


class ConcurrentRegistrationTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.organizer = User.objects.create_user(
            username='concurrent-organizer',
            password='Pass!12345',
            role=User.Role.ORGANIZER,
        )
        self.event = Event.objects.create(
            title='رویداد همزمان',
            description='تست PostgreSQL',
            category=Event.Category.COMPETITION,
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=2),
            location='سالن',
            capacity=2,
            organizer=self.organizer,
        )
        self.users = [
            User.objects.create_user(
                username=f'race-user-{index}',
                password='Pass!12345',
                role=User.Role.STUDENT,
            )
            for index in range(8)
        ]

    def test_concurrent_registrations_never_exceed_capacity(self):
        barrier = threading.Barrier(len(self.users))
        results = []

        def register(user):
            close_old_connections()
            barrier.wait()
            try:
                result = register_student(student=user, event_id=self.event.id)
                results.append(result.status)
            finally:
                close_old_connections()

        threads = [threading.Thread(target=register, args=(user,)) for user in self.users]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        confirmed_count = Registration.objects.filter(
            event=self.event,
            status=Registration.Status.CONFIRMED,
        ).count()
        waitlisted_count = Registration.objects.filter(
            event=self.event,
            status=Registration.Status.WAITLISTED,
        ).count()
        self.assertEqual(confirmed_count, 2)
        self.assertEqual(waitlisted_count, 6)
        self.assertEqual(len(results), 8)
