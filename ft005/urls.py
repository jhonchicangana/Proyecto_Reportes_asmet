# ft005/urls.py
from django.urls import path
from . import views

app_name = 'ft005'

urlpatterns = [
    path('', views.index_ft005, name='index_ft005'),
    path('procesar/', views.generar_y_mostrar_archivo, name='procesar_ft005'),
    #path('descargar/', views.descargar_plano, name='descargar_plano_ft005'),
    path('descargar/<str:nombre_archivo>/', views.descargar_plano, name='descargar_plano_ft005'),
]
