# 1. Choix de l'image de base
FROM python:3.10-slim

# 2. Variables d'environnement
ENV PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=viralize.prod_settings

# 3. Création et positionnement dans le répertoire de travail
WORKDIR /app

# 4. Installation des dépendances système (si nécessaire)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      build-essential \
      libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 5. Copie des fichiers de dépendances et installation
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copie du code de l’application
COPY . .

# 7. Collecte des fichiers statiques et migration de la base
RUN python manage.py collectstatic --noinput
    python manage.py migrate --noinput

# 8. Exposition du port
EXPOSE 8000

# 9. Lancement de Gunicorn
CMD ["gunicorn", "viralize.wsgi:application", "--bind", "0.0.0.0:8000"]
