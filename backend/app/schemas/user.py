"""Pydantic schemas for User model."""
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional
from uuid import UUID


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    image_url: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating/syncing a user."""
    clerk_user_id: str


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    image_url: Optional[str] = None
    user_metadata: Optional[dict] = None


class UserResponse(UserBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    clerk_user_id: str
    created_at: datetime
    updated_at: datetime
    last_sync_at: Optional[datetime] = None
    user_metadata: Optional[dict] = None


class UserStats(BaseModel):
    """Schema for user statistics."""
    total_todos: int
    completed_todos: int
    pending_todos: int
    in_progress_todos: int
    overdue_todos: int
    completion_rate: float
