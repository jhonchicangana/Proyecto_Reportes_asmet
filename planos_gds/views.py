from django.shortcuts import render
from .forms import PlanoGsForm
from . import Procesamiento_gs  # Aquí importa tu lógica existente (renómbralo si es necesario)
import os
from django.http import FileResponse, Http404
from django.contrib.auth.decorators import login_required


@login_required
def generar_plano(request):
    resultado = None
    archivo_generado = None
    error = None

    if request.method == 'POST':
        form = PlanoGsForm(request.POST)
        if form.is_valid():
            fecha_pago = form.cleaned_data['fecha_pago'].strftime('%d/%m/%Y')
            fecha_aut = form.cleaned_data['fecha_autorizacion'].strftime('%d/%m/%Y')
            tipos_operacion = form.cleaned_data['tipos_operacion']
            valor_validacion = form.cleaned_data['valor_validacion']


             # 1. Ejecutar la función de validación que tienes en Procesamiento_gs
            valor_obtenido = Procesamiento_gs.validacion(
                fecha_pago_param=fecha_pago,
                fecha_aut_param=fecha_aut,
                top_codi_param=tipos_operacion
            )

            # 2. Comparar valores
        if isinstance(valor_obtenido, str) and valor_obtenido.startswith("❌"):
                error = f"❌ El valor ingresado ({valor_validacion}) no coincide con el valor calculado ({valor_obtenido})."
                return render(request, 'planos_gds/generar_plano.html', {
                    'form': form,
                    'resultado': resultado,
                    'error': error
                })

        if int(valor_validacion) != round(valor_obtenido):
                error = f"❌ El valor ingresado ({valor_validacion}) no coincide con el valor calculado ({valor_obtenido})."
                return render(request, 'planos_gdc/generar_plano.html', {
                    'form': form,
                    'resultado': resultado,
                    'error': error
                })

            # 3. Si la validación es correcta, ejecutar el procesamiento
        output_file, error = Procesamiento_planogdc.process_file(
                fecha_pago_param=fecha_pago,
                fecha_aut_param=fecha_aut,
                top_codi_param=tipos_operacion
            )


        if output_file:
                filename = os.path.basename(output_file)  # solo el nombre, sin la ruta completa
                return render(request, 'planos_gds/generar_plano.html', {
                    'form': form,
                    'resultado': "✅ Plano generado con éxito.",
                    'archivo_generado': filename
    })
        else:
            error = "❌ Formulario inválido. Por favor revisa los campos."
    else:
        form = PlanoGsForm()

    return render(request, 'planos_gds/generar_plano.html', {
        'form': form,
        'resultado': resultado,
        'error': error
        
    })       

@login_required
def descargar_plano(request, nombre_archivo):
    file_path = os.path.join("descargas", nombre_archivo)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True)
    else:
        raise Http404("El archivo no existe.")
        

