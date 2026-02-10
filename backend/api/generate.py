from fastapi import APIRouter, HTTPException
from backend.models.mcp import MCPGenerateRequest, MCPDefinition
from backend.services.ai_service import AIService

router = APIRouter(prefix="/generate", tags=["generation"])


@router.post("/mcp", response_model=MCPDefinition)
async def generate_mcp(request: MCPGenerateRequest):
    """Generate MCP definition from natural language description"""
    try:
        ai_service = AIService()
        mcp_definition = ai_service.generate_mcp_definition(
            description=request.description,
            api_docs_url=request.api_docs_url
        )
        return mcp_definition
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate MCP: {str(e)}")
