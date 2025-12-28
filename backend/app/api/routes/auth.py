"""Authentication API routes for signup, login, and token management."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from ...database import get_db
from ...schemas.auth import (
    UserSignup, UserLogin, TokenResponse, RefreshTokenRequest, ChangePassword
)
from ...services.auth_service import AuthService
from ...utils.dependencies import get_current_user_id

router = APIRouter()


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    signup_data: UserSignup,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user.
    
    Creates a new user account and returns an access token.
    The password is securely hashed before storage.
    
    **Request Body:**
    - email: User's email address (must be unique)
    - password: User's password (min 8 characters)
    - first_name: (optional) User's first name
    - last_name: (optional) User's last name
    
    **Response:**
    - access_token: JWT access token for authentication
    - token_type: Type of token (always "bearer")
    - user: User information object
    """
    try:
        result = await AuthService.signup(db, signup_data)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate a user.
    
    Validates user credentials and returns an access token.
    
    **Request Body:**
    - email: User's email address
    - password: User's password
    
    **Response:**
    - access_token: JWT access token for authentication
    - token_type: Type of token (always "bearer")
    - user: User information object
    """
    try:
        result = await AuthService.login(db, login_data)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh an access token.
    
    Uses a refresh token to generate a new access token.
    This allows users to stay authenticated without re-entering credentials.
    
    **Request Body:**
    - refresh_token: The refresh token received during login/signup
    
    **Response:**
    - access_token: New JWT access token
    - token_type: Type of token (always "bearer")
    - user: User information object
    """
    try:
        result = await AuthService.refresh_token(db, refresh_data.refresh_token)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Change user password.
    
    Allows an authenticated user to change their password.
    Requires the current password for verification.
    
    **Request Body:**
    - old_password: Current password
    - new_password: New password (min 8 characters)
    
    **Response:**
    - message: Success message
    """
    try:
        await AuthService.change_password(
            db, 
            user_id, 
            password_data.old_password, 
            password_data.new_password
        )
        return {"message": "Password changed successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/logout")
async def logout(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Logout a user.
    
    Invalidates the user's refresh token.
    The access token will expire naturally.
    
    **Response:**
    - message: Success message
    """
    from ...models.user import User
    from sqlalchemy import select
    
    # Find user and remove refresh token
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user and user.user_metadata:
        user.user_metadata.pop("refresh_token", None)
        await db.commit()
    
    return {"message": "Logged out successfully"}
