from django.test import TestCase, Client
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento

class CsrfTokenAndFormCheckTestCase(TestCase):
    def setUp(self):
        self.client_csrf = Client(enforce_csrf_checks=True)
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            couple_email="ana@example.com",
            date=date(2026, 10, 15)
        )
        self.user = User.objects.create_user(username="ana", email="ana@example.com", password="password")

    def test_all_post_forms_render_csrf_token(self):
        """Verifica que todas as páginas com formulários POST renderizam o csrf_token no HTML."""
        # 1. /painel/criar/ (com login)
        self.client.force_login(self.user)
        res_criar = self.client.get('/painel/criar/')
        self.assertEqual(res_criar.status_code, 200)
        self.assertContains(res_criar, 'csrfmiddlewaretoken')

        # 2. Painel login (deslogado)
        self.client.logout()
        res_login = self.client.get(f'/{self.evento.slug}/painel/login/')
        self.assertEqual(res_login.status_code, 200)
        self.assertContains(res_login, 'csrfmiddlewaretoken')

        # 3. Site público (RSVP e Mural)
        res_site = self.client.get(f'/{self.evento.slug}/')
        self.assertEqual(res_site.status_code, 200)
        self.assertContains(res_site, 'csrfmiddlewaretoken')

        # 4. Painel dashboard
        self.client.force_login(self.user)
        self.client.session[f'evento_painel_{self.evento.id}'] = True
        self.client.session.save()
        res_dash = self.client.get(f'/{self.evento.slug}/painel/presentes/')
        self.assertEqual(res_dash.status_code, 200)
        self.assertContains(res_dash, 'csrfmiddlewaretoken')

    def test_criar_casamento_post_with_enforce_csrf(self):
        """Testa POST em /painel/criar/ com enforce_csrf_checks=True incluindo o token CSRF."""
        self.client_csrf.force_login(self.user)
        
        # GET inicial para obter o cookie CSRF
        get_resp = self.client_csrf.get('/painel/criar/')
        self.assertEqual(get_resp.status_code, 200)
        
        csrf_token = self.client_csrf.cookies['csrftoken'].value

        post_resp = self.client_csrf.post('/painel/criar/', {
            'csrfmiddlewaretoken': csrf_token,
            'couple_names': 'Carla & Daniel',
            'slug': 'carla-e-daniel',
            'date': '2026-11-20'
        }, follow=False)

        # Deve redirecionar para o painel com sucesso (302), sem 403 CSRF
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('/carla-e-daniel/painel/', post_resp['Location'])
        
        created = Evento.objects.filter(slug='carla-e-daniel').first()
        self.assertIsNotNone(created)
        self.assertEqual(created.couple_email, 'ana@example.com')
