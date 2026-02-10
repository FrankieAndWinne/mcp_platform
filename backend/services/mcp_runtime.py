import httpx
from typing import Dict, Any, List, Optional
from backend.models.mcp import MCPDefinition, Tool, AuthType
from backend.db.schemas import APICredential
from backend.core.security import decrypt_credential
import json


class MCPRuntime:
    """Runtime for executing MCP tools"""
    
    def __init__(self, mcp_definition: MCPDefinition, credentials: List[APICredential]):
        self.definition = mcp_definition
        self.credentials = {cred.name: decrypt_credential(cred.value) for cred in credentials}
        self.base_url = mcp_definition.base_url
        self.auth_config = mcp_definition.authentication
    
    def get_auth_headers(self) -> Dict[str, str]:
        """Generate authentication headers"""
        headers = {}
        
        if self.auth_config.type == AuthType.API_KEY:
            # API Key authentication
            api_key_name = self.auth_config.config.get("header_name", "X-API-Key")
            api_key_value = self.credentials.get("api_key", "")
            if api_key_value:
                headers[api_key_name] = api_key_value
        
        elif self.auth_config.type == AuthType.BEARER:
            # Bearer token authentication
            token = self.credentials.get("token", "")
            if token:
                headers["Authorization"] = f"Bearer {token}"
        
        return headers
    
    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a tool with given arguments"""
        # Find the tool
        tool = next((t for t in self.definition.tools if t.name == tool_name), None)
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        # Build request
        url = self.base_url.rstrip('/') + '/' + tool.endpoint.lstrip('/')
        headers = self.get_auth_headers()
        headers["Content-Type"] = "application/json"
        
        # Prepare parameters
        params = {}
        data = None
        
        if tool.method in ["GET", "DELETE"]:
            params = arguments
        else:
            data = arguments
        
        # Make request
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=tool.method,
                url=url,
                headers=headers,
                params=params,
                json=data,
                timeout=30.0
            )
            response.raise_for_status()
            
            # Try to parse JSON response
            try:
                return response.json()
            except:
                return response.text
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools"""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        param.name: {
                            "type": param.type,
                            "description": param.description
                        }
                        for param in tool.parameters
                    },
                    "required": [p.name for p in tool.parameters if p.required]
                }
            }
            for tool in self.definition.tools
        ]
    
    def list_resources(self) -> List[Dict[str, Any]]:
        """List all available resources"""
        return [
            {
                "uri": resource.uri,
                "name": resource.name,
                "description": resource.description
            }
            for resource in self.definition.resources
        ]
