FROM python:3.12-alpine3.23

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apk upgrade --no-cache \
    && addgroup -g 10001 app \
    && adduser -D -u 10001 -G app app

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip "setuptools>=78.1.1" \
    && pip install --no-cache-dir -r requirements.txt

# Remove installation tooling not required at runtime.
RUN python -m pip uninstall -y setuptools wheel pip \
    && rm -rf /usr/local/lib/python3.12/ensurepip

COPY app.py .

USER 10001:10001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s \
    CMD wget -qO- http://127.0.0.1:8080/health || exit 1

CMD ["gunicorn","--bind","0.0.0.0:8080","--workers","1","--worker-tmp-dir","/tmp","app:app"]
