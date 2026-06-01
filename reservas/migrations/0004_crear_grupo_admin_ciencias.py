from django.db import migrations


def crear_grupo(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.get_or_create(name='Admin Ciencias')


def eliminar_grupo(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name='Admin Ciencias').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('reservas', '0003_reemplazar_lab_movil_por_ciencias'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(crear_grupo, eliminar_grupo),
    ]
