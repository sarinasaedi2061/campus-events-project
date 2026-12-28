from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from events.models import Event
from registrations.models import Registration


class EventPermissionError(PermissionError):
    pass


class EventValidationError(ValueError):
    pass


def create_event(*, organizer, data):
    if organizer.role != organizer.Role.ORGANIZER:
        raise EventPermissionError('فقط برگزارکننده می‌تواند رویداد ایجاد کند.')
    event = Event(organizer=organizer, **data)
    try:
        event.full_clean()
    except ValidationError as exc:
        raise EventValidationError(str(exc)) from exc
    event.save()
    return event


@transaction.atomic
def update_event(*, organizer, event_id, data):
    event = Event.objects.select_for_update().select_related('organizer').get(pk=event_id)
    if event.organizer_id != organizer.id:
        raise EventPermissionError('شما مجاز به ویرایش این رویداد نیستید.')
    if event.status == Event.Status.CANCELLED:
        raise EventValidationError('رویداد لغو شده قابل ویرایش نیست.')

    for field, value in data.items():
        setattr(event, field, value)

    try:
        event.full_clean()
    except ValidationError as exc:
        raise EventValidationError(str(exc)) from exc
    confirmed_count = Registration.objects.filter(
        event=event,
        status=Registration.Status.CONFIRMED,
    ).count()
    if event.capacity < confirmed_count:
        raise EventValidationError(
            f'ظرفیت نمی‌تواند کمتر از تعداد {confirmed_count} ثبت‌نام تأیید شده باشد.'
        )
    event.save()
    return event


@transaction.atomic
def cancel_event(*, organizer, event_id):
    event = Event.objects.select_for_update().get(pk=event_id)
    if event.organizer_id != organizer.id:
        raise EventPermissionError('شما مجاز به لغو این رویداد نیستید.')
    event.status = Event.Status.CANCELLED
    event.save(update_fields=['status'])
    return event


def is_registration_allowed(event):
    return (
        event.status == Event.Status.ACTIVE
        and event.start_time > timezone.now()
    )
