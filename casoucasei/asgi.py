import os
from django.core.wsgi import get_wsgi_application # or asgi application
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'casoucasei.settings')

application = get_asgi_application()
