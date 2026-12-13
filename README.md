# Bookly

Sistema de reservas para una peluquería, hecho con Django 6.1 y MariaDB 12.3.

## Funciones
- Registro, inicio y cierre de sesión
- Reservar y cancelar horas propias
- Bloqueo de reservas que se cruzan
- Atención de lunes a sábado, de 10:00 a 19:00
- Panel de administración

## Instalación (Windows)
Requiere Python 3.13 y MariaDB 10.11 o superior.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Crear en MariaDB la base `bookly_db` y un usuario con permisos sobre ella.
Luego crear un archivo `.env` junto a `manage.py`:

```
DEBUG=True
DB_USER=tu_usuario
DB_PASSWORD='tu_clave'
SECRET_KEY='tu_clave_secreta'
```

El puerto configurado en `config/settings.py` es 3307.

```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Crear los servicios en `/admin` y abrir http://127.0.0.1:8000

## Pruebas
`python manage.py test reservas` ejecuta 11 pruebas: horarios, cruces,
cancelación, acceso y registro. El usuario de la base necesita permisos
sobre `test_bookly_db`.

## Seguridad
- Secretos fuera del código, en `.env`
- Usuario de base de datos propio, sin usar root
- Cada persona solo puede cancelar sus reservas

## Decisión técnica
Cada reserva guarda su hora de término. Dos reservas chocan si cada una
empieza antes de que termine la otra.

## Pendiente
- Limitar los intentos de inicio de sesión
- Evitar el cruce entre dos solicitudes simultáneas
- Publicar una demo