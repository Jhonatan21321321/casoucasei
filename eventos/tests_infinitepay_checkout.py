from django.test import TestCase, Client
from unittest.mock import patch, MagicMock
from decimal import Decimal
from datetime import date
import json
from eventos.models import Evento, CasouCaseiPresente, PedidoPresente, ItemPedido, CasouCaseiContribuicaoPresente, InfinitePayWebhookLog

class CheckoutInfinitePayTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )
        self.presente_a = CasouCaseiPresente.objects.create(
            evento=self.evento_a,
            name="Presente A",
            price=Decimal("150.00")
        )
        self.presente_b = CasouCaseiPresente.objects.create(
            evento=self.evento_b,
            name="Presente B",
            price=Decimal("300.00")
        )

    @patch('urllib.request.urlopen')
    @patch.dict('os.environ', {'INFINITEPAY_API_KEY': 'test_key', 'INFINITEPAY_HANDLE': 'test_handle'})
    def test_etapa_3_pagamento_infinitepay(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"url": "https://infinitepay.io/checkout/test123", "id": "tx_abc"}).encode('utf-8')
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        # 1. Adicionar ao carrinho
        self.client.post(f'/ana-e-bruno/carrinho/adicionar/', {
            'presente_id': self.presente_a.id,
            'quantity': 2
        })

        # 2. Informações (Etapa 2 -> Cria Pedido)
        response_info = self.client.post(f'/ana-e-bruno/carrinho/informacoes/', {
            'name': 'Convidado Teste',
            'email': 'convidado@teste.com',
            'phone': '11999999999',
            'message': 'Parabéns!'
        })
        self.assertRedirects(response_info, f'/ana-e-bruno/carrinho/pagamento/')

        pedido = PedidoPresente.objects.filter(evento=self.evento_a).first()
        self.assertIsNotNone(pedido)
        self.assertEqual(pedido.total_amount, Decimal('300.00')) # Preço do banco (2 * 150.00)

        # 3. Pagamento (Etapa 3 -> Chama InfinitePay e redireciona para URL de checkout)
        response_pag = self.client.post(f'/ana-e-bruno/carrinho/pagamento/')
        self.assertRedirects(response_pag, "https://infinitepay.io/checkout/test123", fetch_redirect_response=False)

    def test_pedido_outro_evento_isolamento(self):
        """Pedido ou carrinho de um evento não pode vazar para outro evento."""
        response = self.client.post(f'/ana-e-bruno/carrinho/adicionar/', {
            'presente_id': self.presente_b.id, # Presente do evento B
            'quantity': 1
        })
        self.assertEqual(response.status_code, 404)

    @patch('urllib.request.urlopen')
    @patch.dict('os.environ', {'INFINITEPAY_API_KEY': 'test_key'})
    def test_falha_api_infinitepay_mostra_mensagem(self, mock_urlopen):
        mock_urlopen.side_effect = Exception("API Error")

        # Adiciona e vai para info
        self.client.post(f'/ana-e-bruno/carrinho/adicionar/', {
            'presente_id': self.presente_a.id,
            'quantity': 1
        })
        self.client.post(f'/ana-e-bruno/carrinho/informacoes/', {
            'name': 'Convidado Teste',
            'email': 'convidado@teste.com'
        })

        # Tenta pagar (falha na API)
        response = self.client.post(f'/ana-e-bruno/carrinho/pagamento/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Falha na comunicação com a InfinitePay")
