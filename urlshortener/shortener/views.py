from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404, redirect
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth import login

from .models import ShortURL
from .serializers import ShortURLSerializer, ShortURLCreateSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def short_urls(request):

    if request.method == 'GET':
        urls = ShortURL.objects.filter(user=request.user).order_by('-created_at')
        serializer = ShortURLSerializer(urls, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        original_url = request.data.get('original_url', '')
        validator = URLValidator()
        try:
            validator(original_url)
        except ValidationError:
            return Response({"original_url": "Enter a valid URL."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ShortURLCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            short_url = serializer.save()
            return Response(
                {
                    "short_code": short_url.short_code,
                    "original_url": short_url.original_url,
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def redirect_url(request, code):
    url = get_object_or_404(ShortURL, short_code=code)
    url.clicks += 1
    url.save()

    redirect_to = url.original_url
    if not redirect_to.startswith(('http://', 'https://')):
        redirect_to = 'http://' + redirect_to
    return redirect(redirect_to)


@api_view(['POST'])
def register(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({"error": "Username and password required"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already taken"}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, password=password)
    login(request, user)
    return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
