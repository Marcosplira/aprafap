from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path(
        'transparencia/exportar/',
        views.exportar_transparencia,
        name='transparencia_exportar',
    ),
    path('transparencia/', views.transparencia, name='transparencia'),
]
