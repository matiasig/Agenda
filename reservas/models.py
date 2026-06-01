from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from datetime import datetime


class Reserva(models.Model):
    SALA_CHOICES = [
        ('computacion', 'Lab. Computación'),
        ('ciencias', 'Lab. Ciencias'),
    ]

    sala = models.CharField(max_length=20, choices=SALA_CHOICES, default='computacion', verbose_name='Sala')
    creado_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, verbose_name='Creado por')
    profesor = models.CharField(max_length=200, verbose_name='Profesor')
    curso = models.CharField(max_length=100, verbose_name='Curso')
    asignatura = models.CharField(max_length=200, verbose_name='Asignatura')
    fecha = models.DateField(verbose_name='Fecha')
    hora_inicio = models.TimeField(verbose_name='Hora de inicio')
    hora_fin = models.TimeField(verbose_name='Hora de fin')
    observaciones = models.TextField(blank=True, verbose_name='Observaciones')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creada el')

    class Meta:
        ordering = ['fecha', 'hora_inicio']
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'

    def clean(self):
        errors = {}

        if self.hora_inicio and self.hora_fin and self.fecha:
            # Validar que hora de inicio sea en punto o y media
            if self.hora_inicio.minute not in (0, 30):
                errors['hora_inicio'] = 'La hora de inicio debe ser en punto o y media (ej: 8:00, 8:30).'

            if errors:
                raise ValidationError(errors)

            inicio_dt = datetime.combine(self.fecha, self.hora_inicio)
            fin_dt = datetime.combine(self.fecha, self.hora_fin)
            duracion = fin_dt - inicio_dt

            if duracion.total_seconds() <= 0:
                raise ValidationError({'hora_fin': 'La hora de fin debe ser posterior a la hora de inicio.'})

            if duracion.total_seconds() < 2700:  # 45 min = 2700 seg
                raise ValidationError({'hora_fin': 'La duración mínima es 1 bloque (45 minutos).'})

            if duracion.total_seconds() > 5400:  # 1:30 = 90 min = 5400 seg
                raise ValidationError({'hora_fin': 'La duración máxima es 2 bloques (1 hora 30 minutos).'})

            # Verificar conflictos con otras reservas en la misma sala
            conflictos = Reserva.objects.filter(fecha=self.fecha, sala=self.sala).exclude(pk=self.pk)
            for r in conflictos:
                if self.hora_inicio < r.hora_fin and r.hora_inicio < self.hora_fin:
                    raise ValidationError(
                        f'Ya existe una reserva en ese horario: {r.profesor} — {r.asignatura} '
                        f'({r.hora_inicio.strftime("%H:%M")} – {r.hora_fin.strftime("%H:%M")})'
                    )

    def __str__(self):
        return (
            f'{self.profesor} | {self.asignatura} | '
            f'{self.fecha} {self.hora_inicio.strftime("%H:%M")}–{self.hora_fin.strftime("%H:%M")}'
        )

    @property
    def duracion_minutos(self):
        inicio_dt = datetime.combine(self.fecha, self.hora_inicio)
        fin_dt = datetime.combine(self.fecha, self.hora_fin)
        return int((fin_dt - inicio_dt).total_seconds() / 60)

    @property
    def duracion_label(self):
        mins = self.duracion_minutos
        h = mins // 60
        m = mins % 60
        if h and m:
            return f'{h}h {m}min'
        elif h:
            return f'{h}h'
        return f'{m}min'
