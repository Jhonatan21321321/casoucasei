from django.test import TestCase
from datetime import date
from eventos.models import Evento, Enquete, OpcaoEnquete, VotoEnquete, Pagina

class EnquetesTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")
        self.pagina = Pagina.objects.create(evento=self.evento, title="Curiosidades", slug="curiosidades", is_home=False)

    def test_criar_e_votar_enquete(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Criar enquete via painel
        resp = self.client.post(f'/{self.evento.slug}/painel/site/enquetes/', {
            'action': 'criar',
            'question': 'Quem é mais ciumento?',
            'tipo_resposta': 'unica',
            'mostrar_resultado': 'apos_votar',
            'opcoes': ['Noivo', 'Noiva']
        })
        self.assertEqual(resp.status_code, 302)

        enquete = Enquete.objects.filter(evento=self.evento).first()
        self.assertIsNotNone(enquete)
        self.assertEqual(enquete.opcoes.count(), 2)

        opcao = enquete.opcoes.first()

        # Votar no site público
        resp_voto = self.client.post(f'/{self.evento.slug}/pagina/curiosidades/', {
            'form_type': 'voto_enquete',
            'enquete_id': enquete.id,
            'opcao_id': opcao.id
        })
        self.assertEqual(resp_voto.status_code, 302)
        self.assertEqual(enquete.total_votos(), 1)
        self.assertEqual(opcao.total_votos(), 1)
        self.assertEqual(opcao.percentual(), 100.0)

        # Tentar votar de novo (voto único)
        resp_voto_duplicado = self.client.post(f'/{self.evento.slug}/pagina/curiosidades/', {
            'form_type': 'voto_enquete',
            'enquete_id': enquete.id,
            'opcao_id': opcao.id
        })
        self.assertEqual(resp_voto_duplicado.status_code, 302)
        self.assertEqual(enquete.total_votos(), 1)
