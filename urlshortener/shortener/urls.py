from django.urls import path
from . import views

urlpatterns = [
    path('short-urls/', views.short_urls, name='short_urls'),
    path('r/<str:code>/', views.redirect_url, name='redirect_url'),
    path('register/', views.register, name='register'),
]
