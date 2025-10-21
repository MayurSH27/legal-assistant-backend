# api/urls.py
from django.urls import path
from .views import (
    LegalAssistantView, 
    SearchArticlesView, 
    PdfSummarizeView, 
    PhotoAnalyzeView,
    RegisterView,
    LoginView,
    LogoutView,
    CurrentUserView
)

urlpatterns = [
    # Legal Assistant endpoints
    path('analyze/', LegalAssistantView.as_view(), name='analyze-situation'),
    path('search/', SearchArticlesView.as_view(), name='search-articles'),
    path('summarize-pdf/', PdfSummarizeView.as_view(), name='summarize-pdf'),
    path('analyze-photo/', PhotoAnalyzeView.as_view(), name='analyze-photo'),
    
    # Authentication endpoints
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/user/', CurrentUserView.as_view(), name='current-user'),
]
