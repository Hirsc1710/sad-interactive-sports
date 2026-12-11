FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home sad
COPY server.py index.html tls_setup.py engine.js library.js vision.js mobile.js offline.js sw.js dance.html dance.js dance-core.js ./
USER sad
ENV SAD_CLOUD=1 PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python","server.py"]
