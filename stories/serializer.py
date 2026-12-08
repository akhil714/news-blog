from rest_framework import serializers
from .models import Story


class StorySerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = Story
        fields = ['id', 'title', 'content', 'image', 'category', 'author', 'created_at']