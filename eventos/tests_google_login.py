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
