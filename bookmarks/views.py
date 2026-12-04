from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.conf import settings
from rest_framework.authtoken.models import Token
from django.db import transaction
from google import genai

from .models import Collection, Bookmark, Post
from .serializers import (
    CollectionSerializer, 
    LoginSerializer,
    BookmarkCreateSerializer,
    PostSerializer
)

def _validate_collection_name(name: str):
    return name.strip().title()

def _collection_exists(collection_name, user):
    name = _validate_collection_name(collection_name)
    return Collection.objects.filter(user=user, name=name).exists()

@api_view(['GET'])
@permission_classes(permission_classes=[IsAuthenticated])
def posts(request):
    posts = Post.objects.all()
    return Response(data={
        "posts": PostSerializer(posts, many=True).data
    })

@api_view(http_method_names=['POST'])
@permission_classes(permission_classes=[AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username = serializer.validated_data.get("username", None)
    password = serializer.validated_data.get("password", None)
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response(data={'message': "user_not_found"}, status=404)
    if not user.check_password(password):
        return Response(data={"message": "Invalid username/password"}, status=400)
    token, created = Token.objects.get_or_create(user=user)
    return Response(data={
        "token":  token.key,
        "user_id": str(user.pk)
    }, status=200)


@api_view(http_method_names=['GET', "POST"])
@permission_classes(permission_classes=[IsAuthenticated])
def collections(request):
    user = request.user
    if request.method.upper() == "GET":
        collections = Collection.objects.filter(user=user).prefetch_related("bookmarks")
        return Response(
            data={'collections': CollectionSerializer(collections, many=True).data},
            status=200
        )
    collection_name = request.data.get("collection_name", None)
    if not collection_name:
        return Response(data={"message": "collection name must be provided"})
    try:
        collection, created = Collection.objects.get_or_create(
            name=_validate_collection_name(collection_name), user=user
        )
    except Exception as error:
        return Response(data={'message': "failed to create collection"})
    
    return Response(data=CollectionSerializer(collection).data)

@api_view(http_method_names=['GET'])
@permission_classes(permission_classes=[IsAuthenticated])
def retrieve_collection(request, collection_id):
    collection = Collection.objects.filter(user=request.user, pk=collection_id).prefetch_related('bookmarks').first()
    return Response(data={
        "collection": CollectionSerializer(collection).data
    })

@api_view(http_method_names=['POST'])
@permission_classes(permission_classes=[IsAuthenticated])
def bookmark(request):
    serializer = BookmarkCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    collection_name = serializer.validated_data.get('collection_name')
    post_id = serializer.validated_data.get("post_id")
    try:
        with transaction.atomic():
            name = _validate_collection_name(collection_name)
            collection, created = Collection.objects.get_or_create(
                name=name, user=request.user
            )
            post = Post.objects.get(id=post_id)
            Bookmark.objects.create(post=post, collection=collection, user=request.user)
    except Post.DoesNotExist:
        return Response(data={"message": "post_not_found"}, status=404)
    return Response(data={"message": "bookmark_created"}, status=201)

@api_view(http_method_names=['POST'])
@permission_classes(permission_classes=[IsAuthenticated])
def collection_recommendation(request):
    post_content = request.data.get("post_content", None).strip()
    if post_content is None:
        return Response(data={"message": "post content cannnot be empty"}, status=400)

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        config=genai.types.GenerateContentConfig(
            system_instruction=(
                "You categorize social media, journals posts into short, descriptive collection names. "
                "Rules:\n"
                "- Return ONLY the collection name (2 to 4 words).\n"
                "- Use Title Case.\n"
                "- Do not include quotes, punctuation, explanations, or extra text."
            ),
            temperature=0.3,
        ),
        contents=f"<post_content>\n{post_content}\n</post_content>",
    )

    collection_name = _validate_collection_name(response.text)
    return Response(
        data={"collection_name": collection_name, 
              "collection_exists": _collection_exists(collection_name, request.user)
            }
    )

