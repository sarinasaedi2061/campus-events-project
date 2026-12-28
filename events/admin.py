from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'organizer', 'status', 'start_time', 'capacity')
    list_filter = ('category', 'status', 'start_time')
    search_fields = ('title', 'location')
