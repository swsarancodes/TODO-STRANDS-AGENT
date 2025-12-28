"""Todo management API routes."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID
from ...database import get_db
from ...schemas.todo import (
    TodoCreate, TodoUpdate, TodoResponse, TodoFilters,
    TodoList, BulkOperation, BulkOperationResult
)
from ...services.todo_service import TodoService
from ...utils.dependencies import get_current_user_id
from ...services.user_service import UserService

router = APIRouter()


@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_data: TodoCreate,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Create a new todo for the authenticated user.
    """
    # Get or create user
    user = await UserService.get_or_create_user(
        db=db,
        clerk_user_id=clerk_user_id,
        email=""  # Email will be available from JWT in production
    )
    
    todo = await TodoService.create_todo(db, user.id, todo_data)
    return todo


@router.get("", response_model=TodoList)
async def list_todos(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)"),
    due_date_from: Optional[str] = Query(None, description="Filter by due date from"),
    due_date_to: Optional[str] = Query(None, description="Filter by due date to"),
    search: Optional[str] = Query(None, description="Search in title/description"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    List user's todos with filtering and pagination.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build filters
    filters = TodoFilters(
        status=status,
        priority=priority,
        tags=tags.split(",") if tags else None,
        due_date_from=due_date_from,
        due_date_to=due_date_to,
        search=search
    )
    
    todos, total = await TodoService.list_todos(
        db, user.id, filters, page, page_size, sort_by, sort_order
    )
    
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    
    return TodoList(
        items=todos,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(
    todo_id: UUID,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Get a single todo by ID.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    todo = await TodoService.get_todo(db, user.id, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    
    return todo


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: UUID,
    update_data: TodoUpdate,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Update a todo.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    todo = await TodoService.update_todo(db, user.id, todo_id, update_data)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: UUID,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Delete a todo.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    success = await TodoService.delete_todo(db, user.id, todo_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    
    return None


@router.post("/bulk", response_model=BulkOperationResult)
async def bulk_operations(
    operation: BulkOperation,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Perform bulk operations on multiple todos.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    result = await TodoService.bulk_operations(db, user.id, operation)
    return result


@router.get("/search", response_model=list[TodoResponse])
async def search_todos(
    query: str = Query(..., min_length=1, description="Search query"),
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Full-text search in user's todos.
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    todos = await TodoService.search_todos(db, user.id, query)
    return todos
