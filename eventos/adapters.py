from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.core.exceptions import PermissionDenied
from django.shortcuts import resolve_url
from eventos.models import Evento

class CasouCaseiSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        email = sociallogin.email_addresses[0].email if sociallogin.email_addresses else None
        if not email:
            raise PermissionDenied("Nenhum e-mail fornecido pela conta Google.")
        if request:
            request.session['pending_google_email'] = email

    def get_login_redirect_url(self, request):
        if request and request.user.is_authenticated and request.user.email:
            email = request.user.email
            eventos_autorizados = [ev for ev in Evento.objects.all() if ev.is_email_authorized(email)]
            if len(eventos_autorizados) == 1:
                return resolve_url('casal_dashboard_view', slug=eventos_autorizados[0].slug)
            elif len(eventos_autorizados) > 1:
                return resolve_url('selecionar_casamento')
            else:
                return resolve_url('criar_casamento')
        return resolve_url('homepage')
