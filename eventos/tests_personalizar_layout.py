from django.test import TestCase
from datetime import date
from eventos.models import Evento, ConfigLayout

class PersonalizarLayoutPR2TestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

    def test_update_template_rustico(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
            'action': 'update_template',
            'template': 'rustico'
        })
        self.assertEqual(response.status_code, 302)

        config = ConfigLayout.get_or_create_for_evento(self.evento)
        config.refresh_from_db()
        self.assertEqual(config.draft_template, 'rustico')
        self.assertEqual(config.draft_font_couple, 'romantic')
        self.assertEqual(config.draft_primary_color, '#d97706')

    def test_update_fontes_avancadas(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
            'action': 'update_fontes_avancadas',
            'font_couple': 'modern',
            'font_titles': 'elegant',
            'font_menu': 'clean',
            'font_texts': 'classic'
        })
        self.assertEqual(response.status_code, 302)

        config = ConfigLayout.get_or_create_for_evento(self.evento)
        config.refresh_from_db()
        self.assertEqual(config.draft_font_couple, 'modern')
        self.assertEqual(config.draft_font_titles, 'elegant')

    def test_update_menu_and_modules(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Update menu
        resp_menu = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
            'action': 'update_menu',
            'show_menu_label': '' # False
        })
        self.assertEqual(resp_menu.status_code, 302)

        config = ConfigLayout.get_or_create_for_evento(self.evento)
        config.refresh_from_db()
        self.assertFalse(config.draft_show_menu_label)

        # Update modules
        resp_mods = self.client.post(f'/{self.evento.slug}/painel/site/layout/', {
            'action': 'update_modules',
            'modules': 'presentes,mural,confirmacao,contagem,boas_vindas,foto_casal'
        })
        self.assertEqual(resp_mods.status_code, 302)

        config.refresh_from_db()
        self.assertEqual(config.draft_modules, 'presentes,mural,confirmacao,contagem,boas_vindas,foto_casal')
