FROM python:3.11.9

# Crea e imposta la directory di lavoro
WORKDIR /app

# Copia requirements e installa le dipendenze
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#Crea utente non root per evitare conflitti tra i permessi del continer ed i permessi host
RUN useradd -m myuser
USER myuser

# Copia il codice sorgente nella container
COPY . .

# Espone la porta 8000 (Django default)
EXPOSE 8000

# Comando di default (posso cambiarlo con docker compose)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
