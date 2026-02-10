from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import Dict, Any
from backend.db.database import get_db
from backend.db.schemas import MCP, APICredential
from backend.models.mcp import MCPDefinition
from backend.services.mcp_runtime import MCPRuntime
import json

router = APIRouter(prefix="/mcp", tags=["mcp-runtime"])


@router.post("/{user_id}/{mcp_slug}")
async def handle_mcp_request(
    user_id: str,
    mcp_slug: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle MCP protocol requests"""
    # Find the MCP
    mcp = db.query(MCP).filter(
        MCP.user_id == user_id,
        MCP.slug == mcp_slug,
        MCP.status == "active"
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found or not active")
    
    # Get credentials
    credentials = db.query(APICredential).filter(APICredential.mcp_id == mcp.id).all()
    
    # Parse MCP definition
    mcp_definition = MCPDefinition(**mcp.definition)
    
    # Create runtime
    runtime = MCPRuntime(mcp_definition, credentials)
    
    # Parse request body
    body = await request.json()
    
    # Handle different MCP protocol methods
    method = body.get("method", "")
    
    try:
        if method == "tools/list":
            # List available tools
            tools = runtime.list_tools()
            return {
                "tools": tools
            }
        
        elif method == "tools/call":
            # Execute a tool
            params = body.get("params", {})
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            if not tool_name:
                raise HTTPException(status_code=400, detail="Tool name required")
            
            result = await runtime.execute_tool(tool_name, arguments)
            
            # Update usage count
            mcp.usage_count += 1
            db.commit()
            
            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(result, indent=2)
                    }
                ]
            }
        
        elif method == "resources/list":
            # List available resources
            resources = runtime.list_resources()
            return {
                "resources": resources
            }
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown method: {method}")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")


@router.get("/{user_id}/{mcp_slug}/info")
def get_mcp_info(
    user_id: str,
    mcp_slug: str,
    db: Session = Depends(get_db)
):
    """Get MCP information (for testing/debugging)"""
    mcp = db.query(MCP).filter(
        MCP.user_id == user_id,
        MCP.slug == mcp_slug
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    return {
        "name": mcp.name,
        "description": mcp.description,
        "status": mcp.status,
        "endpoint": mcp.endpoint,
        "usage_count": mcp.usage_count,
        "tools": [tool["name"] for tool in mcp.definition.get("tools", [])]
    }
