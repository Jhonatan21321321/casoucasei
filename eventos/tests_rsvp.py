from django.test import TestCase
from datetime import date
from eventos.models import Evento, ConfigRSVP, RespostaRSVP

class RSVPPanelTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

    def test_rsvp_hub_get_contains_criar_lista(self):
        """GET na URL do menu (/ana-e-bruno/painel/convidados/) deve renderizar rsvp_hub.html contendo 'Criar Lista de Confirmação'."""
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento.slug}/painel/convidados/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Criar Lista de Confirmação")

    def test_rsvp_gerenciar_tabs_and_actions(self):
        """Testa criação de RSVP, gerenciamento com 3 abas e tabela de respostas."""
        ConfigRSVP.objects.create(evento=self.evento, tipo='aberta', titulo_evento="Casamento de Ana & Bruno")
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Acessar gerenciar convidados
        response = self.client.get(f'/{self.evento.slug}/painel/convidados/gerenciar/?tab=convidados')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Convidados Cadastrados")

        # Acessar gerenciar respostas (tabela antiga)
        response_resp = self.client.get(f'/{self.evento.slug}/painel/convidados/gerenciar/?tab=respostas')
        self.assertEqual(response_resp.status_code, 200)
        self.assertContains(response_resp, "Lista de Convidados e Respostas")
        self.assertContains(response_resp, "Exportar CSV")

        # Acessar gerenciar configurações
        response_cfg = self.client.get(f'/{self.evento.slug}/painel/convidados/gerenciar/?tab=configuracoes')
        self.assertEqual(response_cfg.status_code, 200)
        self.assertContains(response_cfg, "Configurações do RSVP")
