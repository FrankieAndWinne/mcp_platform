from fastapi import APIRouter
from backend.models.mcp import MCPDefinition
from templates import get_all_templates

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=dict)
def list_templates():
    """List all available API templates"""
    templates = get_all_templates()
    return {
        "templates": [
            {
                "id": key,
                "name": template.name,
                "description": template.description,
                "base_url": template.base_url,
                "tools_count": len(template.tools)
            }
            for key, template in templates.items()
        ]
    }


@router.get("/{template_id}", response_model=MCPDefinition)
def get_template(template_id: str):
    """Get a specific template by ID"""
    templates = get_all_templates()
    if template_id not in templates:
        return {"error": "Template not found"}
    return templates[template_id]
