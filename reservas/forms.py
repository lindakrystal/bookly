from datetime import time, timedelta

from django import forms
from django.utils import timezone

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['service', 'starts_at']
        labels = {'service': 'Servicio', 'starts_at': 'Fecha y hora'}
        widgets = {'starts_at': forms.DateTimeInput(attrs={'type': 'datetime-local'})}

    def clean_starts_at(self):
        starts_at = self.cleaned_data['starts_at']
        if starts_at < timezone.now():
            raise forms.ValidationError("Elige una fecha futura.")
        return starts_at

    def clean(self):
        data = super().clean()
        start = data.get('starts_at')
        service = data.get('service')
        if start and service:
            start = timezone.localtime(start)
            end = start + timedelta(minutes=service.duration_minutes)
            if (start.weekday() == 6 or start.time() < time(10)
                    or end.date() != start.date() or end.time() > time(19)):
                raise forms.ValidationError(
                    f"Atendemos de lunes a sábado, de 10:00 a 19:00. "
                    f"Elegiste: {start:%d/%m/%Y %H:%M}, termina {end:%H:%M}."
                )
        return data