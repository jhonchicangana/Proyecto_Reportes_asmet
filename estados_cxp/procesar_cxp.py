import oracledb
from decouple import config
import datetime
import openpyxl
#import streamlit as st
import pandas as pd
import os


timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# Crear la carpeta 'descargas' si no existe
download_folder = "descargas"
os.makedirs(download_folder, exist_ok=True)

## PRUEBA SEGUNDO CAMBIO PARA GIT
#### extraer el archivo excel y lo convuierte en un df#########
def main(uploaded_file):
    #read_file = r'D:\JHON\EMPRESA\reportes_empresa\DILMAR_2024_VACAS\Alejandro\RECURSOS\prestadores GD RS marzo.xlsx'     
    try:   
            df = pd.read_excel(uploaded_file)#--, sheet_name='Hoja1')
            print("✅ Archivo cargado con éxito:")
            print(df.head())
            return df, None  # Devuelve el DataFrame y ningún error
    except Exception as e:
            print(f"❌ Error al leer el archivo Excel: {e}")
            return None  
        
### CONEXION BASE DE DATOS #####
def test_oracle_connection():
    try:
       # oracledb.init_oracle_client(lib_dir=r"C:\instantclient_12_2")
        dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={config('HOST')})(PORT={config('PORT')}))(CONNECT_DATA=(SID={config('SID')})))"
        connection = oracledb.connect(user=config("USER"), password=config("PASS"), dsn=dsn)
        print(f"🔗 Conexión a la base de datos establecida con éxito")
        return connection,None
    
    except oracledb.DatabaseError as e:
        return None, f"❌ Error de conexión a la base de datos: {e}"            
        
        
### 🔹 3. FUNCIÓN PARA EJECUTAR EL QUERY Y EXPORTAR ###
def ejecutar_query_y_exportar(connection, df):   
    
    try:
        
        df.columns = df.columns.str.strip().str.upper() 
        if "NIT" not in df.columns:
            return None, "❌ Error al leer el archivo Excel, por favor validar nombre de la columna en el excel (NIT)"
        #print("📌 La BD está lista")     
         # Extraer los valores únicos de la columna 'NIT' y formatearlos correctamente
         
        
        nits = df['NIT'].dropna().astype(str).unique()  # Convertir a string y eliminar duplicados
        
        if len(nits) == 0:
            return None, "⚠️ No se encontraron NITs en el archivo."
        
        # Crear placeholders dinámicos :nit1, :nit2, etc.
        placeholders = ", ".join([f":nit{i}" for i in range(len(nits))])
        #nits_str = ", ".join(f"'{nit}'" for nit in nits)  # Formatear los valores con comillas simples
    
        query = f"SELECT * FROM VW_RPT_SALDO_CXP WHERE NIT IN ({placeholders})"
        
        # Crear el diccionario de parámetros
        params = {f"nit{i}": nits[i] for i in range(len(nits))}
        
         # Ejecutar consulta en la base de datos
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            columns = [col[0] for col in cursor.description]
            resultado = cursor.fetchall()
            
            if not resultado:
                return None, "⚠️ Por favor revisar el archivo excel"

            # Convertir los resultados en un DataFrame de pandas
            df_resultado = pd.DataFrame(resultado, columns=columns)
            
             # Exportar a un archivo Excel
              # Guardar el archivo procesado
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            #output_file = f"Saldo_cxp_todos_los_estados {timestamp}.xlsx"
            output_file = os.path.join(download_folder, f"Saldo_cxp_todos_los_estados_{timestamp}.xlsx") #2
            #output_file = rf"D:\JHON\EMPRESA\reportes_empresa\DILMAR_2024_VACAS\Alejandro\EXPORT\CXP_ESTados_{timestamp}.xlsx"
            df_resultado.to_excel(output_file, index=False)
            #st.session_state.output_file = output_file
        return output_file, None
    except Exception as e:
        return None, f"❌ Error al exportar el archivo: {str(e)}"
    finally:
      connection.close()  # Cerrar la conexión siempre
             
        
    # 📌 Probar la función con la ruta real
