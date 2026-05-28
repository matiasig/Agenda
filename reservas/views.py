from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta, time, datetime
from .models import Reserva
from .forms import ReservaForm


HORA_INICIO_DIA = 8   # 08:00
HORA_FIN_DIA = 19     # 19:00

MESES_ES = [
    '', 'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
]

DIAS_NOMBRES = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']


def get_week_dates(fecha_ref):
    monday = fecha_ref - timedelta(days=fecha_ref.weekday())
    return [monday + timedelta(days=i) for i in range(5)]


def get_time_slots():
    slots = []
    h, m = HORA_INICIO_DIA, 0
    while h < HORA_FIN_DIA:
        slots.append(time(h, m))
        m += 30
        if m >= 60:
            m = 0
            h += 1
    return slots


def get_semana_titulo(dias):
    lunes, viernes = dias[0], dias[4]
    if lunes.month == viernes.month:
        return f'{lunes.day} – {viernes.day} de {MESES_ES[lunes.month]} {lunes.year}'
    elif lunes.year == viernes.year:
        return f'{lunes.day} {MESES_ES[lunes.month]} – {viernes.day} {MESES_ES[viernes.month]} {viernes.year}'
    return f'{lunes.day} {MESES_ES[lunes.month]} {lunes.year} – {viernes.day} {MESES_ES[viernes.month]} {viernes.year}'


def build_calendar_grid(dias, reservas, slots):
    n_dias = len(dias)
    n_slots = len(slots)
    now = datetime.now()
    today = now.date()
    current_time = now.time()

    # Initialize grid
    grid = [
        [
            {
                'type': 'libre',
                'reserva': None,
                'rowspan': 1,
                'dia': dias[d],
                'slot': slots[s],
                'is_past': dias[d] < today or (dias[d] == today and slots[s] < current_time),
            }
            for d in range(n_dias)
        ]
        for s in range(n_slots)
    ]

    fecha_to_idx = {dia: idx for idx, dia in enumerate(dias)}

    for reserva in reservas:
        if reserva.fecha not in fecha_to_idx:
            continue
        d_idx = fecha_to_idx[reserva.fecha]

        covered = [
            s_idx for s_idx, slot in enumerate(slots)
            if reserva.hora_inicio <= slot < reserva.hora_fin
        ]
        if not covered:
            continue

        first = covered[0]
        rowspan = len(covered)
        is_past = grid[first][d_idx]['is_past']

        grid[first][d_idx] = {
            'type': 'inicio',
            'reserva': reserva,
            'rowspan': rowspan,
            'dia': dias[d_idx],
            'slot': slots[first],
            'is_past': is_past,
        }
        for s_idx in covered[1:]:
            grid[s_idx][d_idx] = {
                'type': 'skip',
                'reserva': None,
                'rowspan': 1,
                'dia': dias[d_idx],
                'slot': slots[s_idx],
                'is_past': False,
            }

    rows = [{'slot': slots[s], 'cells': grid[s]} for s in range(n_slots)]
    return rows


SALAS = {
    'computacion': 'Lab. Computación',
    'movil': 'Lab. Móvil (Tablets)',
}


def calendario(request):
    semana_offset = int(request.GET.get('semana', 0))
    sala = request.GET.get('sala', 'computacion')
    if sala not in SALAS:
        sala = 'computacion'

    fecha_ref = date.today() + timedelta(weeks=semana_offset)
    dias = get_week_dates(fecha_ref)
    slots = get_time_slots()

    reservas = list(Reserva.objects.filter(fecha__in=dias, sala=sala))
    calendar_data = build_calendar_grid(dias, reservas, slots)

    context = {
        'dias': list(zip(DIAS_NOMBRES, dias)),
        'calendar_data': calendar_data,
        'semana_offset': semana_offset,
        'semana_anterior': semana_offset - 1,
        'semana_siguiente': semana_offset + 1,
        'semana_titulo': get_semana_titulo(dias),
        'hoy': date.today(),
        'total_reservas_semana': len(reservas),
        'sala': sala,
        'sala_nombre': SALAS[sala],
        'salas': SALAS,
    }
    return render(request, 'reservas/calendario.html', context)


@login_required
def nueva_reserva(request):
    fecha_inicial = request.GET.get('fecha', str(date.today()))
    hora_inicial = request.GET.get('hora', '')

    sala_inicial = request.GET.get('sala', 'computacion')
    initial = {'fecha': fecha_inicial, 'sala': sala_inicial}
    if hora_inicial:
        initial['hora_inicio'] = hora_inicial
        try:
            h, m = map(int, hora_inicial.split(':'))
            m += 60
            h += m // 60
            m = m % 60
            if h < HORA_FIN_DIA:
                initial['hora_fin'] = f'{h:02d}:{m:02d}'
        except (ValueError, AttributeError):
            pass

    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, '¡Reserva creada correctamente!')
                return redirect('calendario')
            except Exception as e:
                messages.error(request, f'Error al guardar: {e}')
    else:
        form = ReservaForm(initial=initial)

    return render(request, 'reservas/nueva_reserva.html', {'form': form, 'editando': False})


@login_required
def admin_reservas(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'No tienes permisos para acceder a esta sección.')
        return redirect('calendario')

    semana_offset = int(request.GET.get('semana', 0))
    fecha_ref = date.today() + timedelta(weeks=semana_offset)
    dias = get_week_dates(fecha_ref)

    reservas_semana = Reserva.objects.filter(fecha__in=dias).order_by('fecha', 'hora_inicio')
    proximas = Reserva.objects.filter(fecha__gte=date.today()).order_by('fecha', 'hora_inicio')

    context = {
        'reservas_semana': reservas_semana,
        'proximas': proximas,
        'semana_offset': semana_offset,
        'semana_anterior': semana_offset - 1,
        'semana_siguiente': semana_offset + 1,
        'semana_titulo': get_semana_titulo(dias),
        'dias': dias,
    }
    return render(request, 'reservas/admin_reservas.html', context)


@login_required
def editar_reserva(request, pk):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'No tienes permisos.')
        return redirect('calendario')

    reserva = get_object_or_404(Reserva, pk=pk)
    if request.method == 'POST':
        form = ReservaForm(request.POST, instance=reserva)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Reserva actualizada correctamente.')
                return redirect('admin_reservas')
            except Exception as e:
                messages.error(request, f'Error: {e}')
    else:
        form = ReservaForm(instance=reserva)

    return render(request, 'reservas/nueva_reserva.html', {
        'form': form,
        'editando': True,
        'reserva': reserva,
    })


@login_required
def eliminar_reserva(request, pk):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'No tienes permisos.')
        return redirect('calendario')

    reserva = get_object_or_404(Reserva, pk=pk)
    if request.method == 'POST':
        reserva.delete()
        messages.success(request, 'Reserva eliminada.')
        return redirect('admin_reservas')

    return render(request, 'reservas/confirmar_eliminar.html', {'reserva': reserva})
