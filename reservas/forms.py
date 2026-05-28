from django import forms
from django.core.exceptions import ValidationError
from .models import Reserva

CURSOS_VALIDOS = [
    '1°A','1°B','2°A','2°B','3°A','3°B','4°A','4°B',
    '5°A','5°B','6°A','6°B','7°A','7°B','8°A','8°B',
    '1°MA','1°MB','2°MA','2°MB','3°MA','3°MB','4°MA','4°MB',
]


class ReservaForm(forms.ModelForm):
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
            'hora_fin': forms.TimeInput(attrs={
                'type': 'time',
                'step': '1800',
                'class': 'form-control',
            }),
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
            'hora_fin': 'Hora de fin',
            'observaciones': 'Observaciones',
        }

    def clean_curso(self):
        curso = self.cleaned_data.get('curso', '').strip()
        if curso not in CURSOS_VALIDOS:
            raise ValidationError(f'Curso inválido. Elige uno de la lista.')
        return curso
