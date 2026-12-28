from django.db import IntegrityError, transaction
from django.db.models import Count
from django.utils import timezone

from events.models import Event
from registrations.models import Registration


class RegistrationError(ValueError):
    pass


class RegistrationPermissionError(PermissionError):
    pass


@transaction.atomic
def register_student(*, student, event_id):
    if student.role != student.Role.STUDENT:
        raise RegistrationPermissionError('فقط دانشجویان می‌توانند ثبت‌نام کنند.')

    event = Event.objects.select_for_update().select_related('organizer').get(pk=event_id)
    if event.status != Event.Status.ACTIVE:
        raise RegistrationError('این رویداد لغو شده است.')
    if event.start_time <= timezone.now():
        raise RegistrationError('زمان ثبت‌نام برای این رویداد به پایان رسیده است.')

    if Registration.objects.filter(student=student, event=event).exists():
        raise RegistrationError('شما قبلاً برای این رویداد ثبت‌نام کرده‌اید.')

    confirmed_count = Registration.objects.filter(
        event=event,
        status=Registration.Status.CONFIRMED,
    ).count()
    registration_status = (
        Registration.Status.CONFIRMED
        if confirmed_count < event.capacity
        else Registration.Status.WAITLISTED
    )
    try:
        return Registration.objects.create(
            student=student,
            event=event,
            status=registration_status,
        )
    except IntegrityError as exc:
        raise RegistrationError('ثبت‌نام تکراری است.') from exc


@transaction.atomic
def cancel_registration(*, student, event_id):
    event = Event.objects.select_for_update().get(pk=event_id)
    if event.status != Event.Status.ACTIVE:
        raise RegistrationError('ثبت‌نام رویداد لغو شده قابل تغییر نیست.')
    if event.start_time <= timezone.now():
        raise RegistrationError('پس از شروع رویداد، لغو ثبت‌نام امکان‌پذیر نیست.')

    try:
        registration = Registration.objects.select_for_update().get(
            student=student,
            event=event,
        )
    except Registration.DoesNotExist as exc:
        raise RegistrationError('ثبت‌نامی برای لغو یافت نشد.') from exc

    was_confirmed = registration.status == Registration.Status.CONFIRMED
    registration.delete()

    if was_confirmed:
        earliest_waitlisted = (
            Registration.objects.select_for_update()
            .filter(event=event, status=Registration.Status.WAITLISTED)
            .order_by('created_at', 'id')
            .first()
        )
        if earliest_waitlisted:
            earliest_waitlisted.status = Registration.Status.CONFIRMED
            earliest_waitlisted.save(update_fields=['status'])
    return True


def waiting_list_position(registration):
    if registration.status != Registration.Status.WAITLISTED:
        return None
    waiting = list(
        Registration.objects.filter(
            event=registration.event,
            status=Registration.Status.WAITLISTED,
        ).order_by('created_at', 'id')
    )
    for position, item in enumerate(waiting, start=1):
        if item.id == registration.id:
            return position
    return None
