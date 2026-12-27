from django.test import TestCase
from datetime import date
from django.contrib.auth import get_user_model
from eventos.models import Evento, UserProfile

User = get_user_model()

class CasalMenuContaTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', email='test@example.com', first_name='Test User')
        self.client.force_login(self.user)
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15),
            couple_emails="test@example.com"
        )
        self.evento.set_password("senha123")

    def test_conta_view_and_profile(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento.slug}/painel/conta/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sua conta")

        # Post update
        response = self.client.post(f'/{self.evento.slug}/painel/conta/', {
            'first_name': 'Ana Silva',
            'phone': '(11) 98888-7777',
            'bio': 'Casal feliz'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/painel/conta/')

    def test_configuracoes_view(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento.slug}/painel/configuracoes/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Configurações")
        self.assertContains(response, "Em breve")
