from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from registrations.models import Registration
from services.event_service import (
    EventPermissionError,
    EventValidationError,
    cancel_event,
    create_event,
    is_registration_allowed,
    update_event,
)
from services.registration_service import waiting_list_position

from .forms import EventForm
from .models import Event


def home(request):
    upcoming_events = Event.objects.filter(
        status=Event.Status.ACTIVE,
        start_time__gte=timezone.now(),
    ).select_related('organizer')[:6]
    return render(request, 'events/home.html', {'events': upcoming_events})


def event_list(request):
    events = Event.objects.filter(
        status=Event.Status.ACTIVE,
        start_time__gte=timezone.now(),
    ).select_related('organizer')
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    if query:
        events = events.filter(title__icontains=query)
    if category:
        events = events.filter(category=category)
    events = events.annotate(
        confirmed_count=Count(
            'registrations',
            filter=Q(registrations__status=Registration.Status.CONFIRMED),
        )
    )
    events = list(events)
    for event in events:
        event.remaining_capacity = max(event.capacity - event.confirmed_count, 0)
    return render(request, 'events/event_list.html', {
        'events': events,
        'query': query,
        'category': category,
        'categories': Event.Category.choices,
    })


def event_detail(request, event_id):
    event = get_object_or_404(Event.objects.select_related('organizer'), pk=event_id)
    if event.status == Event.Status.CANCELLED:
        has_registration = request.user.is_authenticated and Registration.objects.filter(
            student=request.user,
            event=event,
        ).exists()
        is_admin = request.user.is_authenticated and request.user.role == request.user.Role.ADMIN
        if not has_registration and not is_admin:
            return render(request, '403.html', status=403)
    registration = None
    position = None
    if request.user.is_authenticated:
        registration = Registration.objects.filter(student=request.user, event=event).first()
        if registration:
            position = waiting_list_position(registration)
    confirmed_count = Registration.objects.filter(
        event=event,
        status=Registration.Status.CONFIRMED,
    ).count()
    return render(request, 'events/event_detail.html', {
        'event': event,
        'registration': registration,
        'waiting_position': position,
        'confirmed_count': confirmed_count,
        'remaining_capacity': max(event.capacity - confirmed_count, 0),
        'registration_allowed': is_registration_allowed(event),
    })


@login_required
def event_create(request):
    if request.user.role != request.user.Role.ORGANIZER:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            try:
                event = create_event(organizer=request.user, data=form.cleaned_data)
                messages.success(request, 'رویداد با موفقیت ایجاد شد.')
                return redirect('event_detail', event_id=event.id)
            except (EventPermissionError, EventValidationError, ValidationError) as exc:
                messages.error(request, str(exc))
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'mode': 'create'})


@login_required
def event_edit(request, event_id):
    if request.user.role != request.user.Role.ORGANIZER:
        return render(request, '403.html', status=403)
    event = get_object_or_404(Event, pk=event_id)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            try:
                update_event(organizer=request.user, event_id=event.id, data=form.cleaned_data)
                messages.success(request, 'رویداد با موفقیت ویرایش شد.')
                return redirect('event_detail', event_id=event.id)
            except EventPermissionError as exc:
                messages.error(request, str(exc))
                return render(request, '403.html', status=403)
            except (EventValidationError, ValidationError) as exc:
                messages.error(request, str(exc))
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'mode': 'edit', 'event': event})


@login_required
def event_cancel(request, event_id):
    if request.user.role != request.user.Role.ORGANIZER:
        return render(request, '403.html', status=403)
    if request.method != 'POST':
        return render(request, '403.html', status=403)
    try:
        cancel_event(organizer=request.user, event_id=event_id)
        messages.success(request, 'رویداد لغو شد.')
    except EventPermissionError as exc:
        messages.error(request, str(exc))
        return render(request, '403.html', status=403)
    return redirect('organizer_dashboard')


@login_required
def confirmed_participants(request, event_id):
    if request.user.role != request.user.Role.ORGANIZER:
        return render(request, '403.html', status=403)
    event = get_object_or_404(Event, pk=event_id, organizer=request.user)
    registrations = Registration.objects.filter(
        event=event,
        status=Registration.Status.CONFIRMED,
    ).select_related('student').order_by('created_at', 'id')
    return render(request, 'events/confirmed_participants.html', {'event': event, 'registrations': registrations})


@login_required
def waiting_list(request, event_id):
    if request.user.role != request.user.Role.ORGANIZER:
        return render(request, '403.html', status=403)
    event = get_object_or_404(Event, pk=event_id, organizer=request.user)
    registrations = Registration.objects.filter(
        event=event,
        status=Registration.Status.WAITLISTED,
    ).select_related('student').order_by('created_at', 'id')
    return render(request, 'events/waiting_list.html', {'event': event, 'registrations': registrations})


@login_required
def my_events(request):
    if request.user.role != request.user.Role.STUDENT:
        return render(request, '403.html', status=403)
    registrations = Registration.objects.filter(student=request.user).select_related('event')
    return render(request, 'events/my_events.html', {'registrations': registrations})
