from io import BytesIO
from urllib.parse import quote

from django.conf import settings
from django.core.files.base import File
from django.core.files.storage import Storage
from django.core.files.utils import validate_file_name

from shop.models import StoredMedia


class DatabaseMediaStorage(Storage):
    """Persist bounded application media in the stack's own database."""

    def _open(self, name, mode='rb'):
        if mode != 'rb':
            raise ValueError('Database media supports binary reads.')
        try:
            content = StoredMedia.objects.values_list('content', flat=True).get(pk=name)
        except StoredMedia.DoesNotExist:
            raise FileNotFoundError(name) from None
        return File(BytesIO(content), name=name)

    def _save(self, name, content):
        limit = settings.DATA_UPLOAD_MAX_MEMORY_SIZE
        if content.size > limit:
            raise ValueError('Media exceeds storage size limit.')
        data = bytearray()
        for chunk in content.chunks():
            if len(data) + len(chunk) > limit:
                raise ValueError('Media exceeds storage size limit.')
            data.extend(chunk)
        name = validate_file_name(name, allow_relative_path=True)
        for _ in range(8):
            if len(name) > 255:
                raise ValueError('Media name exceeds storage length limit.')
            _, created = StoredMedia.objects.get_or_create(pk=name, defaults={'content': bytes(data)})
            if created:
                return name
            name = self.get_available_name(name, max_length=255)
        raise FileExistsError(name)

    def exists(self, name):
        return StoredMedia.objects.filter(pk=name).exists()

    def delete(self, name):
        StoredMedia.objects.filter(pk=name).delete()

    def size(self, name):
        with self.open(name) as file:
            return file.size

    def url(self, name):
        return settings.MEDIA_URL.rstrip('/') + '/' + quote(name)
