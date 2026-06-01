from django import forms
from django.core.exceptions import ValidationError
from datetime import datetime, date, timedelta
from .models import Reserva

CURSOS_VALIDOS = [
    '1°A','1°B','2°A','2°B','3°A','3°B','4°A','4°B',
    '5°A','5°B','6°A','6°B','7°A','7°B','8°A','8°B',
    '1°MA','1°MB','2°MA','2°MB','3°MA','3°MB','4°MA','4°MB',
]

BLOQUES_CHOICES = [
    (1, '1 bloque — 45 min'),
    (2, '2 bloques — 1h 30min'),
]


class ReservaForm(forms.ModelForm):
    bloques = forms.TypedChoiceField(
        choices=BLOQUES_CHOICES,
        coerce=int,
        label='Duración',
        initial=1,
        widget=forms.RadioSelect(attrs={'class': 'btn-check'}),
    )

    class Meta:
        model = Reserva
        fields = ['sala', 'profesor', 'curso', 'asignatura', 'fecha', 'hora_inicio', 'hora_fin', 'observaciones']
        widgets = {
            'sala': forms.Select(attrs={
                'class': 'form-select',
            }),
            'profesor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Juan Pérez',
                'autocomplete': 'off',
            }),
            'curso': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 3°A',
                'autocomplete': 'off',
                'list': 'cursos-list',
            }),
            'asignatura': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Matemáticas',
                'autocomplete': 'off',
            }),
            'fecha': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
            }),
            'hora_inicio': forms.TimeInput(attrs={
                'type': 'time',
                'step': '1800',
                'class': 'form-control',
            }),
            'hora_fin': forms.HiddenInput(),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Opcional...',
            }),
        }
        labels = {
            'sala': 'Sala',
            'profesor': 'Profesor',
            'curso': 'Curso',
            'asignatura': 'Asignatura',
            'fecha': 'Fecha',
            'hora_inicio': 'Hora de inicio',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        salas_permitidas = kwargs.pop('salas_permitidas', None)
        super().__init__(*args, **kwargs)
        self.fields['hora_fin'].required = False
        if salas_permitidas is not None:
            self.fields['sala'].choices = [
                (k, v) for k, v in Reserva.SALA_CHOICES if k in salas_permitidas
            ]
        if self.instance.pk and self.instance.hora_inicio and self.instance.hora_fin:
            inicio = datetime.combine(self.instance.fecha, self.instance.hora_inicio)
            fin = datetime.combine(self.instance.fecha, self.instance.hora_fin)
            mins = int((fin - inicio).total_seconds() / 60)
            self.initial['bloques'] = 2 if mins > 45 else 1

    def clean_curso(self):
        curso = self.cleaned_data.get('curso', '').strip()
        if curso not in CURSOS_VALIDOS:
            raise ValidationError('Curso inválido. Elige uno de la lista.')
        return curso

    def clean(self):
        cleaned_data = super().clean()
        hora_inicio = cleaned_data.get('hora_inicio')
        bloques = cleaned_data.get('bloques')

        if hora_inicio is not None and bloques is not None:
            inicio_dt = datetime.combine(date.today(), hora_inicio)
            fin_dt = inicio_dt + timedelta(minutes=45 * int(bloques))
            cleaned_data['hora_fin'] = fin_dt.time()

        return cleaned_data
