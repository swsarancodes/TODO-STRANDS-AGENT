"""User management API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID
from ...database import get_db
from ...schemas.user import UserResponse, UserUpdate, UserStats
from ...services.user_service import UserService
from ...utils.dependencies import get_current_user_id, get_current_user_email

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id),
    email: str = Depends(get_current_user_email)
):
    """
    Get current user profile.
    
    Retrieves or creates user profile based on Clerk authentication.
    """
    user = await UserService.get_or_create_user(
        db=db,
        clerk_user_id=clerk_user_id,
        email=email
    )
    return user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Update current user profile.
    """
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    updated_user = await UserService.update_user(db, user.id, update_data)
    return updated_user


@router.get("/me/stats", response_model=UserStats)
async def get_user_statistics(
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Get current user's todo statistics.
    """
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    stats = await UserService.get_user_stats(db, user.id)
    return stats
