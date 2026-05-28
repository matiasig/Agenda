from django.contrib import admin
from .models import Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ['fecha', 'hora_inicio', 'hora_fin', 'profesor', 'curso', 'asignatura', 'created_at']
    list_filter = ['fecha', 'curso', 'asignatura']
    search_fields = ['profesor', 'curso', 'asignatura']
    ordering = ['fecha', 'hora_inicio']
    date_hierarchy = 'fecha'
