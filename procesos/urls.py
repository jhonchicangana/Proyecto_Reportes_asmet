from django.urls import path
from . import views

app_name = 'procesos'

urlpatterns = [
    #path('menu/', views.menu_principal, name='Menu Principal'),
    path('', views.subir_archivo, name='subir_archivo'),
    path('', views.menu_principal, name='menu_principal'),
    path('descargar/', views.descargar_archivo, name='descargar_archivo'),
]
