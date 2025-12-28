"""Development authentication utilities for testing without Clerk."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from uuid import uuid4
import jwt
from datetime import datetime, timedelta
from ..config import settings

security = HTTPBearer(auto_error=False)


def create_mock_jwt_token(
    user_id: Optional[str] = None,
    email: str = "test@example.com",
    expires_hours: int = 24
) -> str:
    """
    Create a mock JWT token for testing purposes.
    
    This creates a token that mimics Clerk's JWT structure for development testing.
    
    Args:
        user_id: Custom user ID (generates UUID if not provided)
        email: User email
        expires_hours: Token expiration time in hours
        
    Returns:
        Mock JWT token string
    """
    if not user_id:
        user_id = str(uuid4())
    
    # Create payload similar to Clerk's JWT
    payload = {
        "sub": user_id,
        "email": email,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=expires_hours),
        "aud": "authenticated",
        "iss": "https://clerk.todo-strands-agent.com"
    }
    
    # For development, we'll use a simple HS256 token
    # In production, Clerk uses RS256 with their public key
    secret = "dev-secret-key-for-testing-only"
    token = jwt.encode(payload, secret, algorithm="HS256")
    
    return token


def decode_mock_token(token: str) -> dict:
    """
    Decode a mock JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded payload dictionary
        
    Raises:
        HTTPException: If token is invalid
    """
    try:
        secret = "dev-secret-key-for-testing-only"
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )


async def get_dev_user_id(
    authorization: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    Development dependency to get user ID from mock token.
    
    This is a simplified version for testing without actual Clerk authentication.
    
    Args:
        authorization: Optional HTTP authorization credentials
        
    Returns:
        User ID string
    """
    if authorization is None:
        # For development, allow requests without auth and return a test user ID
        return "test-user-dev-123"
    
    token = authorization.credentials
    payload = decode_mock_token(token)
    user_id = payload.get("sub")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user ID"
        )
    
    return user_id


async def get_dev_user_email(
    authorization: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    Development dependency to get user email from mock token.
    
    Args:
        authorization: Optional HTTP authorization credentials
        
    Returns:
        User email string
    """
    if authorization is None:
        # For development, allow requests without auth and return a test email
        return "test@example.com"
    
    token = authorization.credentials
    payload = decode_mock_token(token)
    email = payload.get("email", "test@example.com")
    
    return email


# Generate sample tokens for testing
SAMPLE_TOKENS = {
    "user1": create_mock_jwt_token(
        user_id="test-user-001",
        email="user1@example.com"
    ),
    "user2": create_mock_jwt_token(
        user_id="test-user-002",
        email="user2@example.com"
    ),
    "admin": create_mock_jwt_token(
        user_id="test-admin-001",
        email="admin@example.com"
    )
}


def get_sample_token(user_type: str = "user1") -> str:
    """
    Get a sample JWT token for testing.
    
    Args:
        user_type: Type of user (user1, user2, admin)
        
    Returns:
        Sample JWT token string
    """
    return SAMPLE_TOKENS.get(user_type, SAMPLE_TOKENS["user1"])
