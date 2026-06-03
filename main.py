"""
Production-Ready FastAPI Microservice for URL Resolution Engine
Token-Gated Storage Platform - Internal URL Resolution Service
"""

import re
import logging
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager

import httpx
import redis.asyncio as aioredis
from fastapi import FastAPI, HTTPException, Security, Request, status
from fastapi.security import APIKeyHeader
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION CONSTANTS
# ============================================================================
INTERNAL_GATEWAY_URL = "https://terabox.com"
FIXED_APP_ID = "250528"
SURL_PATTERN = re.compile(r'[?&]surl=([^&]+)')
CACHE_TTL_SECONDS = 3600
RATE_LIMIT = "10/minute"

# Global instances
redis_client: Optional[aioredis.Redis] = None
http_client: Optional[httpx.AsyncClient] = None

# ============================================================================
# PYDANTIC MODELS
# ============================================================================
class ResolveRequest(BaseModel):
    """Request model for URL resolution"""
    url: str = Field(..., description="Source URL containing 'surl' parameter")
    ndus_token: Optional[str] = Field(None, description="Authentication token (ndus cookie)")
    
    @validator('url')
    def validate_url(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("URL cannot be empty")
        return v.strip()


class ResolveResponse(BaseModel):
    """Response model for successful resolution"""
    success: bool = Field(True, description="Operation success status")
    direct_link: str = Field(..., description="Resolved direct download link")
    cached: bool = Field(False, description="Whether result was served from cache")
    source_url: str = Field(..., description="Original source URL")


class ErrorResponse(BaseModel):
    """Standardized error response model"""
    success: bool = Field(False, description="Operation success status")
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Internal error code")
    trace_id: Optional[str] = Field(None, description="Request trace identifier")


# ============================================================================
# SECURITY LAYER - API KEY AUTHENTICATION
# ============================================================================
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# In production, load from environment variables or secret manager
VALID_API_KEYS = {
    "sk_prod_example_key_replace_in_production",
    "sk_test_another_valid_key_replace_in_production"
}


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    API Key authentication dependency
    Validates X-API-Key header against allowed keys
    """
    if api_key is None:
        logger.warning("Request rejected: Missing API key")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing API Key. Provide valid X-API-Key header."
        )
    
    if api_key not in VALID_API_KEYS:
        logger.warning(f"Request rejected: Invalid API key attempted")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key. Access denied."
        )
    
    return api_key


# ============================================================================
# RATE LIMITING LAYER
# ============================================================================
limiter = Limiter(key_func=get_remote_address)


# ============================================================================
# CORE RESOLUTION LAYER
# ============================================================================
def extract_surl_parameter(url: str) -> Optional[str]:
    """
    Extract 'surl' parameter from URL using compiled regex
    
    Args:
        url: Source URL string containing surl parameter
        
    Returns:
        Extracted surl value or None if not found
    """
    match = SURL_PATTERN.search(url)
    if match:
        return match.group(1)
    return None


async def resolve_direct_link(
    source_url: str,
    ndus_token: Optional[str] = None
) -> str:
    """
    Core resolution engine - Extracts surl and resolves to direct link
    
    Args:
        source_url: Original URL containing surl parameter
        ndus_token: Optional authentication token (ndus cookie)
        
    Returns:
        Direct download link (dlink)
        
    Raises:
        HTTPException: On extraction failure, network errors, or invalid responses
    """
    try:
        # Step 1: Extract surl parameter
        surl_value = extract_surl_parameter(source_url)
        if not surl_value:
            logger.error(f"Failed to extract surl from URL: {source_url}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to extract 'surl' parameter from provided URL"
            )
        
        logger.info(f"Extracted surl parameter: {surl_value}")
        
        # Step 2: Construct internal gateway request
        gateway_url = f"{INTERNAL_GATEWAY_URL}/share/list"
        params = {
            "surl": surl_value,
            "root": "1",
            "app_id": FIXED_APP_ID
        }
        
        # Step 3: Prepare headers with authentication
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://terabox.com/",
            "Origin": "https://terabox.com"
        }
        
        cookies = {}
        if ndus_token:
            cookies["ndus"] = ndus_token
            logger.info("Authentication token (ndus) included in request")
        
        # Step 4: Execute HTTP request to internal gateway
        logger.info(f"Requesting gateway: {gateway_url} with params: {params}")
        response = await http_client.get(
            gateway_url,
            params=params,
            headers=headers,
            cookies=cookies,
            timeout=30.0,
            follow_redirects=True
        )
        
        response.raise_for_status()
        
        # Step 5: Parse and validate JSON response
        try:
            response_data: Dict[str, Any] = response.json()
        except Exception as e:
            logger.error(f"Failed to parse JSON response: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid JSON response from internal gateway"
            )
        
        # Step 6: Validate business logic (errno == 0)
        errno = response_data.get("errno")
        if errno != 0:
            error_msg = response_data.get("errmsg", "Unknown error")
            logger.error(f"Gateway returned error: errno={errno}, errmsg={error_msg}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gateway error: {error_msg} (errno: {errno})"
            )
        
        # Step 7: Extract dlink from nested structure
        list_data = response_data.get("list")
        if not list_data or not isinstance(list_data, list) or len(list_data) == 0:
            logger.error("Response missing 'list' array or empty")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid response structure: missing or empty 'list' array"
            )
        
        primary_dict = list_data[0]
        if not isinstance(primary_dict, dict):
            logger.error("First element in 'list' is not a dictionary")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid response structure: malformed list element"
            )
        
        dlink = primary_dict.get("dlink")
        if not dlink or not isinstance(dlink, str):
            logger.error("Missing or invalid 'dlink' in response")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Direct link not found in gateway response"
            )
        
        logger.info(f"Successfully resolved direct link: {dlink[:50]}...")
        return dlink
        
    except HTTPException:
        raise
    except httpx.TimeoutException as e:
        logger.error(f"Gateway request timeout: {e}")
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Internal gateway request timeout"
        )
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error from gateway: {e.response.status_code}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Gateway returned HTTP {e.response.status_code}"
        )
    except Exception as e:
        logger.exception(f"Unexpected error in resolution layer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal resolution error"
        )


# ============================================================================
# PERFORMANCE LAYER - REDIS CACHING
# ============================================================================
async def get_cached_link(cache_key: str) -> Optional[str]:
    """
    Retrieve cached direct link from Redis
    
    Args:
        cache_key: Unique cache key (source URL)
        
    Returns:
        Cached direct link or None if cache miss
    """
    try:
        if redis_client is None:
            logger.warning("Redis client not initialized, skipping cache lookup")
            return None
        
        cached_value = await redis_client.get(cache_key)
        if cached_value:
            logger.info(f"Cache HIT for key: {cache_key[:50]}...")
            return cached_value.decode('utf-8') if isinstance(cached_value, bytes) else cached_value
        
        logger.info(f"Cache MISS for key: {cache_key[:50]}...")
        return None
        
    except Exception as e:
        logger.error(f"Redis cache lookup error: {e}")
        return None


async def set_cached_link(cache_key: str, direct_link: str) -> bool:
    """
    Store direct link in Redis cache with TTL
    
    Args:
        cache_key: Unique cache key (source URL)
        direct_link: Resolved direct link to cache
        
    Returns:
        True if successfully cached, False otherwise
    """
    try:
        if redis_client is None:
            logger.warning("Redis client not initialized, skipping cache write")
            return False
        
        await redis_client.setex(
            name=cache_key,
            time=CACHE_TTL_SECONDS,
            value=direct_link
        )
        logger.info(f"Cached direct link with TTL={CACHE_TTL_SECONDS}s")
        return True
        
    except Exception as e:
        logger.error(f"Redis cache write error: {e}")
        return False


# ============================================================================
# LIFECYCLE MANAGEMENT
# ============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle manager for resource initialization and cleanup
    """
    global redis_client, http_client
    
    # Startup: Initialize connections
    logger.info("Initializing application resources...")
    
    try:
        # Initialize Redis connection pool
        redis_client = aioredis.from_url(
            "redis://localhost:6379/0",
            encoding="utf-8",
            decode_responses=True,
            max_connections=50,
            socket_connect_timeout=5,
            socket_keepalive=True
        )
        await redis_client.ping()
        logger.info("Redis connection pool initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Redis: {e}")
        logger.warning("Application will continue without caching")
        redis_client = None
    
    # Initialize HTTP client with connection pooling
    http_client = httpx.AsyncClient(
        limits=httpx.Limits(
            max_connections=100,
            max_keepalive_connections=20
        ),
        timeout=httpx.Timeout(30.0),
        http2=True
    )
    logger.info("HTTP client initialized with connection pooling")
    
    yield
    
    # Shutdown: Cleanup resources
    logger.info("Shutting down application resources...")
    
    if http_client:
        await http_client.aclose()
        logger.info("HTTP client closed")
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================
app = FastAPI(
    title="URL Resolution Engine",
    description="Production-ready microservice for token-gated storage platform URL resolution",
    version="1.0.0",
    lifespan=lifespan
)

# Register rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ============================================================================
# API ENDPOINTS
# ============================================================================
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "URL Resolution Engine",
        "status": "operational",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check with dependency status"""
    redis_status = "connected"
    try:
        if redis_client:
            await redis_client.ping()
        else:
            redis_status = "disabled"
    except Exception:
        redis_status = "disconnected"
    
    return {
        "status": "healthy",
        "redis": redis_status,
        "http_client": "initialized" if http_client else "uninitialized"
    }


@app.post(
    "/api/v1/resolve",
    response_model=ResolveResponse,
    responses={
        200: {"description": "Successfully resolved direct link"},
        400: {"description": "Invalid request parameters"},
        403: {"description": "Missing or invalid API key"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Internal server error"},
        502: {"description": "Gateway error"},
        504: {"description": "Gateway timeout"}
    },
    tags=["Resolution"]
)
@limiter.limit(RATE_LIMIT)
async def resolve_url(
    request: Request,
    resolve_request: ResolveRequest,
    api_key: str = Security(verify_api_key)
):
    """
    Resolve internal URL to direct download link
    
    **Security**: Requires valid X-API-Key header
    **Rate Limit**: 10 requests per minute per IP
    **Cache**: Results cached for 3600 seconds
    
    Args:
        resolve_request: Request payload containing source URL and optional auth token
        
    Returns:
        ResolveResponse with direct link and metadata
    """
    source_url = resolve_request.url
    ndus_token = resolve_request.ndus_token
    
    logger.info(f"Resolve request received for URL: {source_url[:100]}...")
    
    try:
        # Step 1: Check cache
        cache_key = f"resolve:{source_url}"
        cached_link = await get_cached_link(cache_key)
        
        if cached_link:
            logger.info("Returning cached result")
            return ResolveResponse(
                success=True,
                direct_link=cached_link,
                cached=True,
                source_url=source_url
            )
        
        # Step 2: Execute live resolution
        direct_link = await resolve_direct_link(source_url, ndus_token)
        
        # Step 3: Cache the result asynchronously
        await set_cached_link(cache_key, direct_link)
        
        # Step 4: Return successful response
        return ResolveResponse(
            success=True,
            direct_link=direct_link,
            cached=False,
            source_url=source_url
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unhandled error in resolve endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during URL resolution"
        )


# ============================================================================
# ERROR HANDLERS
# ============================================================================
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Standardized HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "trace_id": request.headers.get("X-Request-ID")
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors"""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "trace_id": request.headers.get("X-Request-ID")
        }
    )


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=1,
        log_level="info",
        access_log=True
    )
