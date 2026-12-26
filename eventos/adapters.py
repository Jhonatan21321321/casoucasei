import uuid
from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.shortcuts import resolve_url
from eventos.models import Evento

class CasouCaseiAccountAdapter(DefaultAccountAdapter):
    def generate_unique_username(self, txt, regex=None):
        return f"u_{uuid.uuid4().hex}"

    def add_message(self, request, level, message_tag, message, extra_tags=''):
        pass

class CasouCaseiSocialAccountAdapter(DefaultSocialAccountAdapter):
    def generate_unique_username(self, txt, regex=None):
        return f"u_{uuid.uuid4().hex}"

    def add_message(self, request, level, message_tag, message, extra_tags=''):
        pass

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        user.username = f"u_{uuid.uuid4().hex}"
        extra_data = sociallogin.account.extra_data
        if extra_data:
            given_name = extra_data.get('given_name') or extra_data.get('name') or data.get('first_name')
            if given_name:
                user.first_name = given_name
            email = extra_data.get('email') or data.get('email')
            if email:
                user.email = email
        return user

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
