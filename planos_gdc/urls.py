from django.urls import path
from . import views

app_name = 'planos_gdc'

urlpatterns = [
    path('', views.generar_plano, name='generar_plano'),
    path('descargar-plano/<str:nombre_archivo>/', views.descargar_plano, name='descargar_plano'),
]
