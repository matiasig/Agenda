from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def crear_grupos(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    # Corregir Admin Ciencias (antes cubría ambas salas, ahora solo ciencias)
    Group.objects.get_or_create(name='Admin Ciencias')
    Group.objects.get_or_create(name='Admin Computación')
    Group.objects.get_or_create(name='Profesor')


def eliminar_grupos(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=['Admin Computación', 'Profesor']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('reservas', '0004_crear_grupo_admin_ciencias'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='reserva',
            name='creado_por',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to=settings.AUTH_USER_MODEL,
                verbose_name='Creado por',
            ),
        ),
        migrations.RunPython(crear_grupos, eliminar_grupos),
    ]
