from django.test import TestCase
from datetime import date, time
from eventos.models import Evento, CasouCaseiFotoGaleria

class EventoPublicSiteTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15),
            time=time(16, 0),
            location_name="Espaço Jardins",
            location_address="Rua das Flores, 123",
            google_maps_url="https://maps.google.com",
            story="Nossa história começou em 2020..."
        )

    def test_healthz(self):
        response = self.client.get('/healthz')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b'OK')

    def test_evento_publico_view(self):
        """Verifica se a página pública do casal carrega com todos os detalhes e o texto em pt-BR."""
        response = self.client.get(f'/{self.evento.slug}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ana")
        self.assertContains(response, "Bruno")
        self.assertContains(response, "Espaço Jardins")
        self.assertContains(response, "Nossa história começou em 2020...")
        self.assertContains(response, "https://maps.google.com")
