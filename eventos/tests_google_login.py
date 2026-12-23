from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class GoogleLoginIsolationTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            couple_email="ana@example.com",
            date=date(2026, 10, 15)
        )
        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            couple_email="carla@example.com",
            date=date(2026, 11, 20)
        )

        self.user_a = User.objects.create_user(username="ana", email="ana@example.com", password="password")
        self.user_b = User.objects.create_user(username="carla", email="carla@example.com", password="password")

    def test_jwt_and_google_provider_imports(self):
        """Confirma que as dependências jwt (PyJWT) e o provedor Google do allauth estão disponíveis sem ModuleNotFoundError."""
        import jwt
        import allauth.socialaccount.providers.google
        self.assertIsNotNone(jwt)
        self.assertIsNotNone(allauth.socialaccount.providers.google)

    def test_google_login_isolation_valid(self):
        """Usuário A (ana@example.com) consegue acessar o painel do evento A."""
        self.client.force_login(self.user_a)
        response = self.client.get(f'/{self.evento_a.slug}/painel/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ana")
        self.assertContains(response, "Bruno")

    def test_google_login_isolation_unauthorized(self):
        """Usuário A (ana@example.com) NÃO tem acesso ao painel do evento B (carla@example.com)."""
        self.client.force_login(self.user_a)
        response = self.client.get(f'/{self.evento_b.slug}/painel/')
        self.assertRedirects(response, f'/{self.evento_b.slug}/painel/login/')

    def test_google_login_callback_unlinked_user_warning(self):
        """Usuário sem vínculo vê mensagem de aviso clara ao acessar o login."""
        unlinked_user = User.objects.create_user(username="other", email="other@example.com", password="password")
        self.client.force_login(unlinked_user)
        response = self.client.get(f'/{self.evento_a.slug}/painel/login/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "não está vinculada a este casamento")
