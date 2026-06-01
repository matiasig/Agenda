GRUPOS_ADMIN_LAB = {'Admin Ciencias', 'Admin Computación'}
GRUPO_PROFESOR = 'Profesor'


def roles_usuario(request):
    if not request.user.is_authenticated:
        return {'es_admin_lab': False, 'es_solo_profesor': False, 'puede_ver_panel': False}

    grupos = set(request.user.groups.values_list('name', flat=True))
    es_admin_lab = request.user.is_staff or request.user.is_superuser or bool(grupos & GRUPOS_ADMIN_LAB)
    es_solo_profesor = GRUPO_PROFESOR in grupos and not es_admin_lab

    return {
        'es_admin_lab': es_admin_lab,
        'es_solo_profesor': es_solo_profesor,
        'puede_ver_panel': es_admin_lab or es_solo_profesor,
    }
