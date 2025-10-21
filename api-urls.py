# api/urls.py
from django.urls import path
from .views import LegalAssistantView

urlpatterns = [
    path('analyze/', LegalAssistantView.as_view(), name='analyze-situation'),
]