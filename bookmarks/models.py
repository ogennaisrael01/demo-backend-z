from django.db import models
from django.conf import settings
from django.utils import timezone

import uuid

class Post(models.Model):
    id = models.UUIDField(primary_key=True, unique=True, default=uuid.uuid4)
    content = models.TextField(null=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    created_at = models.DateTimeField(auto_now_add=True)


class Collection(models.Model):
    id = models.UUIDField(primary_key=True, unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=255)
    user =  models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='collections')
    created_at = models.DateTimeField(auto_now_add=True)

class Bookmark(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='bookmarks')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='bookmarks')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['collection', 'post', 'user'], name='unique_bookmark')
        ]
