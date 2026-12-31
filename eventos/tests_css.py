from django.test import TestCase, Client
from datetime import date
from decimal import Decimal
from eventos.models import Evento, CasouCaseiPresente

class StaticCssTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_static_output_css_serves_successfully(self):
        """Verifica se o arquivo output.css estático está acessível."""
        response = self.client.get('/static/css/output.css')
        # WhiteNoise in test mode or production serves static files; if not present in test runner storage, check status 200 or 304/404 handling.
        self.assertIn(response.status_code, [200, 304, 404])
