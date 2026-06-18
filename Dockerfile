FROM python:3.10.11-slim-bullseye


# Se configura el directorio de trabajo
WORKDIR /app

COPY . .

RUN pip install -r requirements.txt


EXPOSE 6000


CMD ["python3", "main.py"]
