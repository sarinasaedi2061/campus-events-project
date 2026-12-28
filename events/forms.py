from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    start_time = forms.DateTimeField(
        label='زمان شروع',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
    )
    end_time = forms.DateTimeField(
        label='زمان پایان',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
    )

    class Meta:
        model = Event
        fields = ('title', 'description', 'category', 'start_time', 'end_time', 'location', 'capacity')
        labels = {
            'title': 'عنوان رویداد',
            'description': 'توضیحات',
            'category': 'دسته‌بندی',
            'location': 'محل برگزاری',
            'capacity': 'ظرفیت',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        self.fields['category'].widget.attrs['class'] = 'form-select'
