from django.urls import path
from .views import AIChatView, AISearchView, RebuildEmbeddingsView, ClearChatView

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai-chat'),
    path('search/', AISearchView.as_view(), name='ai-search'),
    path('rebuild-embeddings/', RebuildEmbeddingsView.as_view(), name='rebuild-embeddings'),
    path('clear-chat/', ClearChatView.as_view(), name='clear-chat'),
]
