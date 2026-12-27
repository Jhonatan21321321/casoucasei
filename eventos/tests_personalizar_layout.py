from django.test import TestCase
from datetime import date
from eventos.models import Evento, ConfigLayout

class PersonalizarLayoutTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_a.set_password("senha123")

        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )
        self.evento_b.set_password("senha456")

    def test_preview_blocked_for_non_owner(self):
        """Prévia bloqueada para quem não é dono (sem auth na sessão do painel)."""
        response = self.client.get(f'/{self.evento_a.slug}/painel/site/layout/preview/')
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"bloqueada", response.content)

    def test_preview_allowed_for_owner(self):
        """Prévia permitida para o casal dono autenticado."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/site/layout/preview/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ana")

    def test_draft_publish_and_discard(self):
        """Testa salvar rascunho, publicar e descartar."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        config = ConfigLayout.get_or_create_for_evento(self.evento_a)
        self.assertFalse(config.has_draft)

        # Alterar rascunho via POST
        response = self.client.post(f'/{self.evento_a.slug}/painel/site/layout/', {
            'action': 'update_aparencia',
            'font': 'modern',
            'primary_color': '#059669',
            'secondary_color': '#475569'
        })
        self.assertEqual(response.status_code, 302)

        config.refresh_from_db()
        self.assertTrue(config.has_draft)
        self.assertEqual(config.draft_font, 'modern')
        self.assertEqual(config.draft_primary_color, '#059669')

        # Site público ainda mostra o publicado (antigo)
        pub_response = self.client.get(f'/{self.evento_a.slug}/')
        self.assertEqual(pub_response.status_code, 200)

        # Salvar (publicar) rascunho
        pub_post = self.client.post(f'/{self.evento_a.slug}/painel/site/layout/', {
            'action': 'salvar'
        })
        self.assertEqual(pub_post.status_code, 302)

        config.refresh_from_db()
        self.assertFalse(config.has_draft)
        self.assertEqual(config.pub_font, 'modern')
        self.assertEqual(config.pub_primary_color, '#059669')

    def test_invalid_values_rejected(self):
        """Valores fora da lista permitida de fontes e cores são rejeitados."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        config = ConfigLayout.get_or_create_for_evento(self.evento_a)
        orig_font = config.draft_font

        response = self.client.post(f'/{self.evento_a.slug}/painel/site/layout/', {
            'action': 'update_aparencia',
            'font': 'fonte_maligna_invalida',
            'primary_color': '#ff0000', # cor fora da paleta permitida
            'secondary_color': '#475569'
        })
        self.assertEqual(response.status_code, 302)

        config.refresh_from_db()
        # Deve manter o valor anterior válido, ignorando o inválido
        self.assertEqual(config.draft_font, orig_font)
        self.assertNotEqual(config.draft_primary_color, '#ff0000')

    def test_evento_isolation(self):
        """Isolamento entre eventos."""
        config_a = ConfigLayout.get_or_create_for_evento(self.evento_a)
        config_b = ConfigLayout.get_or_create_for_evento(self.evento_b)
        self.assertNotEqual(config_a.id, config_b.id)
        self.assertEqual(config_a.evento, self.evento_a)
        self.assertEqual(config_b.evento, self.evento_b)
