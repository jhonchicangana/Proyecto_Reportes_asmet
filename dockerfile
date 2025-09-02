# Usa una imagen base oficial de Python
FROM python:3.10-slim

# Instala dependencias necesarias para compilar y correr oracledb en modo thick
RUN apt-get update && apt-get install -y \
    libaio1 \
    unzip \
    curl \
    build-essential \
    libssl-dev \
    libffi-dev \
    && apt-get clean

# Establece el directorio de trabajo
WORKDIR /app

# Copia el requirements
COPY requirements.txt .

# Instala los paquetes Python
RUN pip install --no-cache-dir -r requirements.txt

# Descarga Oracle Instant Client (versión mínima que soporta oracledb en modo thick)
COPY instantclient-basic-linux.x64-23.8.0.25.04.zip /opt/oracle-instantclient.zip

RUN unzip /opt/oracle-instantclient.zip -d /opt/ && \
    mkdir -p /opt/oracle && \
    ln -s /opt/instantclient_* /opt/oracle/instantclient && \
    echo /opt/oracle/instantclient > /etc/ld.so.conf.d/oracle-instantclient.conf && \
    ldconfig

# Copia el código de tu proyecto
COPY . .

# Expone el puerto de Django
EXPOSE 8000

# Comando para iniciar el servidor
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
