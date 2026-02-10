from pydantic import BaseModel
from typing import Literal, Optional, List
from enum import Enum
from datetime import datetime


class AuthType(str, Enum):
    """Authentication types"""
    NONE = "none"
    API_KEY = "api_key"
    OAUTH2 = "oauth2"
    BEARER = "bearer"


class AuthConfig(BaseModel):
    """Authentication configuration"""
    type: AuthType
    config: dict = {}


class ToolParameter(BaseModel):
    """Tool parameter definition"""
    name: str
    type: Literal["string", "number", "boolean", "object", "array"]
    required: bool = False
    description: str = ""
    default: Optional[str] = None


class Tool(BaseModel):
    """Tool definition"""
    name: str
    description: str
    endpoint: str
    method: Literal["GET", "POST", "PUT", "DELETE", "PATCH"] = "GET"
    parameters: List[ToolParameter] = []
    response_mapping: Optional[dict] = None


class Resource(BaseModel):
    """Resource definition"""
    name: str
    uri: str
    description: str


class MCPDefinition(BaseModel):
    """Complete MCP definition"""
    id: str
    name: str
    description: str
    version: str = "1.0.0"
    base_url: str
    authentication: AuthConfig
    tools: List[Tool]
    resources: List[Resource] = []


class MCPCreate(BaseModel):
    """MCP creation request"""
    name: str
    description: Optional[str] = None
    slug: Optional[str] = None
    definition: MCPDefinition


class MCPUpdate(BaseModel):
    """MCP update request"""
    name: Optional[str] = None
    description: Optional[str] = None
    definition: Optional[MCPDefinition] = None
    status: Optional[Literal["draft", "active", "paused"]] = None


class MCPResponse(BaseModel):
    """MCP response"""
    id: str
    slug: str
    name: str
    description: Optional[str]
    definition: dict
    status: str
    endpoint: Optional[str]
    user_id: str
    usage_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class MCPGenerateRequest(BaseModel):
    """Request to generate MCP from natural language"""
    description: str
    api_docs_url: Optional[str] = None


class APICredentialCreate(BaseModel):
    """API Credential creation"""
    name: str
    value: str


class APICredentialResponse(BaseModel):
    """API Credential response (without value)"""
    id: str
    mcp_id: str
    name: str
    created_at: datetime
    
    class Config:
        from_attributes = True
