from django.shortcuts import render         # Para renderizar una plantilla HTML
from django.http import HttpResponse        # Para responder al navegador
from .forms import UploadFileForm  
from .conex_oracle import conectar_oracle# Importamos el formulario que creamos en forms.py
import pandas as pd                         # Usamos pandas para leer el Excel o CSV
import os    
from django.conf import settings 
from django.http import FileResponse, HttpResponse
import uuid
from datetime import datetime
from io import BytesIO
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


@login_required

# Para manejar rutas y archivos
# Create your views here.

def menu_principal(request):
    return render(request, 'procesos/menu.html')
@login_required
def subir_archivo(request):
    
    filas = None
    archivo_generado = None
    
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = request.FILES['archivo']
            proceso_param = form.cleaned_data['proceso']
            tipo_giro_param = form.cleaned_data['tipo_giro']
            
            if archivo.name.endswith('.xlsx'):
                df = pd.read_excel(archivo)
            elif archivo.name.endswith('.csv'):
                df = pd.read_csv(archivo)
            elif archivo.name.endswith('.xls'):
                df = pd.read_csv(archivo)    
            else:
                return HttpResponse("Formato no soportado. Por favor suba un .xlsx o .csv")
                #return HttpResponse(f"Archivo recibido correctamente. Filas leídas: {len(df)}") 
                  # Agregar los parámetros a cada fila
            
              # Verificar columnas esperadas
            columnas_esperadas = ['DEPARTAMENTO', 'MUNICIPIO', 'NIT', 'FECHA_EMISION_FACTURA',
                                  'CONTRATO', 'VALOR_FACTURA_GIRO', 'FORMA_CONTRATACION',
                                  'CODIGO_ENTIDAD_TERRITORIAL', 'TIPO_GIRO', 'PROCESO']

            if not all(col in df.columns for col in columnas_esperadas):
                return HttpResponse(f"⚠️ El archivo no contiene todas las columnas esperadas: {columnas_esperadas}")
            
            conn= conectar_oracle()
            if conn is None:
                return HttpResponse("Error al conectar a la base de datos")
            
            try:
                with conn.cursor() as cursor:
                    cursor.execute("truncate table tmp_facturas_yexy")
                    sql="""
                        INSERT INTO tmp_facturas_yexy 
                    (DEPARTAMENTO, MUNICIPIO, NIT, FECHA_EMISION_FACTURA, CONTRATO, VALOR_FACTURA_GIRO, FORMA_CONTRATACION, CODIGO_ENTIDAD_TERRITORIAL, TIPO_GIRO, PROCESO) 
                    VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10)
                    """
                     # Inserción fila por fila
                    for _, row in df.iterrows():
                        cursor.execute(sql, (
                            row['DEPARTAMENTO'], row['MUNICIPIO'], row['NIT'], row['FECHA_EMISION_FACTURA'],
                            row['CONTRATO'], row['VALOR_FACTURA_GIRO'], row['FORMA_CONTRATACION'],
                            row['CODIGO_ENTIDAD_TERRITORIAL'], row['TIPO_GIRO'], row['PROCESO']
                        ))

                
                # Ejecutar actualización de FACTURA_GENERADA
                    update_factura_sql = ''' 
                        UPDATE tmp_facturas_yexy A
                            SET A.FACTURA_GENERADA = (
                                SELECT FACTURA_PROVEEDOR
                                FROM (
                                    SELECT PROCESO,
                                        PV.PVD_CODA AS NIT,
                                        FA.CONTRATO,
                                        FA.DEPARTAMENTO,
                                        TO_CHAR(SYSDATE, 'YYMMDD')||'-'||       
                                        SUBSTR(CONTRATO, 0,3)||TRIM(REGEXP_REPLACE(REGEXP_SUBSTR(CONTRATO, '[^ ]+', 1, 1), '[^0-9]+','' ))||
                                        LPAD(CODIGO_ENTIDAD_TERRITORIAL, 5, 0) AS FACTURA_PROVEEDOR,       
                                        CASE 
                                            WHEN FORMA_CONTRATACION = 1 THEN 'CAPITA'
                                            WHEN FORMA_CONTRATACION = 2 THEN 'PGP'
                                        END||' '||SUBSTR(TO_CHAR(FECHA_EMISION_FACTURA, 'MONTH'), 0,3)||TO_CHAR(FECHA_EMISION_FACTURA, 'YY')||' - '||FA.DEPARTAMENTO||' - '||CONTRATO||' - '||TIPO_GIRO AS DESCRIPCION,
                                        CODIGO_ENTIDAD_TERRITORIAL
                                    FROM tmp_facturas_yexy FA
                                    INNER JOIN PO_PVDOR PV ON TO_CHAR(FA.NIT) = PV.PVD_CODA
                                    WHERE FA.PROCESO = :1
                                    AND   FA.TIPO_GIRO = :2
                                    AND   FACTURA_GENERADA IS NULL
                                ) B
                                WHERE A.PROCESO = B.PROCESO
                                AND   A.NIT = B.NIT
                                AND   A.DEPARTAMENTO = B.DEPARTAMENTO
                                AND   A.CONTRATO = B.CONTRATO
                                AND   A.CODIGO_ENTIDAD_TERRITORIAL = B.CODIGO_ENTIDAD_TERRITORIAL
                            )
                        WHERE A.PROCESO = :1
                        AND   A.TIPO_GIRO = :2
                        AND   FACTURA_GENERADA IS NULL
                    '''
# Suponemos que todos los registros son del mismo proceso y tipo_giro (ajustar si es necesario)
                    cursor.execute(update_factura_sql, [proceso_param, tipo_giro_param])
         
                    ejecutar_update_sql ='''UPDATE tmp_facturas_yexy  A
                    SET  A.DESCRIPICON_FACTURA = ( 
                                            SELECT CASE 
                                                        WHEN FORMA_CONTRATACION = 1 THEN 'CAPITA'
                                                        WHEN FORMA_CONTRATACION = 2 THEN 'PGP'
                                                END||' '||SUBSTR(TO_CHAR(FECHA_EMISION_FACTURA, 'MONTH'), 0,3)||TO_CHAR(FECHA_EMISION_FACTURA, 'YY')||' - '||DEPARTAMENTO||' - '||CONTRATO||' - '||TIPO_GIRO
                                            FROM tmp_facturas_yexy B
                                            WHERE A.FACTURA_GENERADA = B.FACTURA_GENERADA
                                            AND   B.PROCESO = :1
                                            AND   B.TIPO_GIRO = :2
                                            AND   DESCRIPICON_FACTURA IS NULL
                                        )
                                        WHERE A.PROCESO = :1
                                        AND   A.TIPO_GIRO = :2
                                        AND   DESCRIPICON_FACTURA IS NULL
                '''
                    cursor.execute(ejecutar_update_sql, [proceso_param, tipo_giro_param])
                    conn.commit()
                    
                    export_query = '''
                    SELECT NIT, PV.PVR_NOCO AS PRESTADOR, 
                        CASE WHEN FORMA_CONTRATACION = 1 THEN 'CAPITA' ELSE 'PGP' END AS FORMA_CONTRATACION,
                        CONTRATO, DEPARTAMENTO, CODIGO_ENTIDAD_TERRITORIAL, FACTURA_GENERADA, 
                        VALOR_FACTURA_GIRO AS VALOR_AUTORIZADO, DESCRIPICON_FACTURA
                    FROM tmp_facturas_yexy TMP
                    INNER JOIN PO_PVDOR PV ON TMP.NIT = PV.PVD_CODA
                    WHERE PROCESO = :1 AND TIPO_GIRO = :2
                '''
                    cursor.execute(export_query, [proceso_param, tipo_giro_param])
  
                    columnas = [col[0] for col in cursor.description]
                    datos = cursor.fetchall()
                    df_resultado = pd.DataFrame(datos, columns=columnas)

                    # Guardar archivo en MEDIA_ROOT
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"Facturas_Generadas_{timestamp}.xlsx"
                    filepath = os.path.join(settings.MEDIA_ROOT, filename)
                    df_resultado.to_excel(filepath, index=False)

                request.session['archivo_generado'] = filename   
                request.session['filas_insertadas'] = len(df)   

                return redirect('procesos:subir_archivo')  # Redirige a GET limpio
            except Exception as e:
                return HttpResponse(f"❌ Error al insertar datos: {str(e)}")       

                
    else:
        form = UploadFileForm()
        filas = request.session.pop('filas_insertadas', None)
        archivo_generado = request.session.get('archivo_generado', None) # cambio el GET 

        
    return render(request, 'procesos/archivo.html', 
        {'form': form,
         'filas': filas,
        'archivo_generado': archivo_generado})
            
@login_required            
def descargar_archivo(request):
        filename = request.session.get('archivo_generado', None)
        print(f"DEBUG: archivo_generado en sesión = {filename}")  # 👈 para revisar en consola

        if not filename:
            return HttpResponse("❌ No hay archivo disponible para descargar")

        filepath = os.path.join(settings.MEDIA_ROOT, filename)
                
        if os.path.exists(filepath):

           # Limpieza del archivo después de la descarga
             try:
                 # Leer el archivo completo en memoria
                 # Abrimos el archivo y copiamos su contenido en memoria
                 file_stream = BytesIO()
                 with open(filepath, 'rb') as f:
                      file_stream.write(f.read())
                 file_stream.seek(0)  # Regresamos al inicio del archivo en memoria    
                 
                 os.remove(filepath)
                 
                 request.session.pop('archivo_generado', None)

                 #del request.session['archivo_generado']  # Limpiamos la sesión
                  # Creamos la respuesta con el archivo en memoria
                 return FileResponse(file_stream, as_attachment=True, filename=filename)
             
             except Exception as e:
                return HttpResponse(f"⚠️ Error al procesar la descarga: {str(e)}")
        else:
            return HttpResponse("❌ El archivo no se encontró en el servidor")            