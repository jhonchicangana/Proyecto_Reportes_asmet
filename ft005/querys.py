import oracledb
from decouple import config
import datetime
import openpyxl
import pandas as pd
import os


timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# Crear la carpeta 'descargas' si no existe
download_folder = "descargas"
os.makedirs(download_folder, exist_ok=True)

## PRUEBA SEGUNDO CAMBIO PARA GIT
#### extraer el archivo excel y lo convuierte en un df#########
def main(uploaded_file):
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
        dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={config('HOST')})(PORT={config('PORT')}))(CONNECT_DATA=(SID={config('SID')})))"
        connection = oracledb.connect(user=config("USER"), password=config("PASS"), dsn=dsn)
        print("🔗 Conexión a la base de datos establecida con éxito")
        return connection,None
    
    except oracledb.DatabaseError as e:
        return None, f"❌ Error de conexión a la base de datos: {e}"            
        
        
### 🔹 3. FUNCIÓN PARA EJECUTAR EL QUERY Y EXPORTAR ###
def costos(connection, df):   
    
    try:
        
        # Crear placeholders dinámicos :nit1, :nit2, etc.
        query = f"""DROP TABLE TMP_BRR_FT005_ALL_OCT23"""

        
         # Ejecutar consulta en la base de datos
        with connection.cursor() as cursor:
            cursor.execute(query)
            
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(download_folder, f"Saldo_cxp_todos_los_estados_{timestamp}.xlsx") #2
            df_resultado.to_excel(output_file, index=False)
        return output_file, None
    except Exception as e:
        return None, f"❌ Error al exportar el archivo: {str(e)}"
    finally:
      connection.close()  # Cerrar la conexión siempre
             
        
    # 📌 Probar la función con la ruta real
