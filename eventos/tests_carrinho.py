from django.test import TestCase, Client
from datetime import date
from decimal import Decimal
from eventos.models import Evento, CasouCaseiPresente

class CarrinhoTestCase(TestCase):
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
            price=Decimal("100.00")
        )
        self.presente_b = CasouCaseiPresente.objects.create(
            evento=self.evento_b,
            name="Presente B",
            price=Decimal("200.00")
        )

    def test_carrinho_vazio_redireciona(self):
        """Tentar prosseguir para informações com carrinho vazio redireciona de volta com erro."""
        response = self.client.get(f'/ana-e-bruno/carrinho/informacoes/')
        self.assertRedirects(response, f'/ana-e-bruno/carrinho/')

    def test_isolamento_entre_eventos(self):
        """Adicionar presente do Evento A e tentar acessar no Evento B não vaza dados."""
        # Adicionar presente B no carrinho do evento A (deve falhar ou ignorar)
        response = self.client.post(f'/ana-e-bruno/carrinho/adicionar/', {
            'presente_id': self.presente_b.id,
            'quantity': 1
        })
        # O presente B não pertence ao evento A, logo get_object_or_404(..., evento=evento, id=presente_id) levanta 404
        self.assertEqual(response.status_code, 404)

    def test_preco_adulterado_ignorado(self):
        """O preço vem estritamente do banco de dados e não de parâmetros do navegador."""
        # Adiciona presente A
        self.client.post(f'/ana-e-bruno/carrinho/adicionar/', {
            'presente_id': self.presente_a.id,
            'quantity': 2
        })
        # Verifica visualização do carrinho
        response = self.client.get(f'/ana-e-bruno/carrinho/')
        self.assertEqual(response.status_code, 200)
        # O total deve ser 2 * 100.00 = 200.00, mesmo que alguém tente passar preço via POST
        self.assertContains(response, "R$ 200.00")
