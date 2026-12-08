# Image de base legere Python 3.12
FROM python:3.12-slim

WORKDIR /app

# Copier requirements.txt d'abord pour profiter du cache des couches Docker
COPY requirements.txt .

# Installation des dependances sans cache pip
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code applicatif
COPY app.py .

# Port expose par l'application
EXPOSE 5000

# Serveur de production Gunicorn
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
