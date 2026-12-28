from django.urls import path

from . import views

urlpatterns = [
    path('events/<int:event_id>/register/', views.register, name='register_event'),
    path('events/<int:event_id>/cancel-registration/', views.cancel, name='cancel_registration'),
]
