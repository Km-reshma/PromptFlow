from django.contrib import admin
from .models import Workflow, Chat, Prompt, N8nCredential

# Register your models here.
admin.site.site_header = "PromptFlow Admin"
admin.site.site_title = "PromptFlow Admin Portal"
admin.site.index_title = "Welcome to PromptFlow Admin Portal"

admin.site.register(Workflow)
admin.site.register(Chat)
admin.site.register(Prompt)
admin.site.register(N8nCredential)  # Register the N8nCredential model
