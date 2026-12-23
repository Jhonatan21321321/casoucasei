from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.core.exceptions import PermissionDenied
from django.shortcuts import resolve_url
from eventos.models import Evento

class CasouCaseiSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        # Verificar se o e-mail retornado pelo Google está autorizado em algum Evento
        email = sociallogin.email_addresses[0].email if sociallogin.email_addresses else None
        if not email:
            raise PermissionDenied("Nenhum e-mail fornecido pela conta Google.")
        
        authorized_evento = None
        for ev in Evento.objects.all():
            if ev.is_email_authorized(email):
                authorized_evento = ev
                break
                
        if not authorized_evento:
            # Armazenar na session para exibir mensagem clara de e-mail não vinculado
            if request:
                request.session['unauthorized_google_email'] = email
            raise PermissionDenied("Seu e-mail do Google não está vinculado a nenhum casamento cadastrado na plataforma.")

    def get_login_redirect_url(self, request):
        # Se o usuário logado possui um evento vinculado, redirecionar diretamente para o painel dele
        if request and request.user.is_authenticated and request.user.email:
            for ev in Evento.objects.all():
                if ev.is_email_authorized(request.user.email):
                    return resolve_url('casal_dashboard_view', slug=ev.slug)
        return super().get_login_redirect_url(request)
