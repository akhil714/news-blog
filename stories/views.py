from django.shortcuts import render
from rest_framework.decorators import api_view,parser_classes
from rest_framework.response import Response
from .serializer import StorySerializer
from .models import Story
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from rest_framework.decorators import permission_classes
# Create your views here.

@api_view(["GET", "POST"])
@parser_classes([MultiPartParser, FormParser])
def story_list(request):
    if request.method == "GET":
        # Logic to retrieve and return a list of stories
        stories = Story.objects.all()
        serializer = StorySerializer(stories, many=True)
        return Response(serializer.data)
    elif request.method == "POST":
        # Logic to create a new story
        print("REQUEST DATA:", request.data)
        print("UPLOADED FILES:", request.FILES)
        if not request.user.is_authenticated:
            return Response(
                {"detail": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        serializer = StorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=201)
        print("VALIDATION ERRORS:", serializer.errors)
        return Response(serializer.errors, status=400)
@api_view(["GET"])
def story(request,pk):
    stories = Story.objects.get(pk=pk)
    print(stories)
    serializer = StorySerializer(stories)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def is_published(request):
    stories = Story.objects.filter(is_approved='True')
    print(stories)
    serializer = StorySerializer(stories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def by_category(request):
    category = request.query_params.get("category")
    if category is None:
        return Response({"detail": "The category query parameter is required."}, status=400)

    stories = Story.objects.filter(is_approved=True, category=category)
    serializer = StorySerializer(stories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def by_author(request):
    author_name = request.user.username
    category = request.query_params.get("category")
    if author_name is None:
        return Response({"detail": "The author_name query parameter is required."}, status=400)
    elif category == "Drafts":
        stories = Story.objects.filter(author__username=author_name)
        serializer = StorySerializer(stories, many=True)
        return Response(serializer.data)
    elif category == "Published":
        stories = Story.objects.filter(is_approved=True, author__username=author_name)
        serializer = StorySerializer(stories, many=True)
        return Response(serializer.data)
    elif category == "Unlisted":
        stories = Story.objects.filter(is_approved=False, author__username=author_name)
        serializer = StorySerializer(stories, many=True)
        return Response(serializer.data)
    else:
        stories = Story.objects.filter(author__username=author_name)
        serializer = StorySerializer(stories, many=True)
        return Response(serializer.data)
        


@api_view(['GET','POST'])
def get_user(request):
    permission_classes = (IsAuthenticated, )
    print(request.user.username)
    content = {'message': 'Hello User!'}
    return Response(content)
