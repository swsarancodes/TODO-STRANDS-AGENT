"""Todo management service with multi-tenant support."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from typing import List, Optional
from datetime import datetime
from uuid import UUID
from ..models.todo import Todo, TodoStatus, TodoPriority
from ..schemas.todo import TodoCreate, TodoUpdate, TodoFilters, BulkOperation, BulkOperationResult


class TodoService:
    """Service for todo CRUD operations with user isolation."""
    
    @staticmethod
    async def create_todo(db: AsyncSession, user_id: UUID, todo_data: TodoCreate) -> Todo:
        """
        Create new todo for a user.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_data: Todo creation data
            
        Returns:
            Created Todo instance
        """
        todo = Todo(
            user_id=user_id,
            title=todo_data.title,
            description=todo_data.description,
            status=todo_data.status,
            priority=todo_data.priority,
            due_date=todo_data.due_date,
            tags=todo_data.tags
        )
        db.add(todo)
        await db.commit()
        await db.refresh(todo)
        return todo
    
    @staticmethod
    async def get_todo(db: AsyncSession, user_id: UUID, todo_id: UUID) -> Optional[Todo]:
        """
        Retrieve a single todo with ownership check.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_id: Todo ID
            
        Returns:
            Todo instance or None
        """
        result = await db.execute(
            select(Todo).where(
                and_(
                    Todo.id == todo_id,
                    Todo.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_todos(
        db: AsyncSession,
        user_id: UUID,
        filters: Optional[TodoFilters] = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> tuple[List[Todo], int]:
        """
        List user's todos with filtering and pagination.
        
        Args:
            db: Database session
            user_id: Internal user ID
            filters: Optional filters
            page: Page number
            page_size: Items per page
            sort_by: Field to sort by
            sort_order: Sort order (asc/desc)
            
        Returns:
            Tuple of (todos list, total count)
        """
        # Build base query
        query = select(Todo).where(Todo.user_id == user_id)
        count_query = select(func.count()).select_from(Todo).where(Todo.user_id == user_id)
        
        # Apply filters
        if filters:
            conditions = []
            
            if filters.status:
                conditions.append(Todo.status == filters.status)
            
            if filters.priority:
                conditions.append(Todo.priority == filters.priority)
            
            if filters.tags:
                conditions.append(Todo.tags.overlap(filters.tags))
            
            if filters.due_date_from:
                conditions.append(Todo.due_date >= filters.due_date_from)
            
            if filters.due_date_to:
                conditions.append(Todo.due_date <= filters.due_date_to)
            
            if filters.search:
                search_term = f"%{filters.search}%"
                conditions.append(
                    or_(
                        Todo.title.ilike(search_term),
                        Todo.description.ilike(search_term)
                    )
                )
            
            if conditions:
                query = query.where(and_(*conditions))
                count_query = count_query.where(and_(*conditions))
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply sorting
        sort_column = getattr(Todo, sort_by, Todo.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # Execute query
        result = await db.execute(query)
        todos = result.scalars().all()
        
        return list(todos), total
    
    @staticmethod
    async def update_todo(
        db: AsyncSession,
        user_id: UUID,
        todo_id: UUID,
        update_data: TodoUpdate
    ) -> Optional[Todo]:
        """
        Update todo with ownership check.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_id: Todo ID
            update_data: Data to update
            
        Returns:
            Updated Todo instance or None
        """
        todo = await TodoService.get_todo(db, user_id, todo_id)
        if not todo:
            return None
        
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(todo, field, value)
        
        # Update completed_at if status changed to completed
        if 'status' in update_dict and update_dict['status'] == TodoStatus.COMPLETED:
            todo.completed_at = datetime.utcnow()
        
        todo.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(todo)
        return todo
    
    @staticmethod
    async def delete_todo(db: AsyncSession, user_id: UUID, todo_id: UUID) -> bool:
        """
        Delete todo with ownership check.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_id: Todo ID
            
        Returns:
            True if deleted, False otherwise
        """
        todo = await TodoService.get_todo(db, user_id, todo_id)
        if not todo:
            return False
        
        await db.delete(todo)
        await db.commit()
        return True
    
    @staticmethod
    async def bulk_operations(
        db: AsyncSession,
        user_id: UUID,
        operation: BulkOperation
    ) -> BulkOperationResult:
        """
        Perform bulk operations on multiple todos.
        
        Args:
            db: Database session
            user_id: Internal user ID
            operation: Bulk operation details
            
        Returns:
            Bulk operation result
        """
        success_count = 0
        failed_count = 0
        errors = []
        
        for todo_id in operation.todo_ids:
            try:
                if operation.action == "mark_complete":
                    update_data = TodoUpdate(status=TodoStatus.COMPLETED)
                    result = await TodoService.update_todo(db, user_id, todo_id, update_data)
                    if result:
                        success_count += 1
                    else:
                        failed_count += 1
                        errors.append(f"Todo {todo_id} not found")
                
                elif operation.action == "mark_pending":
                    update_data = TodoUpdate(status=TodoStatus.PENDING)
                    result = await TodoService.update_todo(db, user_id, todo_id, update_data)
                    if result:
                        success_count += 1
                    else:
                        failed_count += 1
                        errors.append(f"Todo {todo_id} not found")
                
                elif operation.action == "delete":
                    result = await TodoService.delete_todo(db, user_id, todo_id)
                    if result:
                        success_count += 1
                    else:
                        failed_count += 1
                        errors.append(f"Todo {todo_id} not found")
                
                elif operation.action == "update_priority":
                    if operation.priority:
                        update_data = TodoUpdate(priority=operation.priority)
                        result = await TodoService.update_todo(db, user_id, todo_id, update_data)
                        if result:
                            success_count += 1
                        else:
                            failed_count += 1
                            errors.append(f"Todo {todo_id} not found")
                    else:
                        failed_count += 1
                        errors.append(f"Priority not provided for todo {todo_id}")
                
                else:
                    failed_count += 1
                    errors.append(f"Unknown action: {operation.action}")
            
            except Exception as e:
                failed_count += 1
                errors.append(f"Error processing todo {todo_id}: {str(e)}")
        
        return BulkOperationResult(
            action=operation.action,
            success_count=success_count,
            failed_count=failed_count,
            errors=errors
        )
    
    @staticmethod
    async def search_todos(db: AsyncSession, user_id: UUID, query: str) -> List[Todo]:
        """
        Full-text search in user's todos.
        
        Args:
            db: Database session
            user_id: Internal user ID
            query: Search query
            
        Returns:
            List of matching todos
        """
        search_term = f"%{query}%"
        result = await db.execute(
            select(Todo).where(
                and_(
                    Todo.user_id == user_id,
                    or_(
                        Todo.title.ilike(search_term),
                        Todo.description.ilike(search_term)
                    )
                )
            )
        )
        return list(result.scalars().all())
