from django.test import TestCase, Client
from unittest.mock import patch, MagicMock
from decimal import Decimal
from datetime import date
import json
from eventos.models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente, InfinitePayWebhookLog

class InfinitePayWebhookTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.presente = CasouCaseiPresente.objects.create(
            evento=self.evento,
            name="Geladeira",
            price=Decimal("2000.00")
        )
        self.contrib = CasouCaseiContribuicaoPresente.objects.create(
            presente=self.presente,
            contributor_name="Amigo",
            status="PENDENTE"
        )

    @patch('urllib.request.urlopen')
    @patch.dict('os.environ', {'INFINITEPAY_API_KEY': 'test_key_123'})
    def test_infinitepay_webhook_success_and_idempotency(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"status": "paid"}).encode('utf-8')
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        payload = {
            "id": "tx_123456",
            "status": "paid",
            "reference": str(self.contrib.id),
            "metadata": {"contribuicao_id": self.contrib.id}
        }

        # 1. Primeiro envio
        response = self.client.post(
            '/webhooks/infinitepay/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        self.contrib.refresh_from_db()
        self.assertEqual(self.contrib.status, 'CONFIRMADO')
        self.assertEqual(self.contrib.transaction_id, 'tx_123456')
        self.assertTrue(InfinitePayWebhookLog.objects.filter(transaction_id='tx_123456').exists())

        # 2. Segundo envio (idempotência)
        response2 = self.client.post(
            '/webhooks/infinitepay/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response2.status_code, 200)
        self.assertEqual(InfinitePayWebhookLog.objects.filter(transaction_id='tx_123456').count(), 2)
        self.contrib.refresh_from_db()
        self.assertEqual(self.contrib.status, 'CONFIRMADO')
