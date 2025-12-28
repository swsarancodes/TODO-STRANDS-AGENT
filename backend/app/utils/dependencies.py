"""FastAPI dependencies for authentication and authorization."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from uuid import UUID
import jwt
from jwt import PyJWTError
from ..config import settings

# Import dev auth utilities
if settings.DEV_MODE:
    from .dev_auth import get_dev_user_id as _get_dev_user_id
    from .dev_auth import get_dev_user_email as _get_dev_user_email

security = HTTPBearer()


async def verify_token(authorization: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Verify Clerk JWT token and extract user information.
    
    Args:
        authorization: HTTP authorization credentials containing the JWT token
        
    Returns:
        Decoded JWT payload containing user information
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    token = authorization.credentials
    
    try:
        # Decode JWT token using Clerk's JWT verification key
        payload = jwt.decode(
            token,
            settings.CLERK_JWT_VERIFICATION_KEY,
            algorithms=["RS256"],
            audience=["authenticated"],
            issuer=["https://clerk.todo-strands-agent.com"]
        )
        
        # Extract user ID from token
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID"
            )
        
        return payload
        
    except PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )


async def get_current_user_id(
    authorization: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    Extract current user's Clerk user ID from verified JWT token.
    
    In development mode, uses mock authentication.
    
    Args:
        authorization: HTTP authorization credentials (optional in dev mode)
        
    Returns:
        Clerk user ID string
    """
    if settings.DEV_MODE:
        return await _get_dev_user_id(authorization)
    
    token = authorization.credentials
    try:
        payload = jwt.decode(
            token,
            settings.CLERK_JWT_VERIFICATION_KEY,
            algorithms=["RS256"],
            audience=["authenticated"],
            issuer=["https://clerk.todo-strands-agent.com"]
        )
        return payload.get("sub")
    except PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )


async def get_current_user_email(
    authorization: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    Extract current user's email from verified JWT token.
    
    In development mode, uses mock authentication.
    
    Args:
        authorization: HTTP authorization credentials (optional in dev mode)
        
    Returns:
        User email string
    """
    if settings.DEV_MODE:
        return await _get_dev_user_email(authorization)
    
    token = authorization.credentials
    try:
        payload = jwt.decode(
            token,
            settings.CLERK_JWT_VERIFICATION_KEY,
            algorithms=["RS256"],
            audience=["authenticated"],
            issuer=["https://clerk.todo-strands-agent.com"]
        )
        return payload.get("email")
    except PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )
