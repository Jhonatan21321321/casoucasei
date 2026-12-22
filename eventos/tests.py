from django.test import TestCase
from django.conf import settings
import os

class MediaVolumeTestCase(TestCase):
    def test_media_read_write(self):
        """Garante que é possível gravar e ler arquivos no MEDIA_ROOT (volume de mídia)."""
        media_root = settings.MEDIA_ROOT
        os.makedirs(media_root, exist_ok=True)
        
        test_file_path = os.path.join(media_root, 'test_media.txt')
        test_content = 'CasouCasei Media Volume Test'
        
        # Gravar
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
            
        self.assertTrue(os.path.exists(test_file_path))
        
        # Ler
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        self.assertEqual(content, test_content)
        
        # Limpar
        os.remove(test_file_path)
