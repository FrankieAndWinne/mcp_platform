from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.db.database import get_db
from backend.db.schemas import MCP, APICredential
from backend.models.mcp import (
    MCPCreate, MCPUpdate, MCPResponse, 
    APICredentialCreate, APICredentialResponse
)
from backend.core.security import encrypt_credential, decrypt_credential
from backend.core.config import settings
import uuid
import re

router = APIRouter(prefix="/mcps", tags=["mcps"])


def create_slug(name: str) -> str:
    """Create URL-friendly slug from name"""
    slug = name.lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')


@router.post("", response_model=MCPResponse, status_code=status.HTTP_201_CREATED)
def create_mcp(mcp_data: MCPCreate, user_id: str, db: Session = Depends(get_db)):
    """Create a new MCP"""
    # Generate slug if not provided
    slug = mcp_data.slug or create_slug(mcp_data.name)
    
    # Check if slug exists for this user
    existing = db.query(MCP).filter(
        MCP.user_id == user_id,
        MCP.slug == slug
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"MCP with slug '{slug}' already exists"
        )
    
    # Generate endpoint URL
    endpoint = f"{settings.platform_base_url}/mcp/{user_id}/{slug}"
    
    # Create MCP
    db_mcp = MCP(
        slug=slug,
        name=mcp_data.name,
        description=mcp_data.description,
        definition=mcp_data.definition.model_dump(),
        endpoint=endpoint,
        user_id=user_id,
        status="draft"
    )
    
    db.add(db_mcp)
    db.commit()
    db.refresh(db_mcp)
    
    return MCPResponse.model_validate(db_mcp)


@router.get("", response_model=List[MCPResponse])
def list_mcps(user_id: str, db: Session = Depends(get_db)):
    """List all MCPs for current user"""
    mcps = db.query(MCP).filter(MCP.user_id == user_id).all()
    return [MCPResponse.model_validate(mcp) for mcp in mcps]


@router.get("/{mcp_id}", response_model=MCPResponse)
def get_mcp(mcp_id: str, user_id: str, db: Session = Depends(get_db)):
    """Get a specific MCP"""
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    return MCPResponse.model_validate(mcp)


@router.put("/{mcp_id}", response_model=MCPResponse)
def update_mcp(mcp_id: str, mcp_data: MCPUpdate, user_id: str, db: Session = Depends(get_db)):
    """Update an MCP"""
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    # Update fields
    if mcp_data.name is not None:
        mcp.name = mcp_data.name
    if mcp_data.description is not None:
        mcp.description = mcp_data.description
    if mcp_data.definition is not None:
        mcp.definition = mcp_data.definition.model_dump()
    if mcp_data.status is not None:
        mcp.status = mcp_data.status
    
    db.commit()
    db.refresh(mcp)
    
    return MCPResponse.model_validate(mcp)


@router.delete("/{mcp_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mcp(mcp_id: str, user_id: str, db: Session = Depends(get_db)):
    """Delete an MCP"""
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    db.delete(mcp)
    db.commit()
    
    return None


# API Credentials endpoints
@router.post("/{mcp_id}/credentials", response_model=APICredentialResponse, status_code=status.HTTP_201_CREATED)
def create_credential(
    mcp_id: str, 
    credential_data: APICredentialCreate, 
    user_id: str, 
    db: Session = Depends(get_db)
):
    """Add API credential to MCP"""
    # Verify MCP ownership
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    # Encrypt credential
    encrypted_value = encrypt_credential(credential_data.value)
    
    # Create credential
    db_credential = APICredential(
        mcp_id=mcp_id,
        name=credential_data.name,
        value=encrypted_value
    )
    
    db.add(db_credential)
    db.commit()
    db.refresh(db_credential)
    
    return APICredentialResponse.model_validate(db_credential)


@router.get("/{mcp_id}/credentials", response_model=List[APICredentialResponse])
def list_credentials(mcp_id: str, user_id: str, db: Session = Depends(get_db)):
    """List credentials for an MCP"""
    # Verify MCP ownership
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    credentials = db.query(APICredential).filter(APICredential.mcp_id == mcp_id).all()
    return [APICredentialResponse.model_validate(cred) for cred in credentials]


@router.delete("/{mcp_id}/credentials/{credential_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_credential(
    mcp_id: str, 
    credential_id: str, 
    user_id: str, 
    db: Session = Depends(get_db)
):
    """Delete a credential"""
    # Verify MCP ownership
    mcp = db.query(MCP).filter(
        MCP.id == mcp_id,
        MCP.user_id == user_id
    ).first()
    
    if not mcp:
        raise HTTPException(status_code=404, detail="MCP not found")
    
    credential = db.query(APICredential).filter(
        APICredential.id == credential_id,
        APICredential.mcp_id == mcp_id
    ).first()
    
    if not credential:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    db.delete(credential)
    db.commit()
    
    return None
