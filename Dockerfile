FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NAVBAT_DB=/data/navbat.sqlite3 NAVBAT_WHITE_NOISE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 navbat \
    && mkdir /data \
    && chown navbat:navbat /data /app
COPY . .
USER navbat
RUN NAVBAT_DEBUG=1 python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn navbat.wsgi:application --bind 0.0.0.0:8000 --workers 1 --threads 8 --no-control-socket --access-logfile -"]
