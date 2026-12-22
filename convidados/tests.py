from django.test import TestCase
from datetime import date
from eventos.models import Evento
from convidados.models import Convidado

class ConvidadoIsolationTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )

        self.convidado_a = Convidado.objects.create(
            evento=self.evento_a,
            name="Convidado da Ana",
            email="ana@example.com"
        )
        self.convidado_b = Convidado.objects.create(
            evento=self.evento_b,
            name="Convidado da Carla",
            email="carla@example.com"
        )

    def test_multi_tenant_isolation(self):
        """Garante que o casal A não vê dados do casal B (isolamento estrito por evento)."""
        convidados_a = Convidado.objects.for_evento(self.evento_a)
        
        self.assertIn(self.convidado_a, convidados_a)
        self.assertNotIn(self.convidado_b, convidados_a)
        self.assertEqual(convidados_a.count(), 1)

    def test_rsvp_view_access(self):
        """Verifica se a página de RSVP carrega corretamente via token."""
        response = self.client.get(f'/convite/{self.convidado_a.token}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Convidado da Ana")
        self.assertContains(response, "Ana")
        self.assertContains(response, "Bruno")
