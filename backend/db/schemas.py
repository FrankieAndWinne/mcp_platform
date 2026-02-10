from sqlalchemy import Column, String, DateTime, JSON, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.db.database import Base
import uuid


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    mcps = relationship("MCP", back_populates="user", cascade="all, delete-orphan")


class MCP(Base):
    """MCP (Model Context Protocol) server model"""
    __tablename__ = "mcps"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    slug = Column(String, nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    definition = Column(JSON)  # MCPDefinition as JSON
    status = Column(String, default="draft")  # draft, active, paused
    endpoint = Column(String, nullable=True)  # Generated endpoint URL
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="mcps")
    credentials = relationship("APICredential", back_populates="mcp", cascade="all, delete-orphan")
    
    __table_args__ = (UniqueConstraint("user_id", "slug", name="uq_user_slug"),)


class APICredential(Base):
    """API Credential model for storing encrypted API keys"""
    __tablename__ = "api_credentials"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    mcp_id = Column(String, ForeignKey("mcps.id"), nullable=False)
    name = Column(String, nullable=False)
    value = Column(String, nullable=False)  # Encrypted value
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    mcp = relationship("MCP", back_populates="credentials")
