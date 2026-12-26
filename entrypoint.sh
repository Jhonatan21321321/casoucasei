#!/bin/sh
set -e

echo "Running database migrations..."
python manage.py migrate --noinput

echo "Ensuring Site domain is configured..."
python manage.py shell -c "from django.contrib.sites.models import Site; site, created = Site.objects.get_or_create(id=1); site.domain = 'casoucasei.casadigitaltech.com.br'; site.name = 'CasouCasei'; site.save()" || true

echo "Starting Gunicorn server..."
exec gunicorn casoucasei.wsgi:application --bind 0.0.0.0:2020 --access-logfile - --error-logfile -
