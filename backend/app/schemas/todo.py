"""Pydantic schemas for Todo model."""
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from ..models.todo import TodoStatus, TodoPriority


class TodoBase(BaseModel):
    """Base todo schema with common fields."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: TodoPriority = TodoPriority.MEDIUM
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None


class TodoCreate(TodoBase):
    """Schema for creating a todo (user_id comes from auth)."""
    status: TodoStatus = TodoStatus.PENDING


class TodoUpdate(BaseModel):
    """Schema for updating a todo."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[TodoStatus] = None
    priority: Optional[TodoPriority] = None
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None


class TodoResponse(TodoBase):
    """Schema for API responses with full todo info."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: UUID
    status: TodoStatus
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    created_by_agent: bool = False
    agent_metadata: Optional[List[str]] = None


class TodoFilters(BaseModel):
    """Schema for filtering todos."""
    status: Optional[TodoStatus] = None
    priority: Optional[TodoPriority] = None
    tags: Optional[List[str]] = None
    due_date_from: Optional[datetime] = None
    due_date_to: Optional[datetime] = None
    search: Optional[str] = None


class TodoList(BaseModel):
    """Schema for paginated todo list."""
    items: List[TodoResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BulkOperation(BaseModel):
    """Schema for bulk operations."""
    action: str = Field(..., description="Action: mark_complete, mark_pending, delete, update_priority")
    todo_ids: List[UUID]
    priority: Optional[TodoPriority] = None


class BulkOperationResult(BaseModel):
    """Schema for bulk operation results."""
    action: str
    success_count: int
    failed_count: int
    errors: List[str] = []
