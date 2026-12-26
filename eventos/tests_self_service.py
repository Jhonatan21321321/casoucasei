from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class SelfServiceWeddingTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="newcouple", email="couple@example.com", password="password")

    def test_criar_casamento_passos_flow(self):
        """Usuário logado consegue avançar pelos passos e criar seu próprio casamento."""
        self.client.force_login(self.user)
        # Passo 1
        resp1 = self.client.post('/painel/criar/', {'step': 1, 'action': 'next', 'partner1': 'Juliana', 'partner2': 'Lucas'})
        self.assertEqual(resp1.status_code, 302)
        
        # Passo 2
        resp2 = self.client.post('/painel/criar/', {'step': 2, 'action': 'next', 'email_amor': 'lucas@example.com'})
        self.assertEqual(resp2.status_code, 302)

        # Passo 3
        resp3 = self.client.post('/painel/criar/', {'step': 3, 'action': 'next', 'date': '2026-12-31'})
        self.assertEqual(resp3.status_code, 302)

        # Passo 4
        resp4 = self.client.post('/painel/criar/', {'step': 4, 'action': 'next', 'style': 'Romântico'})
        self.assertEqual(resp4.status_code, 302)

        # Passo 5
        resp5 = self.client.post('/painel/criar/', {'step': 5, 'action': 'next', 'colors': ['Rosa', 'Branco']})
        self.assertEqual(resp5.status_code, 302)

        # Passo 6
        resp6 = self.client.post('/painel/criar/', {'step': 6, 'action': 'next', 'slug': 'ju-e-lucas'})
        self.assertRedirects(resp6, '/ju-e-lucas/painel/')
        
        evento = Evento.objects.filter(slug='ju-e-lucas').first()
        self.assertIsNotNone(evento)
        self.assertTrue(evento.is_email_authorized('couple@example.com'))
        self.assertTrue(evento.is_email_authorized('lucas@example.com'))
        self.assertEqual(evento.style, 'Romântico')
        self.assertEqual(evento.colors, 'Rosa, Branco')

    def test_segundo_casamento_bloqueado(self):
        """Usuário que já possui um casamento não pode criar um segundo."""
        Evento.objects.create(
            title="Casamento Existente",
            slug="existente",
            couple_names="Ana & Bruno",
            couple_email="couple@example.com",
            date=date(2026, 10, 15)
        )
        self.client.force_login(self.user)
        response = self.client.get('/painel/criar/')
        self.assertRedirects(response, '/existente/painel/')

    def test_validacao_endereco_slug(self):
        """Endereços inválidos (começando com número ou menos de 3 letras) são rejeitados."""
        self.client.force_login(self.user)
        session = self.client.session
        session['wedding_draft'] = {'step': 6, 'partner1': 'A', 'partner2': 'B', 'email_amor': '', 'date': '', 'style': '', 'colors': [], 'slug': ''}
        session.save()

        response = self.client.post('/painel/criar/', {'step': 6, 'action': 'next', 'slug': '12ab'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Evento.objects.filter(slug='12ab').exists())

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

        resp_1 = self.client.get('/casamento-1/painel/')
        self.assertEqual(resp_1.status_code, 200)

        resp_2 = self.client.get('/casamento-2/painel/')
        self.assertRedirects(resp_2, '/casamento-2/painel/login/')
