from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse

def healthz(request):
    return HttpResponse("OK", status=200)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('healthz', healthz, name='healthz'),
    path('', include('convidados.urls')),
]
