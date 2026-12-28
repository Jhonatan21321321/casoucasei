from django.test import TestCase, Client
from datetime import date
from eventos.models import Evento, SlugAntigo
from eventos.endereco_views import validar_slug_personalizado

class EnderecoPersonalizadoTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

    def test_validar_slug(self):
        # Valido
        valido, _ = validar_slug_personalizado("ana-e-bruno", self.evento)
        self.assertTrue(valido)

        # Começa com número
        valido, _ = validar_slug_personalizado("123ana", self.evento)
        self.assertFalse(valido)

        # Palavra reservada
        valido, _ = validar_slug_personalizado("admin", self.evento)
        self.assertFalse(valido)

        # Muito curto
        valido, _ = validar_slug_personalizado("ab", self.evento)
        self.assertFalse(valido)

    def test_trocar_endereco_e_redirecionamento(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Trocar endereço
        resp = self.client.post(f'/{self.evento.slug}/painel/site/endereco/', {
            'action': 'alterar',
            'novo_slug': 'casamento-ana-bruno'
        })
        self.assertEqual(resp.status_code, 302)

        self.evento.refresh_from_db()
        self.assertEqual(self.evento.slug, 'casamento-ana-bruno')
        self.assertEqual(self.evento.trocas_endereco_count, 1)

        # Verificar se slug antigo está em SlugAntigo
        self.assertTrue(SlugAntigo.objects.filter(slug='ana-bruno', evento=self.evento).exists())

        # Testar redirecionamento 301 do slug antigo
        client_unfollowed = Client()
        resp_redirect = client_unfollowed.get('/ana-bruno/', follow=False)
        self.assertEqual(resp_redirect.status_code, 301)
        self.assertIn('/casamento-ana-bruno/', resp_redirect.url)
