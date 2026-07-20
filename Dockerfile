# Usamos una imagen ligera de Python
FROM python:3.9-slim

# Directorio de trabajo en el contenedor
WORKDIR /app

# Copiamos solo el archivo de requerimientos primero para aprovechar la caché
COPY requirements.txt .

# Instalamos las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto de los archivos de la aplicación
COPY . .

# Exponemos el puerto en el que corre Flask (usualmente 5000)
EXPOSE 5000

# Comando para ejecutar la aplicación
CMD ["python", "app.py"]# Usamos una imagen ligera de Python
FROM python:3.9-slim

# Directorio de trabajo en el contenedor
WORKDIR /app

# Copiamos solo el archivo de requerimientos primero para aprovechar la caché
COPY requirements.txt .

# Instalamos las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto de los archivos de la aplicación
COPY . .

# Exponemos el puerto en el que corre Flask (usualmente 5000)
EXPOSE 5000

# Comando para ejecutar la aplicación
CMD ["python", "app.py"]