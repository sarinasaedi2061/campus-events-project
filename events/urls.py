from django.urls import path

from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('my/', views.my_events, name='my_events'),
    path('create/', views.event_create, name='event_create'),
    path('<int:event_id>/', views.event_detail, name='event_detail'),
    path('<int:event_id>/edit/', views.event_edit, name='event_edit'),
    path('<int:event_id>/cancel/', views.event_cancel, name='event_cancel'),
    path('<int:event_id>/confirmed/', views.confirmed_participants, name='confirmed_participants'),
    path('<int:event_id>/waiting/', views.waiting_list, name='waiting_list'),
]
