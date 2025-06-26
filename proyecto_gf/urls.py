"""
URL configuration for proyecto_gf project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect  # <-- AÑADE ESTO

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('estados_cxp:cargar_excel')), 
    #path('', include('procesos:procesos.urls')),
    path('facturas/', include('procesos.urls')),
    path('planos_gdc/', include('planos_gdc.urls')),# Aquí conectas la app "generacion_facturas"
    path('estados_cxp/', include('estados_cxp.urls')),
    path('planos_gds/', include('planos_gds.urls')),
    

    #path('', lambda request: redirect('cargar_excel', permanent=False)),
]
