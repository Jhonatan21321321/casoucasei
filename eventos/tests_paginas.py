from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date
from eventos.models import Evento, Pagina, BlocoPagina
from eventos.views import sanitize_html

class PaginasSiteTestCase(TestCase):
    def setUp(self):
        self.evento_a = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento_a.create_default_pages()

        self.evento_b = Evento.objects.create(
            title="Casamento Carla e Daniel",
            slug="carla-daniel",
            couple_names="Carla & Daniel",
            date=date(2026, 11, 20)
        )
        self.evento_b.create_default_pages()

        self.user_a = User.objects.create_user(username="u_ana", email="ana@example.com", password="password")
        self.evento_a.couple_email = "ana@example.com"
        self.evento_a.save()

    def test_default_pages_created(self):
        """Verifica que as 7 páginas padrão foram criadas para o evento."""
        paginas = Pagina.objects.for_evento(self.evento_a)
        self.assertEqual(paginas.count(), 7)
        self.assertTrue(paginas.filter(slug='inicio', is_home=True).exists())
        self.assertTrue(paginas.filter(slug='nossa-historia').exists())

    def test_multi_tenant_isolation_paginas(self):
        """Casal A não vê nem edita as páginas do Casal B."""
        paginas_a = Pagina.objects.for_evento(self.evento_a)
        paginas_b = Pagina.objects.for_evento(self.evento_b)
        for p in paginas_a:
            self.assertEqual(p.evento, self.evento_a)
        for p in paginas_b:
            self.assertEqual(p.evento, self.evento_b)

    def test_desabilitar_pagina_retorna_404(self):
        """Página desabilitada retorna 404 no site público."""
        pagina_dicas = Pagina.objects.get(evento=self.evento_a, slug='dicas')
        pagina_dicas.is_active = False
        pagina_dicas.save()

        response = self.client.get('/ana-e-bruno/pagina/dicas/')
        self.assertEqual(response.status_code, 404)

    def test_sanitizacao_texto(self):
        """Sanitiza HTML perigoso e permite tags seguras (p, b, i, br)."""
        perigoso = "<script>alert('xss')</script><p><b>Texto seguro</b></p><br>"
        sanitizado = sanitize_html(perigoso)
        self.assertNotIn("<script>", sanitizado)
        self.assertIn("<b>Texto seguro</b>", sanitizado)
        self.assertIn("<p>", sanitizado)
