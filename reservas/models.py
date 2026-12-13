from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Service(models.Model):
    name = models.CharField(max_length=100)
    duration_minutes = models.PositiveSmallIntegerField()
    price = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class Appointment(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    starts_at = models.DateTimeField(db_index=True)
    ends_at = models.DateTimeField(editable=False)

    def clean(self):
        if not self.service_id or not self.starts_at:
            return
        self.ends_at = self.starts_at + timedelta(minutes=self.service.duration_minutes)
        overlap = Appointment.objects.filter(
            starts_at__lt=self.ends_at,
            ends_at__gt=self.starts_at,
        ).exclude(pk=self.pk)
        if overlap.exists():
            raise ValidationError("Ese horario ya está reservado.")

    def __str__(self):
        return f"{self.client} - {self.service} - {self.starts_at}"