from django.test import TestCase, override_settings
from datetime import date, time
from eventos.models import Evento, CasouCaseiFotoGaleria
import os
import shutil

class MediaServingAnd404TestCase(TestCase):
    def setUp(self):
        self.media_root = os.path.join(os.path.dirname(__file__), 'test_media')
        os.makedirs(self.media_root, exist_ok=True)
        
        covers_dir = os.path.join(self.media_root, 'eventos', 'covers')
        os.makedirs(covers_dir, exist_ok=True)
        self.test_img_path = os.path.join(covers_dir, 'test_cover.jpg')
        with open(self.test_img_path, 'wb') as f:
            f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF')

    def tearDown(self):
        if os.path.exists(self.media_root):
            shutil.rmtree(self.media_root)

    @override_settings(MEDIA_ROOT=os.path.join(os.path.dirname(__file__), 'test_media'), DEBUG=False)
    def test_media_serving(self):
        response = self.client.get('/media/eventos/covers/test_cover.jpg')
        print("RESPONSE STATUS:", response.status_code)
        self.assertEqual(response.status_code, 200)

    @override_settings(DEBUG=False)
    def test_404_page(self):
        response = self.client.get('/url-inexistente-12345/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "404", status_code=404)
