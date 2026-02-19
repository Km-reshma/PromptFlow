import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import authentication, exceptions

User = get_user_model()

class AuthmateIntrospectionAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).decode()
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split()[1]

        # Call the introspect API endpoint
        resp = requests.post(
            settings.AUTHMATE_INTROSPECT_URL,
            headers={
                'Authorization': f'Bearer {token}',
                'X-API-Key': settings.AUTHMATE_API_KEY
            },
        )

        if resp.status_code == 401:
            raise exceptions.AuthenticationFailed('No JWT token provided or token has expired')
        elif resp.status_code == 400:
            raise exceptions.AuthenticationFailed('Token does not contain user_id')
        elif resp.status_code == 200:
            data = resp.json()
            user_id = data.get('user_id')
            if not user_id:
                raise exceptions.AuthenticationFailed('Token does not contain user_id')
            # Optionally check for message or other fields if needed
            user, _ = User.objects.get_or_create(id=user_id, defaults={'username': user_id})
            return (user, None)
        else:
            # Handle invalid token or other errors
            try:
                data = resp.json()
                error_msg = data.get('error', 'Invalid token')
            except Exception:
                error_msg = 'Invalid token'
            raise exceptions.AuthenticationFailed(error_msg)
