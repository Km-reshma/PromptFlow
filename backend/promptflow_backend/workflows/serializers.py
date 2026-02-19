from rest_framework import serializers
from .models import Workflow, Chat, Prompt, N8nCredential


class WorkflowSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workflow
        fields = '__all__'
        read_only_fields = ('user', 'workflow_json', 'workflow_id', 'created_at')


class ChatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ['id', 'chat_id', 'user', 'created_at', 'title']
        read_only_fields = ['user', 'chat_id', 'created_at']

class N8nCredentialSerializer(serializers.ModelSerializer):
    class Meta:
        model = N8nCredential
        fields = ['id', 'n8n_url', 'n8n_api_key', 'name', 'user', 'created_at']
        read_only_fields = ('user', 'created_at')
        extra_kwargs = {
            'n8n_api_key': {'write_only': True},  # Don't return API key in responses
            'n8n_url': {'required': True},
            'name': {'required': False, 'allow_blank': True}
        }

    def to_representation(self, instance):
        """Override to mask the API key in responses"""
        data = super().to_representation(instance)
        if 'n8n_api_key' in data and data['n8n_api_key']:
            # Mask the API key, show only last 4 characters
            data['n8n_api_key_masked'] = f"****{data['n8n_api_key'][-4:]}" if len(data['n8n_api_key']) > 4 else "****"
        data.pop('n8n_api_key', None)  # Remove the actual key from response
        return data


class PromptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prompt
        fields = '__all__'
        read_only_fields = ('user', 'created_at')
