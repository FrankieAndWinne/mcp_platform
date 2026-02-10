from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from backend.api import auth, mcps, generate, mcp_runtime, templates
from backend.db.database import init_db
from backend.core.config import settings
from backend.core.middleware import logging_middleware, error_handling_middleware
import uvicorn
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create FastAPI app
app = FastAPI(
    title="MCP Platform API",
    description="Low-code platform for creating and hosting MCP servers",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middlewares
app.middleware("http")(logging_middleware)
app.middleware("http")(error_handling_middleware)

# Initialize database
@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()
    print("Database initialized")
    print(f"Platform running at: {settings.platform_base_url}")

# Include routers
app.include_router(auth.router)
app.include_router(mcps.router)
app.include_router(generate.router)
app.include_router(mcp_runtime.router)
app.include_router(templates.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "MCP Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=True
    )
