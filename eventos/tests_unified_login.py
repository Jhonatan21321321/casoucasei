from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class UnifiedLoginLogoutTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            couple_email="ana@example.com",
            date=date(2026, 10, 15)
        )
        self.user = User.objects.create_user(username="ana", email="ana@example.com", password="password")

    def test_universal_logout(self):
        """O logout unificado encerra a sessão e redireciona para a home."""
        self.client.force_login(self.user)
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.get('/accounts/logout/')
        self.assertRedirects(response, '/')
        self.assertNotIn(f'evento_painel_{self.evento.id}', self.client.session)
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_homepage_authenticated_links(self):
        """A homepage exibe botões dinâmicos para usuário logado."""
        self.client.force_login(self.user)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ir para meu painel")
        self.assertContains(response, "Sair")

    def test_no_success_messages_on_logout_and_criar(self):
        """Garante que sair e acessar /painel/criar/ não gera mensagens soltas."""
        user_sem = User.objects.create_user(username="sem_msg", email="sem_msg@example.com", password="password")
        self.client.force_login(user_sem)
        self.client.get('/accounts/logout/')
        self.client.force_login(user_sem)
        response = self.client.get('/painel/criar/')
        self.assertEqual(response.status_code, 200)
        messages_list = list(response.context['messages']) if 'messages' in response.context else []
        self.assertEqual(len(messages_list), 0)
