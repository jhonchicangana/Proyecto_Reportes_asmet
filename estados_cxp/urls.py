from django.urls import path
from . import views

app_name = 'estados_cxp'

urlpatterns = [

    path('', views.cargar_excel, name='cargar_excel'),
    #path('estados_cxp/', views.cargar_excel, name='cargar_excel'),
    path('descargar-plano/<str:nombre_archivo>/', views.descargar_plano, name='descargar_plano'),

]
