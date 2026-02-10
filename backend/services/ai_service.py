import anthropic
from backend.core.config import settings
from backend.models.mcp import MCPDefinition, Tool, ToolParameter, AuthConfig, AuthType
import json


class AIService:
    """Service for AI-powered MCP generation"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    
    def generate_mcp_definition(self, description: str, api_docs_url: str = None) -> MCPDefinition:
        """Generate MCP definition from natural language description"""
        
        system_prompt = """You are an expert at creating Model Context Protocol (MCP) server definitions from natural language descriptions.

Given a user's description of what they want to connect to an API, generate a complete MCP definition in JSON format.

The MCP definition should follow this schema:
{
  "id": "unique-id",
  "name": "MCP Name",
  "description": "What this MCP does",
  "version": "1.0.0",
  "base_url": "https://api.example.com",
  "authentication": {
    "type": "api_key" | "bearer" | "oauth2" | "none",
    "config": {}
  },
  "tools": [
    {
      "name": "tool_name",
      "description": "What this tool does",
      "endpoint": "/api/endpoint",
      "method": "GET" | "POST" | "PUT" | "DELETE",
      "parameters": [
        {
          "name": "param_name",
          "type": "string" | "number" | "boolean" | "object",
          "required": true | false,
          "description": "What this parameter does"
        }
      ]
    }
  ],
  "resources": []
}

Rules:
1. Generate realistic API endpoints based on the description
2. Include all necessary parameters for each tool
3. Choose appropriate HTTP methods
4. Infer authentication type from context
5. Use snake_case for tool and parameter names
6. Provide clear descriptions

Return ONLY the JSON object, no other text."""

        user_prompt = f"Create an MCP definition for: {description}"
        if api_docs_url:
            user_prompt += f"\n\nAPI Documentation URL: {api_docs_url}"
        
        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            # Parse the response
            response_text = message.content[0].text
            
            # Try to extract JSON if it's wrapped in markdown
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            # Parse JSON
            mcp_data = json.loads(response_text)
            
            # Convert to Pydantic model
            return MCPDefinition(**mcp_data)
            
        except Exception as e:
            # Fallback: Return a basic template
            import uuid
            return MCPDefinition(
                id=str(uuid.uuid4()),
                name="Custom API",
                description=description,
                version="1.0.0",
                base_url="https://api.example.com",
                authentication=AuthConfig(type=AuthType.API_KEY, config={}),
                tools=[
                    Tool(
                        name="example_tool",
                        description="Example tool - please configure",
                        endpoint="/api/endpoint",
                        method="GET",
                        parameters=[
                            ToolParameter(
                                name="query",
                                type="string",
                                required=True,
                                description="Query parameter"
                            )
                        ]
                    )
                ],
                resources=[]
            )
