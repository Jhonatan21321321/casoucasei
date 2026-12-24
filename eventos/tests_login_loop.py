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
        """Usuário logado consegue fazer POST em /painel/criar/ com CSRF válido e criar o evento."""
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        self.client.force_login(user)
        
        # Obter a página para capturar o cookie/token CSRF
        response_get = self.client.get('/painel/criar/')
        self.assertEqual(response_get.status_code, 200)

        response_post = self.client.post('/painel/criar/', {
            'couple_names': 'Maria & João',
            'slug': 'maria-e-joao',
            'date': '2026-10-20'
        }, follow=False)

        # Deve redirecionar para o painel criado (302)
        self.assertEqual(response_post.status_code, 302)
        self.assertIn('/maria-e-joao/painel/', response_post['Location'])
        
        evento = Evento.objects.filter(slug='maria-e-joao').first()
        self.assertIsNotNone(evento)
        self.assertEqual(evento.couple_email, 'test@example.com')
