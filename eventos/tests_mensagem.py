from django.test import TestCase
from datetime import date
from eventos.models import Evento, CasouCaseiMensagem

class CasalMensagemTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")
        self.evento.create_default_pages()

        self.mensagem_pendente = CasouCaseiMensagem.objects.create(
            evento=self.evento,
            author_name="Convidado Teste",
            message="Parabéns ao casal!",
            status="PENDENTE"
        )
        self.mensagem_aprovada = CasouCaseiMensagem.objects.create(
            evento=self.evento,
            author_name="Outro Convidado",
            message="Felicidades!",
            status="APROVADO"
        )

    def test_enviar_mensagem_publica(self):
        """Garante que o convidado pode enviar mensagem e ela fica pendente."""
        response = self.client.post(f'/{self.evento.slug}/pagina/mensagens/', {
            'form_type': 'mensagem',
            'author_name': 'Novo Convidado',
            'message': 'Desejo muito amor!'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/pagina/mensagens/')
        
        msg = CasouCaseiMensagem.objects.filter(author_name='Novo Convidado').first()
        self.assertIsNotNone(msg)
        self.assertEqual(msg.status, 'PENDENTE')

    def test_honeypot_spam(self):
        """Garante que o honeypot anti-spam descarta a mensagem silenciosamente."""
        response = self.client.post(f'/{self.evento.slug}/pagina/mensagens/', {
            'form_type': 'mensagem',
            'author_name': 'Spammer',
            'message': 'Spam content',
            'website': 'http://spam.com'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/pagina/mensagens/')
        
        msg = CasouCaseiMensagem.objects.filter(author_name='Spammer').first()
        self.assertIsNone(msg)

    def test_site_publico_exibe_apenas_aprovadas(self):
        """O site público do casal exibe apenas mensagens aprovadas."""
        response = self.client.get(f'/{self.evento.slug}/pagina/mensagens/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Felicidades!")
        self.assertNotContains(response, "Parabéns ao casal!")

    def test_painel_moderacao_mensagem(self):
        """O casal pode aprovar ou remover mensagens no painel."""
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/mensagens/{self.mensagem_pendente.id}/acao/', {
            'acao': 'aprovar'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/painel/')
        
        self.mensagem_pendente.refresh_from_db()
        self.assertEqual(self.mensagem_pendente.status, 'APROVADO')
