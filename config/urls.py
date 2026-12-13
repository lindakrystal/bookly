from django.contrib import admin
from django.urls import include, path
from reservas import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('cuentas/', include('django.contrib.auth.urls')),
    path('', views.home, name='home'),
    path('registro/', views.signup, name='signup'),
    path('cancelar/<int:pk>/', views.cancel, name='cancel'),
]