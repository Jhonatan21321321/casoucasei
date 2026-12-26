from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class SelfServiceWeddingTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="newcouple", email="couple@example.com", password="password")

    def test_criar_casamento_self_service(self):
        """Usuário logado consegue criar seu próprio casamento e é vinculado como dono."""
        self.client.force_login(self.user)
        response = self.client.post('/painel/criar/', {
            'couple_names': 'Juliana & Lucas',
            'title': 'Casamento Ju & Lucas',
            'slug': 'ju-e-lucas',
            'date': '2026-12-31'
        })
        self.assertRedirects(response, '/ju-e-lucas/painel/')
        
        evento = Evento.objects.filter(slug='ju-e-lucas').first()
        self.assertIsNotNone(evento)
        self.assertTrue(evento.is_email_authorized('couple@example.com'))

    def test_multi_tenant_isolation_self_service(self):
        """Garante que casais diferentes criados via self-service não acessam dados uns dos outros."""
        evento_1 = Evento.objects.create(
            title="Casamento 1",
            slug="casamento-1",
            couple_names="Noivos 1",
            couple_email="1@example.com",
            date=date(2026, 6, 1)
        )
        evento_2 = Evento.objects.create(
            title="Casamento 2",
            slug="casamento-2",
            couple_names="Noivos 2",
            couple_email="2@example.com",
            date=date(2026, 6, 2)
        )

        user_1 = User.objects.create_user(username="u1", email="1@example.com", password="password")
        self.client.force_login(user_1)

        # Usuário 1 acessa seu painel -> OK
        resp_1 = self.client.get('/casamento-1/painel/')
        self.assertEqual(resp_1.status_code, 200)

        # Usuário 1 tenta acessar o painel do Usuário 2 -> Redirecionado para login
        resp_2 = self.client.get('/casamento-2/painel/')
        self.assertRedirects(resp_2, '/casamento-2/painel/login/')
