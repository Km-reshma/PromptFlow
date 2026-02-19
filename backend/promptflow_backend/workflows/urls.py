from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChatView, WorkflowView, N8nCredentialView  # You can add ChatView, PromptView if needed

router = DefaultRouter()
router.register(r'workflows', WorkflowView, basename='workflow')
router.register(r'chats', ChatView, basename='chat')  # Uncomment if ChatView is implemented
router.register(r'n8n-credentials', N8nCredentialView, basename='n8n-credential')


urlpatterns = [
    path('', include(router.urls)),
]