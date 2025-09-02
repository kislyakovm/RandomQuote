"""
URL configuration for RandomQuote project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('quote.urls', namespace='quote')),
]
