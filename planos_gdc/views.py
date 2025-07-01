from django.shortcuts import render
from .forms import PlanoGcForm
from . import Procesamiento_planogdc  # Aquí importa tu lógica existente (renómbralo si es necesario)
import os
from django.http import FileResponse, Http404

def generar_plano(request):
    resultado = None
    archivo_generado = None
    error = None

    if request.method == 'POST':
        form = PlanoGcForm(request.POST)
        if form.is_valid():
            fecha_pago = form.cleaned_data['fecha_pago'].strftime('%d/%m/%Y')
            fecha_aut = form.cleaned_data['fecha_autorizacion'].strftime('%d/%m/%Y')
            tipos_operacion = form.cleaned_data['tipos_operacion']
            #valor_validacion = form.cleaned_data['valor_validacion']

            output_file, error = Procesamiento_planogdc.process_file(
                fecha_pago_param=fecha_pago,
                fecha_aut_param=fecha_aut,
                top_codi_param=tipos_operacion
               # validacion = valor_validacion
            )

            if output_file:
                filename = os.path.basename(output_file)  # solo el nombre, sin la ruta completa
                return render(request, 'planos_gdc/generar_plano.html', {
                    'form': form,
                    'resultado': "✅ Plano generado con éxito.",
                    'archivo_generado': filename
    })
        else:
            error = "❌ Formulario inválido. Por favor revisa los campos."
    else:
        form = PlanoGcForm()

    return render(request, 'planos_gdc/generar_plano.html', {
        'form': form,
        'resultado': resultado,
        'error': error
        
    })        


def descargar_plano(request, nombre_archivo):
    file_path = os.path.join("descargas", nombre_archivo)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True)
    else:
        raise Http404("El archivo no existe.")
        

