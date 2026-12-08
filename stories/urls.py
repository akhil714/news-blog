from django.urls import path
from .views import story,story_list,is_published,by_category,get_user,by_author


urlpatterns = [
    path('stories', story_list, name="story_list"),
    path('stories/<int:pk>',story),
    path('published',is_published),
    path('category', by_category, name="by_category"),
    path('users',get_user),
    path('author', by_author, name="by_author")

]