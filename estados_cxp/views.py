from django.shortcuts import render
from django.http import FileResponse
from .forms import UploadFileForm
from .procesar_cxp import main, test_oracle_connection, ejecutar_query_y_exportar
from django.conf import settings
from django.http import Http404
import os
from os.path import basename
from django.contrib.auth.decorators import login_required
from django.http import StreamingHttpResponse
from wsgiref.util import FileWrapper  # al inicio del archivo


@login_required
def cargar_excel(request):
    archivo_generado = None
    error = None
    filas = None

    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = request.FILES['archivo']
            df, error_main = main(archivo)

            if error_main:
                error = error_main
            else:
                conexion, error_con = test_oracle_connection()
                if error_con:
                    error = error_con
                else:
                    archivo_generado, error = ejecutar_query_y_exportar(conexion, df)
                    if archivo_generado:
                         request.session['archivo_generado'] = archivo_generado

    else:
        form = UploadFileForm()
        filas = request.session.pop('filas_insertadas', None)
        archivo_generado = request.session.pop('archivo_generado', None)

    return render(request, 'estados_cxp/index.html', {
    'form': form,
    'filas': filas,
    'archivo_generado': basename(archivo_generado) if archivo_generado else None,
    'error': error,
})
@login_required      
def descargar_plano(request, nombre_archivo):
    file_path = os.path.join(settings.BASE_DIR,'descargas', nombre_archivo)
    
   # if os.path.exists(file_path):
    #    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=os.path.basename(file_path))
    #else:
     #   raise Http404("El archivo no fue encontrado.")

    
    if os.path.exists(file_path):
        wrapper = FileWrapper(open(file_path, 'rb'))
        response = StreamingHttpResponse(wrapper, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        return response
    else:
        raise Http404("El archivo no fue encontrado.")