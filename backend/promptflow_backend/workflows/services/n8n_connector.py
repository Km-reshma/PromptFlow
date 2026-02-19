import requests
import json


def create_n8n_workflow(instance_url, instance_api_key, workflow_json):
    """Create a workflow in n8n instance"""
    try:
        # Ensure URL doesn't end with trailing slash
        base_url = instance_url.rstrip('/')
        
        # Validate URL format
        if not base_url.startswith(('http://', 'https://')):
            return {"error": "Invalid URL format. Must start with http:// or https://"}
        
        print(f"Attempting to connect to N8N at: {base_url}")
        
        # Clean workflow JSON - remove read-only fields that N8N doesn't accept
        cleaned_workflow = clean_workflow_for_n8n(workflow_json)
        
        print(f"Sending workflow to N8N: {json.dumps(cleaned_workflow, indent=2)}")
        print(f"Making POST request to: {base_url}/api/v1/workflows")
        
        response = requests.post(
            f"{base_url}/api/v1/workflows",
            headers={
                "Content-Type": "application/json",
                "X-N8N-API-KEY": instance_api_key
            },
            json=cleaned_workflow,
            timeout=60  # Increased timeout to 60 seconds
        )
        
        print(f"N8N Response Status: {response.status_code}")
        print(f"N8N Response Headers: {dict(response.headers)}")
        print(f"N8N Response Content: {response.text[:500]}...")
        
        # Check response status
        if response.status_code == 401:
            return {"error": "Invalid N8N API key"}
        elif response.status_code == 404:
            return {"error": "N8N API endpoint not found. Check your N8N URL and version."}
        elif response.status_code >= 400:
            return {"error": f"N8N API error: {response.status_code} - {response.text}"}
        
        # Raise exception for other bad status codes
        response.raise_for_status()
        
        result = response.json()
        print(f"N8N workflow created successfully: {result.get('id', 'unknown-id')}")
        return result
        
    except requests.exceptions.ConnectTimeout:
        error_msg = f"Connection timeout to N8N instance at {base_url}. Check if N8N is running."
        print(f"N8N Connection Error: {error_msg}")
        return {"error": error_msg}
    except requests.exceptions.ReadTimeout:
        error_msg = f"Read timeout from N8N instance at {base_url}. N8N is taking too long to respond."
        print(f"N8N Read Timeout: {error_msg}")
        return {"error": error_msg}
    except requests.exceptions.ConnectionError:
        error_msg = f"Cannot connect to N8N instance at {base_url}. Check if N8N is running and URL is correct."
        print(f"N8N Connection Error: {error_msg}")
        return {"error": error_msg}
    except requests.exceptions.RequestException as e:
        error_msg = f"N8N API request failed: {str(e)}"
        print(f"N8N API Error: {error_msg}")
        return {"error": error_msg}
    except Exception as e:
        error_msg = f"Unexpected error connecting to N8N: {str(e)}"
        print(f"N8N Connector Error: {error_msg}")
        return {"error": error_msg}


def clean_workflow_for_n8n(workflow_json):
    """Clean workflow JSON to only include fields that N8N API accepts"""
    if not isinstance(workflow_json, dict):
        return workflow_json
    
    print(f"Original workflow keys: {list(workflow_json.keys())}")
    
    # Only include fields that N8N API explicitly accepts (removed 'tags' as it's read-only)
    allowed_workflow_fields = ['name', 'nodes', 'connections', 'settings', 'staticData']
    
    # Create completely clean workflow with only allowed fields
    cleaned = {}
    
    # Copy only allowed top-level fields
    for field in allowed_workflow_fields:
        if field in workflow_json:
            cleaned[field] = workflow_json[field]
    
    # Ensure required fields with defaults
    if 'name' not in cleaned or not cleaned['name']:
        cleaned['name'] = 'Generated Workflow'
    
    if 'nodes' not in cleaned:
        cleaned['nodes'] = []
    
    if 'connections' not in cleaned:
        cleaned['connections'] = {}
    
    # Settings should be minimal - empty object is safest
    cleaned['settings'] = {}
    
    # Clean nodes - only include fields N8N API accepts
    if 'nodes' in cleaned and isinstance(cleaned['nodes'], list):
        clean_nodes = []
        for node in cleaned['nodes']:
            if isinstance(node, dict):
                # Only keep allowed node properties
                allowed_node_fields = ['name', 'type', 'typeVersion', 'position', 'parameters', 'credentials']
                
                clean_node = {}
                for field in allowed_node_fields:
                    if field in node:
                        clean_node[field] = node[field]
                
                # Ensure required node fields with defaults
                if 'name' not in clean_node or not clean_node['name']:
                    clean_node['name'] = clean_node.get('type', 'Unknown Node')
                
                if 'type' not in clean_node:
                    clean_node['type'] = 'n8n-nodes-base.noOp'
                
                if 'position' not in clean_node:
                    clean_node['position'] = [0, 0]
                
                if 'parameters' not in clean_node:
                    clean_node['parameters'] = {}
                
                if 'typeVersion' not in clean_node:
                    clean_node['typeVersion'] = 1
                
                # Clean parameters - remove any non-standard fields
                if isinstance(clean_node.get('parameters'), dict):
                    # Remove any fields that might cause issues
                    params = clean_node['parameters'].copy()
                    # Remove credentials from parameters if it exists (should be at node level)
                    params.pop('credentials', None)
                    clean_node['parameters'] = params
                
                clean_nodes.append(clean_node)
        
        cleaned['nodes'] = clean_nodes
    
    # Clean connections - ensure proper format
    if 'connections' in cleaned:
        if not isinstance(cleaned['connections'], dict):
            cleaned['connections'] = {}
    
    # Remove staticData if it's empty or not properly formatted
    if 'staticData' in cleaned:
        if not isinstance(cleaned['staticData'], dict) or not cleaned['staticData']:
            del cleaned['staticData']
    
    print(f"Final workflow keys: {list(cleaned.keys())}")
    print(f"Cleaned workflow JSON: {json.dumps(cleaned, indent=2)[:1000]}...")
    return cleaned


def get_n8n_workflow(instance_url, instance_api_key, workflow_id):
  response = requests.get(
      f"{instance_url}/api/v1/workflows/{workflow_id}",
      headers={
          "Content-Type": "application/json",
          "X-N8N-API-KEY": instance_api_key
      }
  )
  
  return response.json()


def get_n8n_workflows(instance_url, instance_api_key):
  response = requests.get(
      f"{instance_url}/api/v1/workflows",
      headers={
          "Content-Type": "application/json",
          "X-N8N-API-KEY": instance_api_key
      }
  )
  return response.json()

def update_n8n_workflow(instance_url, instance_api_key, workflow_id, workflow_json):
    """Update a workflow in n8n instance"""
    try:
        base_url = instance_url.rstrip('/')
        
        # Clean workflow JSON for update
        cleaned_workflow = clean_workflow_for_n8n(workflow_json)
        
        response = requests.put(
            f"{base_url}/api/v1/workflows/{workflow_id}",
            headers={
                "Content-Type": "application/json",
                "X-N8N-API-KEY": instance_api_key
            },
            json=cleaned_workflow,
            timeout=10
        )
        
        if response.status_code >= 400:
            return {"error": f"N8N API error: {response.status_code} - {response.text}"}
        
        return response.json()
        
    except Exception as e:
        return {"error": str(e)}

def delete_n8n_workflow(instance_url, instance_api_key, workflow_id):
  response = requests.delete(
      f"{instance_url}/api/v1/workflows/{workflow_id}",
      headers={
          "Content-Type": "application/json",
          "X-N8N-API-KEY": instance_api_key
      }
  )
  return response.status_code, response.text
