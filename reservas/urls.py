from django.urls import path
from . import views

urlpatterns = [
    path('', views.calendario, name='calendario'),
    path('reservar/', views.nueva_reserva, name='nueva_reserva'),
    path('panel/', views.admin_reservas, name='admin_reservas'),
    path('panel/<int:pk>/editar/', views.editar_reserva, name='editar_reserva'),
    path('panel/<int:pk>/eliminar/', views.eliminar_reserva, name='eliminar_reserva'),
]
