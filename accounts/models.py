from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'دانشجو'
        ORGANIZER = 'organizer', 'برگزارکننده'
        ADMIN = 'admin', 'مدیر'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('username',)
        indexes = [models.Index(fields=['role'], name='accounts_role_idx')]

    def save(self, *args, **kwargs):
        if self.role not in self.Role.values:
            raise ValueError('نقش کاربر نامعتبر است.')
        super().save(*args, **kwargs)
