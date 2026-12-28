from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from services.registration_service import (
    RegistrationError,
    RegistrationPermissionError,
    cancel_registration,
    register_student,
)


@login_required
def register(request, event_id):
    if request.method != 'POST':
        return redirect('event_detail', event_id=event_id)
    try:
        registration = register_student(student=request.user, event_id=event_id)
        if registration.status == registration.Status.CONFIRMED:
            messages.success(request, 'ثبت‌نام شما تأیید شد.')
        else:
            messages.info(request, 'ظرفیت کامل است؛ شما به فهرست انتظار افزوده شدید.')
    except (RegistrationError, RegistrationPermissionError) as exc:
        messages.error(request, str(exc))
    return redirect('event_detail', event_id=event_id)


@login_required
def cancel(request, event_id):
    if request.method != 'POST':
        return redirect('event_detail', event_id=event_id)
    try:
        cancel_registration(student=request.user, event_id=event_id)
        messages.success(request, 'ثبت‌نام لغو شد؛ در صورت وجود جای خالی، نفر بعدی ارتقا یافت.')
    except RegistrationError as exc:
        messages.error(request, str(exc))
    return redirect('event_detail', event_id=event_id)
