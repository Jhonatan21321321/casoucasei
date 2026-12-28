from django.test import TestCase
from datetime import date
from eventos.models import Evento
from convidados.models import Convidado

class CasalPainelTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_a.set_password("senha123")

        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )
        self.evento_b.set_password("senha456")

        self.convidado_a = Convidado.objects.create(
            evento=self.evento_a,
            name="Convidado da Ana",
            status="CONFIRMADO"
        )
        self.convidoido_b = Convidado.objects.create(
            evento=self.evento_b,
            name="Convidado da Carla",
            status="PENDENTE"
        )

    def test_casal_login_success(self):
        response = self.client.post(f'/{self.evento_a.slug}/painel/login/', {'pin': 'senha123'})
        self.assertRedirects(response, f'/{self.evento_a.slug}/painel/')

    def test_casal_login_failure(self):
        response = self.client.post(f'/{self.evento_a.slug}/painel/login/', {'pin': 'errada'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Senha incorreta")

    def test_casal_dashboard_isolation(self):
        """Garante que a gerência de convidados (/painel/convidados/gerenciar/) mostra apenas os convidados do casal A e não os do casal B."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/convidados/gerenciar/?tab=convidados')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Convidado da Ana")
        self.assertNotContains(response, "Convidado da Carla")

    def test_rsvp_hub_isolation_and_criar_lista(self):
        """Garante que o hub de RSVP mostra 'Criar Lista de Confirmação' ou o card do evento sem vazar convidados de outro casal."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/convidados/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Criar Lista de Confirmação")
        self.assertNotContains(response, "Convidado da Carla")

    def test_csv_export(self):
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/convidados/csv/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv; charset=utf-8')
        self.assertIn(b"Convidado da Ana", response.content)
        self.assertNotContains(response, "Convidado da Carla")
