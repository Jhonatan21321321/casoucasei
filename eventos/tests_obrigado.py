from django.test import TestCase, Client
from django.core.cache import cache
from datetime import date
from eventos.models import Evento

class ObrigadoViewTestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )

    def test_obrigado_generico(self):
        response = self.client.get('/obrigado/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Obrigado pelo Presente")
        self.assertContains(response, "pagamento está sendo processado")
        self.assertNotContains(response, "Ana & Bruno")

    def test_obrigado_slug_valido(self):
        response = self.client.get('/obrigado/?e=ana-e-bruno')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ana &amp; Bruno")

    def test_obrigado_slug_inexistente(self):
        response = self.client.get('/obrigado/?e=slug-que-nao-existe')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Obrigado pelo Presente")
        self.assertNotContains(response, "slug-que-nao-existe")

    def test_obrigado_escape_html(self):
        response = self.client.get('/obrigado/?e=<script>alert(1)</script>')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "Obrigado pelo Presente")

    def test_obrigado_rate_limit(self):
        for _ in range(35):
            response = self.client.get('/obrigado/', REMOTE_ADDR='127.0.0.99')
        self.assertEqual(response.status_code, 429)
