# Pyss izole konteyner yapisi (kok yetkisiz, salt-okunur uyumlu)
# Ornek agsiz calistirma:
#   docker build -t pyss-sandbox .
#   docker run --rm --network=none --cap-drop=ALL --read-only \
#     --tmpfs /tmp:size=64m --memory=256m --cpus=1 \
#     -e PYSS_ISOLATED_SANDBOX=1 -p 127.0.0.1:8000:8000 pyss-sandbox

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=8000

WORKDIR /app
COPY src/ ./src/
COPY data/ ./data/

RUN useradd --create-home --uid 10001 pyssuser && \
    chown -R pyssuser:pyssuser /app/data

USER pyssuser
EXPOSE 8000

CMD ["python", "src/app.py", "--host", "0.0.0.0", "--port", "8000"]
