# PromptFlow Backend

AI-powered n8n workflow generator with Django REST API. Generate automation workflows using natural language prompts with LangChain and OpenAI integration.

## 🚀 Features

- **AI Workflow Generation**: Convert natural language prompts into n8n-compatible JSON workflows
- **Chat Management**: Organize workflow generation sessions with persistent chat history
- **User Authentication**: Secure API with user-based access control
- **Memory-Enabled AI**: Contextual conversations with chat history for better workflow generation
- **RESTful API**: Complete CRUD operations for chats, workflows, and prompts
- **Transaction Safety**: Atomic database operations with rollback support

## 🏗️ Architecture

```
promptflow_backend/
├── accounts/              # User authentication & management
├── workflows/             # Core workflow generation logic
│   ├── models.py         # Chat, Workflow, Prompt models
│   ├── views.py          # API endpoints (ChatView, WorkflowView)
│   ├── serializers.py    # DRF serializers
│   ├── urls.py           # URL routing
│   └── services/
│       └── workflow_generator.py  # AI workflow generation logic
├── promptflow_backend/    # Django project settings
└── static/               # Static files
```

## 📋 Prerequisites

- Python 3.10+
- Django 4.2+
- PostgreSQL or SQLite
- OpenRouter/OpenAI API key

## 🛠️ Installation

### 1. Clone Repository
```bash
git clone <repository-url>
cd promptflow_backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the root directory:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite default)
DATABASE_URL=sqlite:///db.sqlite3

# OpenRouter/OpenAI Configuration
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=openai/gpt-3.5-turbo
YOUR_SITE_URL=http://localhost:8000
YOUR_SITE_NAME=PromptFlow

# Authentication (if using external auth)
AUTHMATE_INTROSPECTION_URL=your-auth-service-url
```

### 5. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # Optional: create admin user
```

### 6. Run Development Server
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

## 📡 API Endpoints

### Authentication
All endpoints require authentication via `AuthmateIntrospectionAuthentication` or Django session.

### Chat Management
```http
GET    /api/chats/           # List user's chats
POST   /api/chats/           # Create new chat
GET    /api/chats/{id}/      # Get specific chat
PATCH  /api/chats/{id}/      # Update chat title
DELETE /api/chats/{id}/      # Delete chat
```

### Workflow Generation
```http
GET    /api/workflows/       # List user's workflows
POST   /api/workflows/       # Generate new workflow
GET    /api/workflows/{id}/  # Get specific workflow
PATCH  /api/workflows/{id}/  # Update workflow
DELETE /api/workflows/{id}/  # Delete workflow
```

## 🔧 API Usage Examples

### Create a Chat
```bash
curl -X POST http://localhost:8000/api/chats/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"title": "Email Automation Chat"}'
```

### Generate Workflow
```bash
curl -X POST http://localhost:8000/api/workflows/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "prompt": "Send email via SMTP when new row is added to Google Sheet",
    "chat_id": "123e4567-e89b-12d3-a456-426614174000"
  }'
```

## 📊 Data Models

### Chat Model
```python
class Chat(models.Model):
    id = models.AutoField(primary_key=True)
    chat_id = models.UUIDField(default=uuid.uuid4, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

### Workflow Model
```python
class Workflow(models.Model):
    id = models.AutoField(primary_key=True)
    workflow_id = models.UUIDField(default=uuid.uuid4, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt = models.TextField()
    workflow_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
```

### Prompt Model
```python
class Prompt(models.Model):
    id = models.AutoField(primary_key=True)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='prompts')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt_text = models.TextField()
    response_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

## 🤖 AI Integration

### LangChain Configuration
The project uses LangChain with OpenRouter for AI-powered workflow generation:

```python
from langchain_openai import ChatOpenAI
from langchain_core.runnables.history import RunnableWithMessageHistory

llm = ChatOpenAI(
    api_key=config("OPENROUTER_API_KEY"),
    base_url=config("OPENROUTER_BASE_URL"),
    model=config("MODEL_NAME"),
    default_headers={
        "HTTP-Referer": config("YOUR_SITE_URL"),
        "X-Title": config("YOUR_SITE_NAME"),
    }
)
```

### Workflow Generation Process
1. User submits natural language prompt
2. System retrieves chat history for context
3. LangChain processes prompt with memory
4. AI generates n8n-compatible JSON workflow
5. Response includes structured workflow and metadata

## 🧪 Testing

### Run Tests
```bash
python manage.py test
```

### Manual API Testing
```bash
# Test workflow generation
python manage.py shell
>>> from workflows.services.workflow_generator import generate_n8n_workflow
>>> result = generate_n8n_workflow("Send email when form submitted", None)
>>> print(result)
```

## 🐳 Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://user:pass@db:5432/promptflow
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: promptflow
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## 🔒 Security

- **Authentication Required**: All endpoints require valid authentication
- **User Isolation**: Users can only access their own chats and workflows
- **Input Validation**: Comprehensive validation for all user inputs
- **Transaction Safety**: Database operations wrapped in atomic transactions
- **Environment Variables**: Sensitive data stored in environment variables

## 🚀 Frontend Integration

### JavaScript Example
```javascript
const API_BASE_URL = 'http://localhost:8000/api';

const generateWorkflow = async (prompt, chatId = null) => {
    const response = await fetch(`${API_BASE_URL}/workflows/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
            prompt: prompt,
            chat_id: chatId
        })
    });
    
    return await response.json();
};
```

### React Component
See the complete React integration example in the API documentation.

## 📈 Performance Considerations

- **Database Indexing**: Indexes on user foreign keys and UUID fields
- **Query Optimization**: Efficient queryset filtering by user
- **Memory Management**: Proper chat history management for AI context
- **Error Handling**: Comprehensive error handling with proper HTTP status codes

## 🛠️ Development

### Code Structure
- **Models**: Database schema in `models.py`
- **Views**: API endpoints in `views.py` 
- **Serializers**: Data validation in `serializers.py`
- **Services**: Business logic in `services/workflow_generator.py`
- **Authentication**: Custom auth in `accounts/authentication.py`

### Adding New Features
1. Update models if needed
2. Create/update serializers
3. Implement view logic
4. Add URL routing
5. Write tests
6. Update API documentation

## 🐛 Troubleshooting

### Common Issues

#### OpenAI API Errors
```bash
# Check API key configuration
python manage.py shell
>>> from decouple import config
>>> print(config("OPENROUTER_API_KEY"))
```

#### Database Migration Issues
```bash
python manage.py makemigrations --dry-run
python manage.py migrate --fake-initial
```

#### Authentication Issues
- Verify `AuthmateIntrospectionAuthentication` configuration
- Check token format and headers
- Ensure user permissions are properly set

### Debug Mode
Enable debug logging in `settings.py`:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'workflows': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation
- Review the troubleshooting section

## 🗺️ Roadmap

- [ ] WebSocket support for real-time workflow generation
- [ ] Workflow templates and presets
- [ ] Advanced AI models integration
- [ ] Workflow validation and testing
- [ ] Export to multiple automation platforms
- [ ] Collaborative chat features
- [ ] Workflow versioning and history