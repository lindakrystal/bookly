from datetime import datetime, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from .models import Appointment, Service


class BooklyTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', password='clave-segura-123')
        self.corte = Service.objects.create(name='Corte', duration_minutes=30, price=10000)
        today = timezone.localdate()
        self.monday = today + timedelta(days=7 - today.weekday())
        self.client.force_login(self.ana)

    def at(self, hour, minute=0, day=None):
        return timezone.make_aware(datetime.combine(day or self.monday, time(hour, minute)))

    def reserve(self, starts_at):
        return self.client.post('/', {
            'service': self.corte.pk,
            'starts_at': timezone.localtime(starts_at).strftime('%Y-%m-%dT%H:%M'),
        })

    def appointment(self, user):
        return Appointment.objects.create(
            client=user, service=self.corte,
            starts_at=self.at(11), ends_at=self.at(11, 30),
        )

    def test_reserva_valida(self):
        self.reserve(self.at(11))
        self.assertEqual(Appointment.objects.get().ends_at, self.at(11, 30))

    def test_rechaza_cruce(self):
        self.reserve(self.at(11))
        self.reserve(self.at(11, 15))
        self.assertEqual(Appointment.objects.count(), 1)

    def test_permite_la_hora_siguiente(self):
        self.reserve(self.at(11))
        self.reserve(self.at(11, 30))
        self.assertEqual(Appointment.objects.count(), 2)

    def test_rechaza_domingo(self):
        self.reserve(self.at(11, day=self.monday + timedelta(days=6)))
        self.assertFalse(Appointment.objects.exists())

    def test_rechaza_antes_de_abrir(self):
        self.reserve(self.at(9, 30))
        self.assertFalse(Appointment.objects.exists())

    def test_rechaza_si_termina_despues_del_cierre(self):
        self.reserve(self.at(18, 45))
        self.assertFalse(Appointment.objects.exists())

    def test_rechaza_fecha_pasada(self):
        self.reserve(self.at(11, day=self.monday - timedelta(days=14)))
        self.assertFalse(Appointment.objects.exists())

    def test_cancela_su_reserva(self):
        appointment = self.appointment(self.ana)
        self.client.post(f'/cancelar/{appointment.pk}/')
        self.assertFalse(Appointment.objects.exists())

    def test_no_cancela_reserva_ajena(self):
        otra = User.objects.create_user('eva', password='clave-segura-123')
        appointment = self.appointment(otra)
        response = self.client.post(f'/cancelar/{appointment.pk}/')
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Appointment.objects.exists())

    def test_exige_iniciar_sesion(self):
        self.client.logout()
        response = self.client.get('/')
        self.assertIn('/cuentas/login/', response.url)

    def test_registro_crea_usuario(self):
        self.client.logout()
        self.client.post('/registro/', {
            'username': 'luis',
            'password1': 'clave-segura-123',
            'password2': 'clave-segura-123',
        })
        self.assertTrue(User.objects.filter(username='luis').exists())