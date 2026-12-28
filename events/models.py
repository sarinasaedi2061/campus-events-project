from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Event(models.Model):
    class Category(models.TextChoices):
        WORKSHOP = 'Workshop', 'کارگاه'
        SEMINAR = 'Seminar', 'سمینار'
        COMPETITION = 'Competition', 'مسابقه'
        SCIENTIFIC_VISIT = 'Scientific Visit', 'بازدید علمی'
        OTHER = 'Other', 'سایر'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        CANCELLED = 'cancelled', 'لغو شده'

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=Category.choices)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='organized_events',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('start_time',)
        indexes = [
            models.Index(fields=['status', 'start_time'], name='event_public_idx'),
            models.Index(fields=['category', 'status'], name='event_category_idx'),
        ]

    def clean(self):
        super().clean()
        if self.end_time and self.start_time and self.end_time <= self.start_time:
            raise ValidationError({'end_time': 'زمان پایان باید پس از زمان شروع باشد.'})
        if self.capacity is not None and self.capacity < 1:
            raise ValidationError({'capacity': 'ظرفیت باید حداقل یک نفر باشد.'})

    def __str__(self):
        return self.title
