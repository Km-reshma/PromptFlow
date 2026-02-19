from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from accounts.authentication import AuthmateIntrospectionAuthentication
from .serializers import WorkflowSerializer, ChatSerializer, N8nCredentialSerializer
from .models import Workflow, Chat, Prompt, N8nCredential
from .services.workflow_generator import generate_n8n_workflow, edit_n8n_workflow
from .services.n8n_connector import create_n8n_workflow, get_n8n_workflow, get_n8n_workflows, update_n8n_workflow, delete_n8n_workflow
from django.db import transaction
import uuid


class ChatView(viewsets.ModelViewSet):
    queryset = Chat.objects.all()
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [AuthmateIntrospectionAuthentication]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return Chat.objects.filter(user=self.request.user)
    
class N8nCredentialView(viewsets.ModelViewSet):
    queryset = N8nCredential.objects.all()
    serializer_class = N8nCredentialSerializer  # Replace with actual serializer for N8nCredential
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [AuthmateIntrospectionAuthentication]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return N8nCredential.objects.filter(user=self.request.user)

class WorkflowView(viewsets.ModelViewSet):
    queryset = Workflow.objects.all()
    serializer_class = WorkflowSerializer
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [AuthmateIntrospectionAuthentication]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    def get_queryset(self):
        return Workflow.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def test_generation(self, request):
        """Test endpoint to check if workflow generation is working"""
        try:
            print("=== Testing workflow generation ===")
            
            # Test basic imports
            from .services.workflow_generator import generate_n8n_workflow
            print("✓ Imports successful")
            
            # Test environment variables
            from decouple import config
            api_key = config("OPENROUTER_API_KEY", default="NOT_SET")
            model_name = config("MODEL_NAME", default="NOT_SET")
            print(f"✓ Environment - API Key: {'SET' if api_key != 'NOT_SET' else 'NOT_SET'}")
            print(f"✓ Environment - Model: {model_name}")
            
            # Test simple generation
            test_prompt = "Create a simple workflow that sends an email"
            workflow_json, response_text = generate_n8n_workflow(test_prompt, None)
            print(f"✓ Generation successful - JSON: {bool(workflow_json)}, Text: {bool(response_text)}")
            
            return Response({
                "success": True,
                "message": "Workflow generation is working",
                "api_key_set": api_key != "NOT_SET",
                "model_name": model_name,
                "test_workflow_generated": bool(workflow_json)
            })
        except Exception as e:
            import traceback
            error_details = {
                "error": str(e),
                "type": type(e).__name__,
                "traceback": traceback.format_exc()
            }
            print(f"✗ Test failed: {error_details}")
            return Response(error_details, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Workflow.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        print(f"=== Workflow Creation Debug ===")
        print(f"Request method: {request.method}")
        print(f"Request data: {request.data}")
        print(f"User: {request.user}")
        
        prompt = request.data.get("prompt")
        chat_id = request.data.get("chat_id")

        print(f"Extracted - prompt: {prompt}, chat_id: {chat_id}")

        # Validate prompt
        if not prompt:
            print("ERROR: Prompt is required")
            return Response({"error": "Prompt is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate and handle chat_id
        chat = None
        if chat_id:
            # Convert to string if it's an integer
            chat_id_str = str(chat_id)
            
            # Try to find chat by UUID first, then by integer ID as fallback
            try:
                # First try to validate as UUID
                uuid.UUID(chat_id_str)
                chat = Chat.objects.get(chat_id=chat_id_str, user=request.user)
            except ValueError:
                # If not a valid UUID, try to find by integer ID
                try:
                    chat_int_id = int(chat_id)
                    chat = Chat.objects.get(id=chat_int_id, user=request.user)
                    chat_id = str(chat.chat_id)  # Use the UUID for consistency
                except (ValueError, Chat.DoesNotExist):
                    return Response({"error": "Invalid chat_id format"}, status=status.HTTP_400_BAD_REQUEST)
            except Chat.DoesNotExist:
                return Response({"error": "Chat not found"}, status=status.HTTP_400_BAD_REQUEST)

        # Use transaction to ensure data consistency
        try:
            with transaction.atomic():
                # Create new chat if none provided
                if not chat:
                    chat = Chat.objects.create(
                        user=request.user, 
                        title=prompt[:50] + "..." if len(prompt) > 50 else prompt
                    )
                    chat_id = str(chat.chat_id)  # Use the chat UUID for client

                # Generate workflow with your service
                try:
                    print(f"Calling generate_n8n_workflow with prompt: {prompt[:100]}...")
                    
                    # Test if we can import the function
                    from .services.workflow_generator import generate_n8n_workflow
                    print("✓ Import successful")
                    
                    # Test environment
                    from decouple import config
                    api_key = config("OPENROUTER_API_KEY", default="NOT_SET")
                    if api_key == "NOT_SET":
                        raise Exception("OPENROUTER_API_KEY not set in environment")
                    print("✓ API key configured")
                    
                    workflow_json, response_text = generate_n8n_workflow(prompt, chat)
                    print(f"Generated workflow successfully. JSON keys: {list(workflow_json.keys()) if workflow_json else 'None'}")
                    print(f"Response text length: {len(response_text) if response_text else 0}")
                except ImportError as e:
                    print(f"IMPORT ERROR: {str(e)}")
                    return Response({"error": f"Import error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                except Exception as e:
                    print(f"ERROR in generate_n8n_workflow: {str(e)}")
                    print(f"Exception type: {type(e)}")
                    import traceback
                    print(f"Traceback: {traceback.format_exc()}")
                    return Response({"error": f"Workflow generation failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

                # Validate that we got proper response
                if not workflow_json:
                    print("ERROR: No workflow JSON returned")
                    # Provide a fallback basic workflow
                    workflow_json = {
                        "name": f"Workflow: {prompt[:50]}",
                        "nodes": [
                            {
                                "name": "Manual Trigger",
                                "type": "n8n-nodes-base.manualTrigger",
                                "typeVersion": 1,
                                "position": [250, 300],
                                "parameters": {}
                            }
                        ],
                        "connections": {},
                        "settings": {}
                    }
                    response_text = f"Generated basic workflow for: {prompt}"
                    print("Using fallback workflow structure")

                # Save prompt
                Prompt.objects.create(
                    chat=chat,
                    user=request.user,
                    prompt_text=prompt,
                    response_text=response_text or "",
                )

                # Save workflow
                workflow = Workflow.objects.create(
                    user=request.user,
                    prompt=prompt,
                    workflow_json=workflow_json
                )

                serializer = self.get_serializer(workflow)
                data = serializer.data
                data['chat_id'] = chat_id  # Return chat_id so frontend can reuse

                # Try to create workflow in n8n (optional - don't fail if n8n is not configured)
                try:
                    # Fetch user's n8n credentials
                    n8n_credential = N8nCredential.objects.filter(user=request.user).first()
                    if n8n_credential:
                        print(f"Found N8N credentials: {n8n_credential.name} - {n8n_credential.n8n_url}")
                        
                        # Create workflow in n8n
                        n8n_response = create_n8n_workflow(
                            instance_url=n8n_credential.n8n_url,
                            instance_api_key=n8n_credential.n8n_api_key,
                            workflow_json=workflow_json
                        )

                        if n8n_response and 'id' in n8n_response:
                            # Update local workflow with n8n workflow ID
                            workflow.workflow_id = n8n_response['id']
                            workflow.save()
                            data['n8n_workflow'] = n8n_response  # Include n8n response for reference
                            data['n8n_created'] = True
                            print(f"Successfully created workflow in N8N with ID: {n8n_response['id']}")
                        elif n8n_response and 'error' in n8n_response:
                            # N8N creation failed but don't fail the whole request
                            data['n8n_created'] = False
                            data['n8n_error'] = n8n_response['error']
                            print(f"N8N creation failed: {n8n_response['error']}")
                        else:
                            # Unexpected response format
                            data['n8n_created'] = False
                            data['n8n_error'] = f"Unexpected response from N8N: {n8n_response}"
                            print(f"Unexpected N8N response: {n8n_response}")
                    else:
                        # No n8n credentials - workflow created locally only
                        data['n8n_created'] = False
                        data['n8n_message'] = "Workflow created locally. Set up n8n credentials to sync with n8n instance."
                        print("No N8N credentials found - workflow created locally only")
                
                except Exception as e:
                    # N8N integration failed but don't fail the whole request
                    data['n8n_created'] = False
                    data['n8n_error'] = f"n8n integration failed: {str(e)}"
                    print(f"N8N integration exception: {str(e)}")

                return Response(data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Database error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def patch(self, request, *args, **kwargs):
        """
        Handle PATCH /api/workflows/ (collection endpoint) with workflow_id in body.
        If pk is in kwargs (detail endpoint), delegate to partial_update.
        Otherwise, extract workflow_id from body and find by workflow_id field (N8N ID).
        """
        # Check if this is a detail request (has pk in URL)
        if kwargs.get('pk'):
            return self.partial_update(request, *args, **kwargs)
        
        # Collection endpoint - get workflow_id from body
        workflow_id = request.data.get("workflow_id") or request.data.get("workflowId") or request.data.get("id")
        
        print(f"=== PATCH Collection Endpoint Debug ===")
        print(f"Request data: {request.data}")
        print(f"Extracted workflow_id: {workflow_id}")
        
        if not workflow_id:
            return Response(
                {"error": "workflow_id (or workflowId or id) is required in request body for collection PATCH"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        # Look up workflow by workflow_id field (which stores N8N workflow ID)
        try:
            # Debug: Show all workflows for this user
            all_user_workflows = Workflow.objects.filter(user=request.user)
            print(f"User has {all_user_workflows.count()} workflows:")
            for wf in all_user_workflows[:5]:
                print(f"  - ID: {wf.id}, workflow_id: {wf.workflow_id}, created: {wf.created_at}")
            
            # Try to find workflow in database
            try:
                workflow = Workflow.objects.get(workflow_id=workflow_id, user=request.user)
                print(f"Found workflow with N8N ID {workflow_id}, Django ID: {workflow.id}")
            except Workflow.DoesNotExist:
                # Workflow doesn't exist in our database, but exists in N8N
                # Fetch it from N8N and create a database record
                print(f"Workflow {workflow_id} not in database, fetching from N8N...")
                
                n8n_credential = N8nCredential.objects.filter(user=request.user).first()
                if not n8n_credential:
                    return Response(
                        {"error": "N8N credentials not configured. Cannot fetch workflow from N8N."}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Fetch workflow from N8N
                n8n_workflow = get_n8n_workflow(
                    instance_url=n8n_credential.n8n_url,
                    instance_api_key=n8n_credential.n8n_api_key,
                    workflow_id=workflow_id
                )
                
                if not n8n_workflow or 'error' in n8n_workflow:
                    return Response(
                        {"error": f"Workflow '{workflow_id}' not found in N8N or you don't have access to it."}, 
                        status=status.HTTP_404_NOT_FOUND
                    )
                
                # Clean the N8N workflow - remove read-only fields before storing
                from .services.n8n_connector import clean_workflow_for_n8n
                cleaned_workflow = clean_workflow_for_n8n(n8n_workflow)
                
                # Create a database record for this N8N workflow
                workflow = Workflow.objects.create(
                    user=request.user,
                    workflow_id=workflow_id,
                    prompt=f"Imported from N8N: {n8n_workflow.get('name', 'Unnamed Workflow')}",
                    workflow_json=cleaned_workflow  # Store cleaned version
                )
                print(f"Created database record for N8N workflow {workflow_id}, Django ID: {workflow.id}")
            
            # Set the Django primary key in kwargs so update method works
            kwargs['pk'] = str(workflow.id)
            self.kwargs['pk'] = str(workflow.id)
            
            return self.partial_update(request, *args, **kwargs)
            
        except Workflow.DoesNotExist:
            print(f"Workflow with workflow_id={workflow_id} not found for user {request.user}")
            return Response(
                {"error": f"Workflow with workflow_id '{workflow_id}' not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f"Error in patch: {str(e)}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
            raise

    def partial_update(self, request, *args, **kwargs):
        """Handle PATCH requests - delegates to update method"""
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        prompt = request.data.get("prompt")
        chat_id = request.data.get("chat_id")
        workflow_id = kwargs.get('pk')  # Get workflow ID from URL parameters

        # Validate prompt
        if not prompt:
            return Response({"error": "Prompt is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Get the existing workflow
        try:
            workflow = self.get_object()  # This gets the workflow by ID from URL
            existing_workflow_json = workflow.workflow_json
        except Workflow.DoesNotExist:
            return Response({"error": "Workflow not found"}, status=status.HTTP_404_NOT_FOUND)

        # Validate and handle chat_id
        chat = None
        if chat_id:
            # Convert to string if it's an integer
            chat_id_str = str(chat_id)
            
            # Try to find chat by UUID first, then by integer ID as fallback
            try:
                # First try to validate as UUID
                uuid.UUID(chat_id_str)
                chat = Chat.objects.get(chat_id=chat_id_str, user=request.user)
            except ValueError:
                # If not a valid UUID, try to find by integer ID
                try:
                    chat_int_id = int(chat_id)
                    chat = Chat.objects.get(id=chat_int_id, user=request.user)
                    chat_id = str(chat.chat_id)  # Use the UUID for consistency
                except (ValueError, Chat.DoesNotExist):
                    return Response({"error": "Invalid chat_id format"}, status=status.HTTP_400_BAD_REQUEST)
            except Chat.DoesNotExist:
                return Response({"error": "Chat not found"}, status=status.HTTP_400_BAD_REQUEST)

        # Use transaction to ensure data consistency
        try:
            with transaction.atomic():
                # Create new chat if none provided
                if not chat:
                    chat = Chat.objects.create(
                        user=request.user, 
                        title=prompt[:50] + "..." if len(prompt) > 50 else prompt
                    )
                    chat_id = str(chat.chat_id)  # Use the chat UUID for client

                # Edit the existing workflow with your service
                try:
                    updated_workflow_json, response_text = edit_n8n_workflow(prompt, chat, existing_workflow_json)
                except Exception as e:
                    print(f"ERROR in edit_n8n_workflow: {str(e)}")
                    import traceback
                    print(f"Traceback: {traceback.format_exc()}")
                    return Response({"error": f"Workflow editing failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

                # Validate that we got proper response
                if not updated_workflow_json:
                    return Response({"error": "Failed to generate updated workflow JSON"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

                # Save prompt
                Prompt.objects.create(
                    chat=chat,
                    user=request.user,
                    prompt_text=prompt,
                    response_text=response_text or "",
                )

                # Update the existing workflow
                workflow.prompt = prompt
                workflow.workflow_json = updated_workflow_json
                workflow.save()

                serializer = self.get_serializer(workflow)
                data = serializer.data
                data['chat_id'] = chat_id  # Return chat_id so frontend can reuse

                # Try to update workflow in n8n (optional - don't fail if n8n is not configured)
                try:
                    # Fetch user's n8n credentials
                    n8n_credential = N8nCredential.objects.filter(user=request.user).first()
                    if n8n_credential and workflow.workflow_id:
                        print(f"Found N8N credentials: {n8n_credential.name} - {n8n_credential.n8n_url}")
                        print(f"Updating N8N workflow with ID: {workflow.workflow_id}")
                        
                        # Update workflow in n8n
                        n8n_response = update_n8n_workflow(
                            instance_url=n8n_credential.n8n_url,
                            instance_api_key=n8n_credential.n8n_api_key,
                            workflow_id=workflow.workflow_id,
                            workflow_json=updated_workflow_json
                        )

                        if n8n_response and 'id' in n8n_response:
                            data['n8n_workflow'] = n8n_response  # Include n8n response for reference
                            data['n8n_updated'] = True
                            print(f"Successfully updated workflow in N8N with ID: {n8n_response['id']}")
                        elif n8n_response and 'error' in n8n_response:
                            # N8N update failed but don't fail the whole request
                            data['n8n_updated'] = False
                            data['n8n_error'] = n8n_response['error']
                            print(f"N8N update failed: {n8n_response['error']}")
                        else:
                            # Unexpected response format
                            data['n8n_updated'] = False
                            data['n8n_error'] = f"Unexpected response from N8N: {n8n_response}"
                            print(f"Unexpected N8N response: {n8n_response}")
                    elif n8n_credential and not workflow.workflow_id:
                        # Workflow exists locally but not in N8N, create it
                        print("Workflow not found in N8N, creating new workflow")
                        n8n_response = create_n8n_workflow(
                            instance_url=n8n_credential.n8n_url,
                            instance_api_key=n8n_credential.n8n_api_key,
                            workflow_json=updated_workflow_json
                        )
                        
                        if n8n_response and 'id' in n8n_response:
                            workflow.workflow_id = n8n_response['id']
                            workflow.save()
                            data['n8n_workflow'] = n8n_response
                            data['n8n_created'] = True
                            print(f"Successfully created workflow in N8N with ID: {n8n_response['id']}")
                        else:
                            data['n8n_created'] = False
                            data['n8n_error'] = n8n_response.get('error', 'Unknown error')
                    else:
                        # No n8n credentials - workflow updated locally only
                        data['n8n_updated'] = False
                        data['n8n_message'] = "Workflow updated locally. Set up n8n credentials to sync with n8n instance."
                        print("No N8N credentials found - workflow updated locally only")
                
                except Exception as e:
                    # N8N integration failed but don't fail the whole request
                    data['n8n_updated'] = False
                    data['n8n_error'] = f"n8n integration failed: {str(e)}"
                    print(f"N8N integration exception: {str(e)}")

                return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Database error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


