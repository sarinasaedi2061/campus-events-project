from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from events.models import Event
from registrations.models import Registration

from .forms import PersianLoginForm, SignUpForm


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('student_dashboard')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = PersianLoginForm(request, data=request.POST)
        print("POST DATA:", request.POST.dict().keys())
        print("USERNAME:", request.POST.get("username"))
        print("LOGIN ERRORS:", form.errors)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = PersianLoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def student_dashboard(request):
    if request.user.role != request.user.Role.STUDENT:
        return redirect('home')
    registrations = Registration.objects.filter(student=request.user).select_related('event')
    return render(request, 'accounts/student_dashboard.html', {'registrations': registrations})


@login_required
def organizer_dashboard(request):
    if request.user.role != request.user.Role.ORGANIZER:
        return redirect('home')
    events = Event.objects.filter(organizer=request.user).order_by('-created_at')
    return render(request, 'accounts/organizer_dashboard.html', {'events': events})
