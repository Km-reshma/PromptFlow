from django.db import models
from django.conf import settings
import uuid


class Chat(models.Model):
    id = models.AutoField(primary_key=True)
    chat_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255, blank=True, null=True)  # Optional

    def __str__(self):
        return f"Chat {self.chat_id} by {self.user.username}"


class Prompt(models.Model):
    id = models.AutoField(primary_key=True)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='prompts')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    prompt_text = models.TextField()
    response_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prompt by {self.user.username} on {self.created_at}"


class Workflow(models.Model):
    id = models.AutoField(primary_key=True)
    workflow_id = models.CharField(max_length=255, blank=True, null=True, unique=True, help_text="N8N Workflow ID")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    prompt = models.TextField()
    workflow_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Workflow by {self.user.username} on {self.created_at}"


class N8nCredential(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)  # Name for the credential
    n8n_api_key = models.CharField(max_length=255, help_text="API Key for n8n instance")
    n8n_url = models.URLField(default='https://your-instance-name.app.n8n.cloud')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Credential {self.name} by {self.user.username}"
