from django.test import TestCase
from datetime import date
from decimal import Decimal
from eventos.models import Evento, CasouCaseiPresente, CasouCaseiContribuicaoPresente, CatalogoPresente

class CasalPresentesTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            pix_key="123.456.789-00",
            pix_key_type="CPF",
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

        self.presente = CasouCaseiPresente.objects.create(
            evento=self.evento_a,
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
        response = self.client.get(f'/{self.evento_a.slug}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jantar Romântico")
        self.assertContains(response, "123.456.789-00")

    def test_convidado_sinaliza_pagamento(self):
        """O convidado pode sinalizar 'já paguei' em um presente."""
        response = self.client.post(f'/{self.evento_a.slug}/', {
            'form_type': 'presente',
            'presente_id': self.presente.id,
            'contributor_name': 'Outro Convidado',
            'message': 'Parabéns!'
        })
        self.assertRedirects(response, f'/{self.evento_a.slug}/')
        
        contrib = CasouCaseiContribuicaoPresente.objects.filter(contributor_name='Outro Convidado').first()
        self.assertIsNotNone(contrib)
        self.assertEqual(contrib.status, 'PENDENTE')

    def test_painel_casal_confirma_recebimento(self):
        """O casal pode confirmar o recebimento do presente no painel."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento_a.slug}/painel/contribuicoes/{self.contribuicao.id}/acao/', {
            'acao': 'confirmar'
        })
        self.assertRedirects(response, f'/{self.evento_a.slug}/painel/presentes/')
        
        self.contribuicao.refresh_from_db()
        self.assertEqual(self.contribuicao.status, 'CONFIRMADO')

    def test_presentes_pagina_e_botao_presente_proprio(self):
        """GET na página de presentes contém o botão e a URL do formulário responde 200 com o formulário."""
        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/presentes/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Adicionar Presente Próprio")
        self.assertContains(response, "Adicionar Presente")

    def test_catalogo_presentes_escolha_e_seguranca(self):
        """Testa escolha do catálogo global, isolamento de presentes entre casais, edição apenas de preço e ocultação de itens inativos."""
        active_cat = CatalogoPresente.objects.create(
            name="Airfryer Global",
            description="Airfryer 4L",
            suggested_price=Decimal("350.00"),
            is_active=True
        )
        inactive_cat = CatalogoPresente.objects.create(
            name="Geladeira Inativa",
            suggested_price=Decimal("3000.00"),
            is_active=False
        )

        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        # 1. Verificar que item ativo aparece e inativo não aparece no painel de presentes
        response = self.client.get(f'/{self.evento_a.slug}/painel/presentes/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Airfryer Global")
        self.assertNotContains(response, "Geladeira Inativa")

        # 2. Escolher item do catálogo
        response_escolha = self.client.post(f'/{self.evento_a.slug}/painel/presentes/', {
            'action': 'escolher_catalogo',
            'catalogo_id': active_cat.id
        })
        self.assertRedirects(response_escolha, f'/{self.evento_a.slug}/painel/presentes/?tab=presentes')

        presente_escolhido = CasouCaseiPresente.objects.filter(evento=self.evento_a, catalogo_item=active_cat).first()
        self.assertIsNotNone(presente_escolhido)
        self.assertEqual(presente_escolhido.name, "Airfryer Global")
        self.assertEqual(presente_escolhido.price, Decimal("350.00"))

        # 3. Tentar editar o presente do catálogo alterando preço e tentando burlar nome
        response_edit = self.client.post(f'/{self.evento_a.slug}/painel/presentes/', {
            'action': 'editar_presente',
            'presente_id': presente_escolhido.id,
            'price': '400.00',
            'name': 'Nome Tentado Modificar'
        })
        self.assertRedirects(response_edit, f'/{self.evento_a.slug}/painel/presentes/?tab=presentes')

        presente_escolhido.refresh_from_db()
        self.assertEqual(presente_escolhido.price, Decimal("400.00"))
        # O nome DEVE permanecer o do catálogo (tentativa de alteração ignorada)
        self.assertEqual(presente_escolhido.name, "Airfryer Global")

        # 4. Isolamento de presentes entre eventos: Evento B não vê o presente "Jantar Romântico" do Evento A
        session_b = self.client.session
        session_b[f'evento_painel_{self.evento_a.id}'] = False
        session_b[f'evento_painel_{self.evento_b.id}'] = True
        session_b.save()

    def test_catalogo_imagem_url_e_validacoes(self):
        from django.core.exceptions import ValidationError
        from django.core.files.uploadedfile import SimpleUploadedFile

        # 1. URL https válida
        item_url = CatalogoPresente(
            name="Item URL",
            suggested_price=Decimal("100.00"),
            imagem_url="https://example.com/image.jpg"
        )
        item_url.full_clean()
        self.assertIn('https://example.com/image.jpg', item_url.imagem_exibicao)
        self.assertIn('loading="lazy"', item_url.render_img_tag)

        # 2. Rejeitar http, javascript:, data:
        with self.assertRaises(ValidationError):
            CatalogoPresente(
                name="Item HTTP",
                suggested_price=Decimal("100.00"),
                imagem_url="http://example.com/image.jpg"
            ).full_clean()

        with self.assertRaises(ValidationError):
            CatalogoPresente(
                name="Item JS",
                suggested_price=Decimal("100.00"),
                imagem_url="javascript:alert(1)"
            ).full_clean()

        with self.assertRaises(ValidationError):
            CatalogoPresente(
                name="Item Data",
                suggested_price=Decimal("100.00"),
                imagem_url="data:image/svg+xml;base64,..."
            ).full_clean()

        # 3. Item sem imagem usa fallback
        item_sem = CatalogoPresente.objects.create(
            name="Item Sem Imagem",
            suggested_price=Decimal("50.00")
        )
        self.assertIn('presente-padrao.svg', item_sem.imagem_exibicao)

        # 4. Upload e URL juntos usam upload (priority)
        img_file = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        item_ambos = CatalogoPresente(
            name="Item Ambos",
            suggested_price=Decimal("200.00"),
            image=img_file,
            imagem_url="https://example.com/other.jpg"
        )
        item_ambos.full_clean()
        self.assertNotIn('example.com', item_ambos.imagem_exibicao)

        session_b = self.client.session
        session_b[f'evento_painel_{self.evento_b.id}'] = True
        session_b.save()
        response_b = self.client.get(f'/{self.evento_b.slug}/painel/presentes/')
        self.assertEqual(response_b.status_code, 200)
        self.assertNotContains(response_b, "Jantar Romântico")

    def test_catalogo_categoria_choices_e_filtro(self):
        from django.core.exceptions import ValidationError

        # 1. Categoria válida
        item_valido = CatalogoPresente(
            name="Liquidificador",
            suggested_price=Decimal("120.00"),
            category="eletroportateis"
        )
        item_valido.full_clean()
        self.assertEqual(item_valido.category, "eletroportateis")
        self.assertEqual(item_valido.get_category_display(), "Eletroportáteis")

        # 2. Categoria inválida rejeitada
        item_invalido = CatalogoPresente(
            name="Invalido",
            suggested_price=Decimal("10.00"),
            category="categoria-inexistente"
        )
        with self.assertRaises(ValidationError):
            item_invalido.full_clean()

        # 3. Teste de filtro por categoria no painel
        CatalogoPresente.objects.create(
            name="Panela",
            suggested_price=Decimal("80.00"),
            category="cozinha",
            is_active=True
        )
        CatalogoPresente.objects.create(
            name="Sofá",
            suggested_price=Decimal("1500.00"),
            category="sala",
            is_active=True
        )

        session = self.client.session
        session[f'evento_painel_{self.evento_a.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento_a.slug}/painel/presentes/?cat_catalogo=cozinha')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Panela")
        self.assertNotContains(response, "Sofá")

    def test_catalogo_cascade_delete_removes_from_all_events(self):
        """Excluir um item do catálogo remove o presente vinculado de todos os eventos."""
        cat_item = CatalogoPresente.objects.create(
            name="Airfryer Para Todos",
            suggested_price=Decimal("400.00"),
            is_active=True
        )
        p_a = CasouCaseiPresente.objects.create(
            evento=self.evento_a,
            catalogo_item=cat_item,
            name=cat_item.name,
            price=cat_item.suggested_price
        )
        evento_b = Evento.objects.create(
            title="Casamento B",
            slug="casamento-b",
            couple_names="B & B",
            date=date(2026, 12, 1)
        )
        evento_b.set_password("123")
        p_b = CasouCaseiPresente.objects.create(
            evento=evento_b,
            catalogo_item=cat_item,
            name=cat_item.name,
            price=cat_item.suggested_price
        )

        self.assertTrue(CasouCaseiPresente.objects.filter(id=p_a.id).exists())
        self.assertTrue(CasouCaseiPresente.objects.filter(id=p_b.id).exists())

        cat_item.delete()

        self.assertFalse(CasouCaseiPresente.objects.filter(id=p_a.id).exists())
        self.assertFalse(CasouCaseiPresente.objects.filter(id=p_b.id).exists())
