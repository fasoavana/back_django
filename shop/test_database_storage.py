from django.core.files.base import ContentFile
from django.test import TestCase, override_settings

from shop.database_storage import DatabaseMediaStorage


class DatabaseMediaStorageTests(TestCase):
    @override_settings(MEDIA_URL='/media/')
    def test_read_delete_and_avoid_overwriting(self):
        storage = DatabaseMediaStorage()
        first = storage.save('catalog/photo test.png', ContentFile(b'first'))
        second = storage.save(first, ContentFile(b'second'))
        self.assertNotEqual(first, second)
        self.assertEqual(storage.url(first), '/media/catalog/photo%20test.png')
        with storage.open(first) as stored:
            self.assertEqual(stored.read(), b'first')
        self.assertEqual(storage.size(second), 6)
        storage.delete(first)
        with self.assertRaises(FileNotFoundError):
            storage.open(first)
        self.assertTrue(storage.exists(second))

    @override_settings(DATA_UPLOAD_MAX_MEMORY_SIZE=4)
    def test_reject_oversized_file(self):
        storage = DatabaseMediaStorage()
        with self.assertRaises(ValueError):
            storage.save('catalog/large.png', ContentFile(b'large'))
        self.assertFalse(storage.exists('catalog/large.png'))
