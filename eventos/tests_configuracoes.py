from django.test import TestCase
from datetime import date
from eventos.models import Evento, ConfigEvento

class ConfiguracoesCompletasTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

        self.evento2 = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )
        self.evento2.set_password("senha123")

    def test_config_defaults_and_isolation(self):
        config1 = ConfigEvento.get_or_create_for_evento(self.evento)
        config2 = ConfigEvento.get_or_create_for_evento(self.evento2)

        self.assertTrue(config1.selo_casados)
        self.assertTrue(config2.selo_casados)

        # Alterar config1 não afeta config2
        config1.selo_casados = False
        config1.save()

        config2.refresh_from_db()
        self.assertTrue(config2.selo_casados)

    def test_config_subview_post(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        resp = self.client.post(f'/{self.evento.slug}/painel/configuracoes/geral/', {
            'selo_casados': '', # False
            'contagem_regressiva': 'on', # True
            'contador_visitas': 'on',
            'social_menu': '',
            'social_footer': 'on',
            'botao_whatsapp': ''
        })
        self.assertEqual(resp.status_code, 302)

        config1 = ConfigEvento.get_or_create_for_evento(self.evento)
        config1.refresh_from_db()
        self.assertFalse(config1.selo_casados)
        self.assertTrue(config1.contagem_regressiva)
        self.assertFalse(config1.social_menu)
        self.assertTrue(config1.social_footer)
        self.assertFalse(config1.botao_whatsapp)
