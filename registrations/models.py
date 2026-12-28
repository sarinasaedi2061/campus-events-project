from django.conf import settings
from django.db import models


class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = 'Confirmed', 'تأیید شده'
        WAITLISTED = 'Waitlisted', 'در انتظار'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    status = models.CharField(max_length=20, choices=Status.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('created_at', 'id')
        constraints = [
            models.UniqueConstraint(
                fields=('student', 'event'),
                name='unique_student_event_registration',
            ),
        ]
        indexes = [
            models.Index(fields=['event', 'status', 'created_at'], name='registration_queue_idx'),
        ]

        def __str__(self):
            return f'{self.student.username} - {self.event.title}'
