# ft005/services/services.py
import os
import datetime
import pandas as pd
import oracledb
from decouple import config
from . import queries





def test_oracle_connection():
    dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={config('HOST')})(PORT={config('PORT')}))(CONNECT_DATA=(SID={config('SID')})))"
    return oracledb.connect(user=config("USER"), password=config("PASS"), dsn=dsn)


def ejecutar_pasos_y_generar_excel(fecha_inicio,fecha_fin):
    conn = test_oracle_connection()
    try:
        cursor = conn.cursor()
        
        params = {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
        }
        
        
        pasos = [
            queries.query_costos_1,
            queries.query_costos2,
            queries.query_pagos_ini_drop,
            queries.query_pagos_ini_create,
            queries.query_pagos_ini_delete_dup,
            queries.query_soporte21_drop,
            queries.query_create_soporte21,
            queries.query_index_soporte21,
            queries.query_index_soporte21_2,
            queries.query_psoporte21_delete_dup,
            queries.query_pagos_anio_drop,
            queries.query_create_pagos_anio,
        ]
        for i, paso in enumerate(pasos, start=1):
            print(f"⚙️ Ejecutando paso {i}...")
            for sentencia in [s.strip() for s in paso.split(";") if s.strip()]:
                sentencia = sentencia.format(**params)
                cursor.execute(sentencia)
            conn.commit()
                
        for sp_name in queries.query_sp:
            print(f"Ejecutando procedimiento {sp_name}...")
            cursor.callproc(sp_name)   # 👈 más rápido y seguro
            conn.commit()
 
        pasos_finales = [
            queries.query_drop_ft_005,
            queries.query_tabla_ft005,
            queries.query_index_ft005,
            queries.query_insert_causado,
            queries.query_drop_PAGOS_MARZO25,
            queries.query_pagos_marzo,
            queries.query_index_pagos_marzo,
            queries.query_update_valor_pag,
            queries.query_insert_pagos_marzo,
            queries.query_merge_1,
            queries.query_merge_2,
            queries.query_merge_3,
            queries.query_upd_linea,
            queries.query_upd_descripcion,
            queries.query_upd_descripcion_3,
            queries.query_upd_descripcion_7,
            queries.query_upd_descripcion_8,
            queries.query_upd_descripcion_9,
            queries.query_upd_anio,
            queries.query_upd_ft_final,
        ]

        for j, paso in enumerate(pasos_finales, start=1):
            print(f"⚙️ Ejecutando paso final {j}...")

            # Caso 1: si es una lista (por ejemplo query_update_valor_pag)
            if isinstance(paso, list):
                for elemento in paso:
                    if isinstance(elemento, str) and elemento.startswith("SP_"):
                        # Es un procedimiento almacenado
                        elemento = elemento.format(**params)
                        cursor.callproc(elemento)
                        print(f"Procedimiento {elemento} ejecutado.")
                    else:
                        # Es SQL normal
                        cursor.execute(elemento)
                        print("Query ejecutado dentro de lista.")
            else:
                # Caso 2: paso normal en string (SQL)
                for sentencia in [s.strip() for s in paso.split(";") if s.strip()]:
                    sentencia = sentencia.format(**params)
                    cursor.execute(sentencia)
                    print("Query ejecutado.")

            conn.commit()
     
        # Consulta final
        df_resultado = pd.read_sql("""SELECT 
                                   LINEA_NEGOCIO, 
CASE 
     WHEN TIPO_IDENTIFICACION = 'NIT' THEN 'NI'
     WHEN TIPO_IDENTIFICACION = 'CC' THEN 'CC'
     WHEN TIPO_IDENTIFICACION = 'CE' THEN 'CE'
     WHEN TIPO_IDENTIFICACION = 'TDE' THEN 'TDE'
     WHEN TIPO_IDENTIFICACION = 'RC' THEN 'RC'
     WHEN TIPO_IDENTIFICACION = 'TE' THEN 'TE'
     WHEN TIPO_IDENTIFICACION = 'TI' THEN 'TI'
     WHEN TIPO_IDENTIFICACION = 'TDE' THEN 'TDE'
     WHEN TIPO_IDENTIFICACION = 'SI' THEN 'SI'
     WHEN TIPO_IDENTIFICACION = 'PAS' THEN 'PAS'
END TIPO_IDENTIFICACION,  
numero_identificacion,
DIGITO_VERIFICACION ,  
RAZON_SOCIAL, 
trim(CONCEPTO_CONTABLE) as CONCEPTO_CONTABLE, 
DESCRIPCION, 
SUM (NVL (VALOR_CAUSADO,0)) VALOR_CAUSADO 
,SUM (NVL(VALOR_PAGADO,0)) VALOR_PAGADO,
ANIO,
MES
   FROM tmp_tabla_ft005
group by  LINEA_NEGOCIO,  
TIPO_IDENTIFICACION,  
CASE 
     WHEN TIPO_IDENTIFICACION = 'NIT' THEN 'NI'
     WHEN TIPO_IDENTIFICACION = 'CC' THEN 'CC'
     WHEN TIPO_IDENTIFICACION = 'CE' THEN 'CE'
     WHEN TIPO_IDENTIFICACION = 'TDE' THEN 'TDE'
     WHEN TIPO_IDENTIFICACION = 'RC' THEN 'RC'
     WHEN TIPO_IDENTIFICACION = 'TE' THEN 'TE'
     WHEN TIPO_IDENTIFICACION = 'TI' THEN 'TI'
     WHEN TIPO_IDENTIFICACION = 'TDE' THEN 'TDE'
     WHEN TIPO_IDENTIFICACION = 'SI' THEN 'SI'
     WHEN TIPO_IDENTIFICACION = 'PAS' THEN 'PAS'
END,
numero_identificacion,  
DIGITO_VERIFICACION , 
RAZON_SOCIAL, 
CONCEPTO_CONTABLE, 
DESCRIPCION,
ANIO,
MES
""", conn)

        # Generar archivo único
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        download_folder = "descargas"
        os.makedirs(download_folder, exist_ok=True)
        output_file = os.path.join(download_folder, f"FT005_{timestamp}.xlsx")

        df_resultado.to_excel(output_file, index=False)

        return output_file, None  # 👈 ahora devuelve solo el archivo
    except Exception as e:
        return None, str(e)    
    finally:
        conn.close()
