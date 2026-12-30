from django.contrib import admin
from django.urls import path, include, re_path
from django.http import HttpResponse
from django.conf import settings
from django.views.static import serve
from casoucasei.views import homepage_view
from eventos.painel_views import nao_vinculado_geral_view, accounts_login_redirect_view, accounts_signup_redirect_view
from eventos.self_service_views import criar_casamento_view, selecionar_casamento_view, universal_logout_view
from eventos.webhook_views import infinitepay_webhook_view
from eventos.views import obrigado_view

def healthz(request):
    return HttpResponse("OK", status=200)

def serve_media(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('obrigado/', obrigado_view, name='obrigado'),
    path('webhooks/infinitepay/', infinitepay_webhook_view, name='infinitepay_webhook'),
    path('healthz', healthz, name='healthz'),
    path('accounts/login/', accounts_login_redirect_view, name='account_login'),
    path('accounts/signup/', accounts_signup_redirect_view, name='account_signup'),
    path('accounts/logout/', universal_logout_view, name='account_logout'),
    path('accounts/logout/', universal_logout_view, name='universal_logout'),
    path('accounts/', include('allauth.urls')),
    path('painel/nao-vinculado/', nao_vinculado_geral_view, name='nao_vinculado_geral'),
    path('painel/criar/', criar_casamento_view, name='criar_casamento'),
    path('painel/selecionar/', selecionar_casamento_view, name='selecionar_casamento'),
    path('', homepage_view, name='homepage'),
    path('', include('convidados.urls')),
    path('', include('eventos.urls')),
]

# Servir MEDIA_ROOT em produção e desenvolvimento de forma dinâmica
if settings.MEDIA_URL:
    media_prefix = settings.MEDIA_URL.lstrip('/').rstrip('/')
    urlpatterns.insert(0,
        re_path(rf'^{media_prefix}/(?P<path>.*)$', serve_media)
    )
