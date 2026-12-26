"""URL configuration for the documents application."""

from django.urls import path

from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.query_comparison, name='home'),
    path('comparison/', views.query_comparison, name='comparison'),
    path('unoptimized/', views.documents_unoptimized, name='unoptimized'),
    path('optimized/', views.documents_optimized, name='optimized'),
]
