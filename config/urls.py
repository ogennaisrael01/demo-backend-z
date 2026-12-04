
from django.contrib import admin
from django.urls import path

from bookmarks import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', views.login),
    path('collections/', views.collections),
    path('collections/<uuid:collection_id>/', views.retrieve_collection),
    path('bookmark/', views.bookmark),
    path('suggest/', views.collection_recommendation),
    path("posts/", views.posts)
]
