from django.test import TestCase
from datetime import date
from decimal import Decimal
from eventos.models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente, ConfigPresentes
from eventos.painel_views import validate_pix_key

class PainelPresentesTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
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

        self.presente_a = CasouCaseiPresente.objects.create(
            evento=self.evento_a,
            name="Cafeteira",
            price=Decimal("200.00"),
            category="Eletrodomésticos"
        )
        self.presente_b = CasouCaseiPresente.objects.create(
            evento=self.evento_b,
            name="Liquidificador",
            price=Decimal("150.00"),
            category="Eletrodomésticos"
        )

    def test_validate_pix_key(self):
        """Validação de chave Pix por tipo."""
        valid, _ = validate_pix_key("CPF", "12345678901")
        self.assertTrue(valid)
        valid, _ = validate_pix_key("CPF", "123")
        self.assertFalse(valid)

        valid, _ = validate_pix_key("EMAIL", "teste@exemplo.com")
        self.assertTrue(valid)
        valid, _ = validate_pix_key("EMAIL", "invalido")
        self.assertFalse(valid)

    def test_presentes_isolation(self):
        """Casal A não vê presentes do Casal B."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/presentes/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cafeteira")
        self.assertNotContains(response, "Liquidificador")

    def test_crud_and_wizard(self):
        """Testa adição e wizard de presentes."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        # Adicionar presente
        response = self.client.post(f'/{self.evento_a.slug}/painel/presentes/', {
            'action': 'add_gift',
            'name': 'Airfryer',
            'price': '450.00',
            'category': 'Eletrodomésticos',
            'description': 'Sem óleo'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CasouCaseiPresente.objects.filter(evento=self.evento_a, name='Airfryer').exists())

        # Wizard step 1
        resp_w1 = self.client.post(f'/{self.evento_a.slug}/painel/presentes/wizard/', {
            'step_action': '1',
            'guest_count': '120'
        })
        self.assertRedirects(resp_w1, f'/{self.evento_a.slug}/painel/presentes/wizard/?step=2')
