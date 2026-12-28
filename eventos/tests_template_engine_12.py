from django.test import TestCase
from datetime import date
from eventos.models import Evento, ConfigLayout
from eventos.templates_data import TEMPLATES_CASOUCASEI

class TemplateEngine12TestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

    def test_apply_12_templates(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        for t in TEMPLATES_CASOUCASEI:
            # Pula os legados genéricos se quiser, ou testa todos
            slug = t['slug']
            response = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
                'action': 'update_template',
                'template': slug
            })
            self.assertEqual(response.status_code, 302)

            config = ConfigLayout.get_or_create_for_evento(self.evento)
            config.refresh_from_db()
            self.assertEqual(config.draft_template, slug)

    def test_invalid_template_rejected(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
            'action': 'update_template',
            'template': 'template-inexistente-xyz'
        })
        self.assertEqual(response.status_code, 302)

        config = ConfigLayout.get_or_create_for_evento(self.evento)
        config.refresh_from_db()
        # Não deve ter alterado para slug inválido
        self.assertNotEqual(config.draft_template, 'template-inexistente-xyz')

    def test_galeria_filters(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Filtro por estilo Rústico
        response = self.client.get(f'/{self.evento.slug}/painel/site/layout/?estilo=rustico')
        self.assertEqual(response.status_code, 200)

        # Filtro por cor Marrom
        response_cor = self.client.get(f'/{self.evento.slug}/painel/site/layout/?cor=marrom')
        self.assertEqual(response_cor.status_code, 200)
