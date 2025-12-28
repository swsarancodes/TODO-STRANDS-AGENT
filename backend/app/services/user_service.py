"""User management service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from datetime import datetime
from uuid import UUID
from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate, UserStats
from ..models.todo import Todo, TodoStatus


class UserService:
    """Service for user management operations."""
    
    @staticmethod
    async def get_or_create_user(
        db: AsyncSession,
        clerk_user_id: str,
        email: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        image_url: Optional[str] = None
    ) -> User:
        """
        Get existing user or create new one from Clerk data.
        
        Args:
            db: Database session
            clerk_user_id: Clerk user ID
            email: User email
            first_name: User's first name
            last_name: User's last name
            image_url: User's profile image URL
            
        Returns:
            User instance
        """
        # Try to find existing user by email first (for JWT auth)
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if user:
            # User exists, update last sync time and return
            user.last_sync_at = datetime.utcnow()
            # Only update fields if they're different
            if first_name and user.first_name != first_name:
                user.first_name = first_name
            if last_name and user.last_name != last_name:
                user.last_name = last_name
            if image_url and user.image_url != image_url:
                user.image_url = image_url
            await db.commit()
            await db.refresh(user)
            return user
        
        # Create new user
        user = User(
            clerk_user_id=clerk_user_id,
            email=email,
            first_name=first_name,
            last_name=last_name,
            image_url=image_url,
            last_sync_at=datetime.utcnow()
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def get_user_by_clerk_id(db: AsyncSession, clerk_user_id: str) -> Optional[User]:
        """
        Retrieve user by Clerk user ID.
        
        Args:
            db: Database session
            clerk_user_id: Clerk user ID
            
        Returns:
            User instance or None
        """
        result = await db.execute(
            select(User).where(User.clerk_user_id == clerk_user_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: UUID) -> Optional[User]:
        """
        Retrieve user by internal ID.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            User instance or None
        """
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def update_user(db: AsyncSession, user_id: UUID, update_data: UserUpdate) -> Optional[User]:
        """
        Update user profile.
        
        Args:
            db: Database session
            user_id: Internal user ID
            update_data: Data to update
            
        Returns:
            Updated User instance or None
        """
        user = await UserService.get_user_by_id(db, user_id)
        if not user:
            return None
        
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def get_user_stats(db: AsyncSession, user_id: UUID) -> UserStats:
        """
        Get user's todo statistics.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            User statistics
        """
        result = await db.execute(
            select(Todo).where(Todo.user_id == user_id)
        )
        todos = result.scalars().all()
        
        total_todos = len(todos)
        completed_todos = sum(1 for todo in todos if todo.status == TodoStatus.COMPLETED)
        pending_todos = sum(1 for todo in todos if todo.status == TodoStatus.PENDING)
        in_progress_todos = sum(1 for todo in todos if todo.status == TodoStatus.IN_PROGRESS)
        
        # Calculate overdue todos - use timezone-aware datetime
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        overdue_todos = sum(
            1 for todo in todos
            if todo.due_date and todo.due_date < now and todo.status != TodoStatus.COMPLETED
        )
        
        completion_rate = (completed_todos / total_todos * 100) if total_todos > 0 else 0.0
        
        return UserStats(
            total_todos=total_todos,
            completed_todos=completed_todos,
            pending_todos=pending_todos,
            in_progress_todos=in_progress_todos,
            overdue_todos=overdue_todos,
            completion_rate=round(completion_rate, 2)
        )
