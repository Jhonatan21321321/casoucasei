from django.test import TestCase
from datetime import date
from eventos.models import Evento, AlbumFoto, FotoAlbum, Pagina, process_album_image
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io

class AlbunsFotosTestCase(TestCase):
    def setUp(self):
        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-bruno",
            couple_names="Ana & Bruno",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")
        self.pagina = Pagina.objects.create(evento=self.evento, title="Nossa História", slug="historia", is_home=False)

    def test_criar_e_gerenciar_album(self):
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Criar álbum
        resp = self.client.post(f'/{self.evento.slug}/painel/site/albuns/', {
            'action': 'criar',
            'title': 'Família'
        })
        self.assertEqual(resp.status_code, 302)
        album = AlbumFoto.objects.filter(evento=self.evento).first()
        self.assertIsNotNone(album)
        self.assertEqual(album.title, 'Família')

        # Vincular página
        resp_vinc = self.client.post(f'/{self.evento.slug}/painel/site/albuns/{album.id}/', {
            'action': 'vincular_pagina',
            'pagina_id': self.pagina.id,
            'estilo_exibicao': 'mosaico'
        })
        self.assertEqual(resp_vinc.status_code, 302)
        album.refresh_from_db()
        self.assertEqual(album.pagina_vinculada, self.pagina)
        self.assertEqual(album.estilo_exibicao, 'mosaico')

    def test_process_album_image_pillow(self):
        img = Image.new('RGB', (2000, 1500), color='red')
        buf = io.BytesIO()
        img.save(buf, format='JPEG')
        buf.seek(0)
        uploaded = SimpleUploadedFile("test.jpg", buf.read(), content_type="image/jpeg")

        processed = process_album_image(uploaded)
        self.assertIsNotNone(processed)
        
        # Verify processed image size and validity via Pillow
        res_img = Image.open(processed)
        self.assertLessEqual(res_img.width, 1600)
        self.assertLessEqual(res_img.height, 1600)
