from django.shortcuts import render
from django.http import FileResponse
from .forms import UploadFileForm
from .services.services import ejecutar_pasos_y_generar_excel, test_oracle_connection
from django.conf import settings
from django.http import Http404
import os
from os.path import basename
from django.contrib.auth.decorators import login_required
from django.http import StreamingHttpResponse
from wsgiref.util import FileWrapper  # al inicio del archivo
from django.shortcuts import render, redirect
from .services.services import ejecutar_pasos_y_generar_excel



@login_required
def procesar_ft005(request):
    if request.method != 'POST':
        return redirect('ft005:index_ft005')

    try:
        # Capturar los parámetros del formulario
        fecha_inicio = request.POST.get("fecha_inicio")
        fecha_fin = request.POST.get("fecha_fin")

        # Validar que no estén vacíos
        if not fecha_inicio or not fecha_fin:
            request.session['error'] = "Debe ingresar fecha de inicio y fecha de fin"
            return redirect('ft005:index_ft005')

        # Pasar las fechas a la función
        archivo_generado, error = ejecutar_pasos_y_generar_excel(fecha_inicio, fecha_fin)

        if error:
            request.session['error'] = error
        else:
            request.session['archivo_generado'] = archivo_generado
    except Exception as e:
        request.session['error'] = f"Error al procesar: {e}"

    return redirect('ft005:index_ft005')



@login_required
def index_ft005(request):
    """Muestra la página principal de FT005"""
    archivo_generado = request.session.get('archivo_generado', None)
    error = request.session.pop('error', None)
    
    fecha_inicio = None
    fecha_fin = None

    if request.method == 'POST':
        fecha_inicio = parse_date(request.POST.get('fecha_inicio'))
        fecha_fin = parse_date(request.POST.get('fecha_fin'))

        # Aquí podrías pasar esas fechas a tu script que genera el archivo
        if fecha_inicio and fecha_fin:
            # ejemplo: llamar a tu función que consulta BD
            # generar_archivo(fecha_inicio, fecha_fin)
            request.session['archivo_generado'] = "plano_ft005.xlsx"
    
    
    return render(request, 'ft005/index.html', {
        'archivo_generado': archivo_generado,
        'nombre_archivo': archivo_generado, 
        'error': error,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin
    })

@login_required
def generar_y_mostrar_archivo(request):
    if request.method != 'POST':
        return redirect('ft005:index_ft005')

    try:
        fecha_inicio = request.POST.get("fecha_inicio")
        fecha_fin = request.POST.get("fecha_fin")

        if not fecha_inicio or not fecha_fin:
            request.session['error'] = "Debe ingresar fecha de inicio y fecha de fin"
            return redirect('ft005:index_ft005')

        nombre_archivo, error = ejecutar_pasos_y_generar_excel(fecha_inicio, fecha_fin)
        if error:
            request.session['error'] = error
        else:
            request.session['archivo_generado'] = nombre_archivo
            request.session.pop('error', None)
    except Exception as e:
        request.session['error'] = f'Error al procesar: {e}'
        request.session.pop('archivo_generado', None)

    return redirect('ft005:index_ft005')

    
    
@login_required
def descargar_plano(request, nombre_archivo):
    """Descarga el archivo generado"""
    safe_filename = os.path.basename(nombre_archivo)
    file_path = os.path.join(settings.BASE_DIR, 'descargas', safe_filename)

    if os.path.exists(file_path):
        wrapper = FileWrapper(open(file_path, 'rb'))
        response = StreamingHttpResponse(wrapper, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
        return response
    else:
        raise Http404("El archivo no fue encontrado.")