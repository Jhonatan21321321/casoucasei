from django.test import TestCase
from datetime import date
from eventos.models import Evento, CasouCaseiMensagem, ConfigMensagens

class MensagensGerenciarTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_a.set_password("senha123")
        self.evento_a.create_default_pages()

        self.mensagem_a = CasouCaseiMensagem.objects.create(
            evento=self.evento_a,
            author_name="Convidado 1",
            message="Parabéns aos noivos!",
            status="PENDENTE"
        )

    def test_gerenciar_mensagens_view(self):
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/site/mensagens/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Convidado 1")

    def test_aprovar_remover_restaurar_mensagem(self):
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        # Aprovar
        resp_aprovar = self.client.post(f'/{self.evento_a.slug}/painel/site/mensagens/{self.mensagem_a.id}/acao/', {
            'acao': 'aprovar'
        })
        self.assertEqual(resp_aprovar.status_code, 302)
        self.mensagem_a.refresh_from_db()
        self.assertEqual(self.mensagem_a.status, 'APROVADO')

        # Remover (lógico)
        resp_remover = self.client.post(f'/{self.evento_a.slug}/painel/site/mensagens/{self.mensagem_a.id}/acao/', {
            'acao': 'remover'
        })
        self.assertEqual(resp_remover.status_code, 302)
        self.mensagem_a.refresh_from_db()
        self.assertEqual(self.mensagem_a.status, 'REMOVIDO')

        # Restaurar
        resp_restaurar = self.client.post(f'/{self.evento_a.slug}/painel/site/mensagens/{self.mensagem_a.id}/acao/', {
            'acao': 'restaurar'
        })
        self.assertEqual(resp_restaurar.status_code, 302)
        self.mensagem_a.refresh_from_db()
        self.assertEqual(self.mensagem_a.status, 'PENDENTE')

    def test_public_site_only_shows_approved(self):
        # Mensagem pendente não deve aparecer na página pública de mensagens
        response = self.client.get(f'/{self.evento_a.slug}/pagina/mensagens/')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Parabéns aos noivos!")

        # Após aprovar, deve aparecer
        self.mensagem_a.status = 'APROVADO'
        self.mensagem_a.save()

        response_app = self.client.get(f'/{self.evento_a.slug}/pagina/mensagens/')
        self.assertEqual(response_app.status_code, 200)
        self.assertContains(response_app, "Parabéns aos noivos!")
