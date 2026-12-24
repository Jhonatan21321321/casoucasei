from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.core.exceptions import PermissionDenied
from django.shortcuts import resolve_url
from eventos.models import Evento

class CasouCaseiSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        email = sociallogin.email_addresses[0].email if sociallogin.email_addresses else None
        if not email:
            raise PermissionDenied("Nenhum e-mail fornecido pela conta Google.")
        
        # Verificar se o usuário já possui um evento vinculado
        authorized_evento = None
        for ev in Evento.objects.all():
            if ev.is_email_authorized(email):
                authorized_evento = ev
                break
                
        # Se não possui evento vinculado, permitimos o login no Allauth para que possamos encaminhá-lo para a tela de "Criar meu casamento"
        if request:
            request.session['pending_google_email'] = email
            if authorized_evento:
                request.session['authorized_evento_slug'] = authorized_evento.slug

    def get_login_redirect_url(self, request):
        if request and request.user.is_authenticated and request.user.email:
            email = request.user.email
            for ev in Evento.objects.all():
                if ev.is_email_authorized(email):
                    return resolve_url('casal_dashboard_view', slug=ev.slug)
        # Se não tiver evento, redirecionar para a página de self-service "Criar meu casamento"
        return resolve_url('criar_casamento')
