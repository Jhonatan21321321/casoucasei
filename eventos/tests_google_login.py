from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class GoogleLoginCallbackTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            couple_email="ana@example.com",
            date=date(2026, 10, 15)
        )
        self.user = User.objects.create_user(username="ana", email="ana@example.com", password="password")

    def test_google_login_callback_unlinked_user_warning(self):
        """Usuário sem vínculo vê mensagem de aviso clara ao acessar o login."""
        unlinked_user = User.objects.create_user(username="other", email="other@example.com", password="password")
        self.client.force_login(unlinked_user)
        response = self.client.get(f'/{self.evento.slug}/painel/login/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "não está vinculada a este casamento")
