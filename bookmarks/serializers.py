
from rest_framework import serializers
from django.contrib.auth.models import User

from .models import Collection, Post, Bookmark

class BookmarkCreateSerializer(serializers.Serializer):
    post_id = serializers.UUIDField(required=True)
    collection_name = serializers.CharField(max_length=255, required=True)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=255)
    password = serializers.CharField(max_length=255)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', "username"
        ]

class PostSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Post
        fields = [
            "id", "content", 'created_at', "user"
        ]

class BookmarkSerializer(serializers.ModelSerializer):
    post = PostSerializer(read_only=True)
    class Meta:
        model = Bookmark
        fields = [
            "id", "post", 
        ]


class CollectionSerializer(serializers.ModelSerializer):
    bookmarks = BookmarkSerializer(read_only=True, many=True)

    class Meta:
        model = Collection
        fields = ["id", "name", "bookmarks", "created_at"]