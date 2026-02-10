from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Callable
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Simple in-memory rate limiting (for POC)
rate_limit_store = {}


def rate_limit_middleware(max_requests: int = 100, window_seconds: int = 60):
    """Simple rate limiting middleware"""
    
    async def middleware(request: Request, call_next: Callable):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Get current time
        current_time = time.time()
        
        # Initialize or clean up rate limit data
        if client_ip not in rate_limit_store:
            rate_limit_store[client_ip] = []
        
        # Remove old requests outside the window
        rate_limit_store[client_ip] = [
            req_time for req_time in rate_limit_store[client_ip]
            if current_time - req_time < window_seconds
        ]
        
        # Check if rate limit exceeded
        if len(rate_limit_store[client_ip]) >= max_requests:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )
        
        # Add current request
        rate_limit_store[client_ip].append(current_time)
        
        # Process request
        response = await call_next(request)
        return response
    
    return middleware


async def logging_middleware(request: Request, call_next: Callable):
    """Log all requests"""
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        
        # Log response
        process_time = time.time() - start_time
        logger.info(f"Response: {response.status_code} - {process_time:.2f}s")
        
        return response
    
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise


async def error_handling_middleware(request: Request, call_next: Callable):
    """Global error handling"""
    try:
        return await call_next(request)
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log and return generic error
        logger.error(f"Unhandled error: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"}
        )
