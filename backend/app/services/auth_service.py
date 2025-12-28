"""Authentication service for user signup, login, and token management."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import Optional
import jwt
import bcrypt

from ..models.user import User
from ..schemas.auth import UserSignup, UserLogin, TokenResponse, UserAuthResponse
from ..config import settings


class AuthService:
    """Service for authentication operations."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        # Convert password to bytes and hash
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        # Return as string
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password."""
        # Convert to bytes
        password_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        # Verify
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        })
        
        # Use dev secret for development mode
        secret = "dev-secret-key-for-testing-only"
        
        encoded_jwt = jwt.encode(to_encode, secret, algorithm="HS256")
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        
        expire = datetime.utcnow() + timedelta(days=7)
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh"
        })
        
        secret = "dev-secret-key-for-testing-only"
        
        encoded_jwt = jwt.encode(to_encode, secret, algorithm="HS256")
        return encoded_jwt
    
    @staticmethod
    def decode_token(token: str) -> dict:
        """Decode and verify a JWT token."""
        secret = "dev-secret-key-for-testing-only"
        
        try:
            payload = jwt.decode(token, secret, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError as e:
            raise ValueError(f"Invalid token: {str(e)}")
    
    @staticmethod
    async def signup(
        db: AsyncSession,
        signup_data: UserSignup
    ) -> TokenResponse:
        """
        Register a new user and return access token.
        
        Args:
            db: Database session
            signup_data: User signup data
            
        Returns:
            TokenResponse with access token and user info
            
        Raises:
            ValueError: If user already exists
        """
        # Check if user already exists
        result = await db.execute(
            select(User).where(User.email == signup_data.email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Create new user
        hashed_password = AuthService.hash_password(signup_data.password)
        
        new_user = User(
            clerk_user_id=signup_data.email,  # Use email as clerk_user_id for dev mode
            email=signup_data.email,
            first_name=signup_data.first_name,
            last_name=signup_data.last_name,
            # Store hashed password in user_metadata for dev mode
            user_metadata={"password": hashed_password}
        )
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        # Create tokens
        token_data = {
            "sub": str(new_user.id),
            "email": new_user.email,
            "clerk_user_id": new_user.clerk_user_id
        }
        
        access_token = AuthService.create_access_token(token_data)
        refresh_token = AuthService.create_refresh_token(token_data)
        
        # Store refresh token in user_metadata
        if not new_user.user_metadata:
            new_user.user_metadata = {}
        new_user.user_metadata["refresh_token"] = refresh_token
        await db.commit()
        
        # Build response
        user_response = UserAuthResponse(
            id=str(new_user.id),
            email=new_user.email,
            first_name=new_user.first_name,
            last_name=new_user.last_name,
            created_at=new_user.created_at
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user_response
        )
    
    @staticmethod
    async def login(
        db: AsyncSession,
        login_data: UserLogin
    ) -> TokenResponse:
        """
        Authenticate a user and return access token.
        
        Args:
            db: Database session
            login_data: User login data
            
        Returns:
            TokenResponse with access token and user info
            
        Raises:
            ValueError: If credentials are invalid
        """
        # Find user by email
        result = await db.execute(
            select(User).where(User.email == login_data.email)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("Invalid email or password")
        
        # Verify password
        hashed_password = user.user_metadata.get("password") if user.user_metadata else None
        
        if not hashed_password:
            raise ValueError("Invalid email or password")
        
        if not AuthService.verify_password(login_data.password, hashed_password):
            raise ValueError("Invalid email or password")
        
        # Create tokens
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "clerk_user_id": user.clerk_user_id
        }
        
        access_token = AuthService.create_access_token(token_data)
        refresh_token = AuthService.create_refresh_token(token_data)
        
        # Store refresh token in user_metadata
        if not user.user_metadata:
            user.user_metadata = {}
        user.user_metadata["refresh_token"] = refresh_token
        await db.commit()
        
        # Build response
        user_response = UserAuthResponse(
            id=str(user.id),
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            created_at=user.created_at
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user_response
        )
    
    @staticmethod
    async def refresh_token(
        db: AsyncSession,
        refresh_token: str
    ) -> TokenResponse:
        """
        Refresh an access token using a refresh token.
        
        Args:
            db: Database session
            refresh_token: Refresh token
            
        Returns:
            TokenResponse with new access token and user info
            
        Raises:
            ValueError: If refresh token is invalid
        """
        # Decode refresh token
        try:
            payload = AuthService.decode_token(refresh_token)
        except ValueError as e:
            raise ValueError(f"Invalid refresh token: {str(e)}")
        
        # Verify token type
        if payload.get("type") != "refresh":
            raise ValueError("Invalid token type")
        
        # Get user ID from token
        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Invalid token: missing user ID")
        
        # Find user
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("User not found")
        
        # Verify refresh token matches stored one
        stored_refresh_token = user.user_metadata.get("refresh_token") if user.user_metadata else None
        
        if stored_refresh_token != refresh_token:
            raise ValueError("Invalid refresh token")
        
        # Create new access token
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "clerk_user_id": user.clerk_user_id
        }
        
        access_token = AuthService.create_access_token(token_data)
        
        # Build response
        user_response = UserAuthResponse(
            id=str(user.id),
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            created_at=user.created_at
        )
        
        return TokenResponse(
            access_token=access_token,
            user=user_response
        )
    
    @staticmethod
    async def change_password(
        db: AsyncSession,
        user_id: str,
        old_password: str,
        new_password: str
    ) -> bool:
        """
        Change user password.
        
        Args:
            db: Database session
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            True if password changed successfully
            
        Raises:
            ValueError: If old password is incorrect
        """
        # Find user
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("User not found")
        
        # Verify old password
        hashed_password = user.user_metadata.get("password") if user.user_metadata else None
        
        if not hashed_password:
            raise ValueError("Password not set for user")
        
        if not AuthService.verify_password(old_password, hashed_password):
            raise ValueError("Current password is incorrect")
        
        # Hash and store new password
        new_hashed_password = AuthService.hash_password(new_password)
        
        if not user.user_metadata:
            user.user_metadata = {}
        user.user_metadata["password"] = new_hashed_password
        
        await db.commit()
        
        return True
