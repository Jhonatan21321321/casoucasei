from django.test import TestCase
from datetime import date
from decimal import Decimal
from eventos.models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente

class CasalPresentesTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            pix_key="123.456.789-00",
            pix_key_type="CPF",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")

        self.presente = CasouCaseiPresente.objects.create(
            evento=self.evento,
            name="Jantar Romântico",
            price=Decimal("150.00")
        )

        self.contribuicao = CasouCaseiContribuicaoPresente.objects.create(
            presente=self.presente,
            contributor_name="Amigo Convidado",
            message="Curtam muito!",
            status="PENDENTE"
        )

    def test_site_publico_exibe_presentes_e_chave_pix(self):
        """O site público exibe o presente e a chave Pix no modal."""
        response = self.client.get(f'/{self.evento.slug}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jantar Romântico")
        self.assertContains(response, "123.456.789-00")

    def test_convidado_sinaliza_pagamento(self):
        """O convidado pode sinalizar 'já paguei' em um presente."""
        response = self.client.post(f'/{self.evento.slug}/', {
            'form_type': 'presente',
            'presente_id': self.presente.id,
            'contributor_name': 'Outro Convidado',
            'message': 'Parabéns!'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/')
        
        contrib = CasouCaseiContribuicaoPresente.objects.filter(contributor_name='Outro Convidado').first()
        self.assertIsNotNone(contrib)
        self.assertEqual(contrib.status, 'PENDENTE')

    def test_painel_casal_confirma_recebimento(self):
        """O casal pode confirmar o recebimento do presente no painel."""
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/contribuicoes/{self.contribuicao.id}/acao/', {
            'acao': 'confirmar'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/painel/presentes/')
        
        self.contribuicao.refresh_from_db()
        self.assertEqual(self.contribuicao.status, 'CONFIRMADO')
