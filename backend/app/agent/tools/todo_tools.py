"""MCP tools for todo operations with user-scoped access."""
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from ...models.todo import Todo, TodoStatus, TodoPriority
from ...schemas.todo import TodoCreate, TodoUpdate


class TodoTools:
    """User-scoped todo tools for MCP server."""
    
    @staticmethod
    async def create_todo_tool(
        db: AsyncSession,
        user_id: UUID,
        title: str,
        description: Optional[str] = None,
        priority: str = "medium",
        due_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Agent can create todos for the authenticated user.
        
        Args:
            db: Database session
            user_id: Internal user ID
            title: Todo title
            description: Todo description
            priority: Priority level (low, medium, high)
            due_date: Due date
            tags: List of tags
            
        Returns:
            Created todo data
        """
        todo_data = TodoCreate(
            title=title,
            description=description,
            priority=TodoPriority(priority),
            due_date=due_date,
            tags=tags,
            status=TodoStatus.PENDING
        )
        
        todo = Todo(
            user_id=user_id,
            title=todo_data.title,
            description=todo_data.description,
            status=todo_data.status,
            priority=todo_data.priority,
            due_date=todo_data.due_date,
            tags=todo_data.tags,
            created_by_agent=True
        )
        
        db.add(todo)
        await db.commit()
        await db.refresh(todo)
        
        return {
            "id": str(todo.id),
            "title": todo.title,
            "status": todo.status.value,
            "priority": todo.priority.value,
            "created_at": todo.created_at.isoformat()
        }
    
    @staticmethod
    async def list_todos_tool(
        db: AsyncSession,
        user_id: UUID,
        status: Optional[str] = None,
        priority: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Agent can query user's todos with filters.
        
        Args:
            db: Database session
            user_id: Internal user ID
            status: Filter by status
            priority: Filter by priority
            
        Returns:
            List of todos
        """
        query = select(Todo).where(Todo.user_id == user_id)
        
        if status:
            query = query.where(Todo.status == TodoStatus(status))
        
        if priority:
            query = query.where(Todo.priority == TodoPriority(priority))
        
        query = query.order_by(Todo.created_at.desc())
        result = await db.execute(query)
        todos = result.scalars().all()
        
        return [
            {
                "id": str(todo.id),
                "title": todo.title,
                "description": todo.description,
                "status": todo.status.value,
                "priority": todo.priority.value,
                "due_date": todo.due_date.isoformat() if todo.due_date else None,
                "tags": todo.tags,
                "created_at": todo.created_at.isoformat()
            }
            for todo in todos
        ]
    
    @staticmethod
    async def update_todo_tool(
        db: AsyncSession,
        user_id: UUID,
        todo_id: UUID,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Agent can modify user's todos.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_id: Todo ID
            updates: Fields to update
            
        Returns:
            Updated todo data or None
        """
        result = await db.execute(
            select(Todo).where(
                and_(
                    Todo.id == todo_id,
                    Todo.user_id == user_id
                )
            )
        )
        todo = result.scalar_one_or_none()
        
        if not todo:
            return None
        
        for field, value in updates.items():
            if field == "status":
                todo.status = TodoStatus(value)
            elif field == "priority":
                todo.priority = TodoPriority(value)
            else:
                setattr(todo, field, value)
        
        todo.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(todo)
        
        return {
            "id": str(todo.id),
            "title": todo.title,
            "status": todo.status.value,
            "priority": todo.priority.value,
            "updated_at": todo.updated_at.isoformat()
        }
    
    @staticmethod
    async def delete_todo_tool(
        db: AsyncSession,
        user_id: UUID,
        todo_id: UUID
    ) -> bool:
        """
        Agent can remove user's todos.
        
        Args:
            db: Database session
            user_id: Internal user ID
            todo_id: Todo ID
            
        Returns:
            True if deleted, False otherwise
        """
        result = await db.execute(
            select(Todo).where(
                and_(
                    Todo.id == todo_id,
                    Todo.user_id == user_id
                )
            )
        )
        todo = result.scalar_one_or_none()
        
        if not todo:
            return False
        
        await db.delete(todo)
        await db.commit()
        return True
    
    @staticmethod
    async def search_todos_tool(
        db: AsyncSession,
        user_id: UUID,
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Agent can search user's todos by keywords.
        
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
        todos = result.scalars().all()
        
        return [
            {
                "id": str(todo.id),
                "title": todo.title,
                "description": todo.description,
                "status": todo.status.value,
                "priority": todo.priority.value
            }
            for todo in todos
        ]
    
    @staticmethod
    async def analyze_todos_tool(
        db: AsyncSession,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Agent provides insights on user's productivity.
        Overdue tasks, completion rates, etc.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            Productivity insights
        """
        result = await db.execute(
            select(Todo).where(Todo.user_id == user_id)
        )
        todos = result.scalars().all()
        
        total = len(todos)
        completed = sum(1 for t in todos if t.status == TodoStatus.COMPLETED)
        pending = sum(1 for t in todos if t.status == TodoStatus.PENDING)
        in_progress = sum(1 for t in todos if t.status == TodoStatus.IN_PROGRESS)
        
        now = datetime.utcnow()
        overdue = sum(
            1 for t in todos
            if t.due_date and t.due_date < now and t.status != TodoStatus.COMPLETED
        )
        
        completion_rate = (completed / total * 100) if total > 0 else 0
        
        return {
            "total_todos": total,
            "completed_todos": completed,
            "pending_todos": pending,
            "in_progress_todos": in_progress,
            "overdue_todos": overdue,
            "completion_rate": round(completion_rate, 2)
        }
    
    @staticmethod
    async def prioritize_todos_tool(
        db: AsyncSession,
        user_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Agent suggests priority ordering.
        Based on due dates, current workload.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            Prioritized list of todos
        """
        result = await db.execute(
            select(Todo).where(
                and_(
                    Todo.user_id == user_id,
                    Todo.status != TodoStatus.COMPLETED
                )
            )
        )
        todos = result.scalars().all()
        
        # Simple priority scoring
        now = datetime.utcnow()
        scored_todos = []
        
        for todo in todos:
            score = 0
            
            # Priority weight
            if todo.priority == TodoPriority.HIGH:
                score += 30
            elif todo.priority == TodoPriority.MEDIUM:
                score += 20
            else:
                score += 10
            
            # Due date weight
            if todo.due_date:
                days_until_due = (todo.due_date - now).days
                if days_until_due < 0:
                    score += 50  # Overdue
                elif days_until_due <= 1:
                    score += 40  # Due today/tomorrow
                elif days_until_due <= 3:
                    score += 30  # Due within 3 days
                elif days_until_due <= 7:
                    score += 20  # Due within a week
            
            scored_todos.append({
                "id": str(todo.id),
                "title": todo.title,
                "priority": todo.priority.value,
                "due_date": todo.due_date.isoformat() if todo.due_date else None,
                "score": score
            })
        
        # Sort by score descending
        scored_todos.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_todos
    
    @staticmethod
    async def get_statistics_tool(
        db: AsyncSession,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Agent can retrieve user's productivity stats.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            User statistics
        """
        return await TodoTools.analyze_todos_tool(db, user_id)
    
    @staticmethod
    async def suggest_tasks_tool(
        db: AsyncSession,
        user_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Agent can suggest new tasks based on patterns.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            List of suggested tasks
        """
        # Analyze patterns in existing todos
        result = await db.execute(
            select(Todo).where(Todo.user_id == user_id)
        )
        todos = result.scalars().all()
        
        # Simple pattern analysis
        suggestions = []
        
        # Check for recurring patterns
        tags_count = {}
        for todo in todos:
            if todo.tags:
                for tag in todo.tags:
                    tags_count[tag] = tags_count.get(tag, 0) + 1
        
        # Suggest tasks based on common tags
        for tag, count in tags_count.items():
            if count >= 2:
                suggestions.append({
                    "type": "recurring",
                    "suggestion": f"Consider creating more tasks related to '{tag}'",
                    "confidence": min(count * 10, 100)
                })
        
        # Check for overdue tasks
        now = datetime.utcnow()
        overdue = [
            t for t in todos
            if t.due_date and t.due_date < now and t.status != TodoStatus.COMPLETED
        ]
        
        if overdue:
            suggestions.append({
                "type": "urgent",
                "suggestion": f"You have {len(overdue)} overdue tasks that need attention",
                "confidence": 90
            })
        
        return suggestions
