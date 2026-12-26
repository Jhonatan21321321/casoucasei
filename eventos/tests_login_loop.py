from django.test import TestCase, Client
from django.contrib.auth.models import User
from eventos.models import Evento

class LoginLoopAndCsrfTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_criar_casamento_redirect_unauthenticated(self):
        """Acessar /painel/criar/ sem estar logado redireciona para o login do Google (sem loop)."""
        response = self.client.get('/painel/criar/', follow=False)
        self.assertIn(response.status_code, [301, 302])
        self.assertIn('/accounts/google/login/', response['Location'])

    def test_criar_casamento_post_authenticated(self):
        """Usuário logado consegue avançar pelos passos e criar o evento."""
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        self.client.force_login(user)
        
        self.client.post('/painel/criar/', {'step': 1, 'action': 'next', 'partner1': 'Maria', 'partner2': 'João'})
        self.client.post('/painel/criar/', {'step': 2, 'action': 'next', 'email_amor': ''})
        self.client.post('/painel/criar/', {'step': 3, 'action': 'next', 'date': '2026-10-20'})
        self.client.post('/painel/criar/', {'step': 4, 'action': 'next', 'style': 'Moderno'})
        self.client.post('/painel/criar/', {'step': 5, 'action': 'next', 'colors': ['Azul']})
        
        response_post = self.client.post('/painel/criar/', {
            'step': 6,
            'action': 'next',
            'slug': 'maria-e-joao'
        }, follow=False)

        self.assertEqual(response_post.status_code, 302)
        self.assertIn('/maria-e-joao/painel/', response_post['Location'])
        
        evento = Evento.objects.filter(slug='maria-e-joao').first()
        self.assertIsNotNone(evento)
        self.assertEqual(evento.couple_email, 'test@example.com')
