from django.contrib import admin
from django.urls import path, include, re_path
from django.http import HttpResponse
from django.conf import settings
from django.views.static import serve

def healthz(request):
    return HttpResponse("OK", status=200)

def serve_media(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('healthz', healthz, name='healthz'),
    path('', include('convidados.urls')),
    path('', include('eventos.urls')),
]

# Servir MEDIA_ROOT em produção e desenvolvimento de forma dinâmica
if settings.MEDIA_URL:
    media_prefix = settings.MEDIA_URL.lstrip('/').rstrip('/')
    urlpatterns.insert(0,
        re_path(rf'^{media_prefix}/(?P<path>.*)$', serve_media)
    )
