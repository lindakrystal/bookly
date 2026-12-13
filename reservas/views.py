from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AppointmentForm
from .models import Appointment


@login_required
def home(request):
    form = AppointmentForm(request.POST or None)
    if form.is_valid():
        form.instance.client = request.user
        form.save()
        return redirect('home')
    appointments = Appointment.objects.filter(
        client=request.user, starts_at__gte=timezone.now()
    ).order_by('starts_at')
    return render(request, 'home.html', {'form': form, 'appointments': appointments})


@login_required
@require_POST
def cancel(request, pk):
    get_object_or_404(Appointment, pk=pk, client=request.user).delete()
    return redirect('home')


def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request, 'registration/signup.html', {'form': form})