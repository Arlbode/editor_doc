# ─────────────────────────────────────────────
# Imagen base ligera con Python 3.12
# ─────────────────────────────────────────────
FROM python:3.12-slim

LABEL maintainer="ariel.bodesruiz@email.com"
LABEL description="Herramienta CLI para reemplazar párrafos entre documentos .docx"

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Instalar dependencias del sistema (mínimas)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar dependencias Python primero (capa cacheada)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el script principal
COPY replace_paragraph.py .

# Directorio donde el usuario montará sus documentos
VOLUME ["/docs"]

# Punto de entrada: ejecutar la herramienta directamente
ENTRYPOINT ["python", "replace_paragraph.py"]

# Por defecto: mostrar ayuda
CMD ["--help"]
