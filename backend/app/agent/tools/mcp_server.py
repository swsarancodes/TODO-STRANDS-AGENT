"""MCP server with user context for tool integration."""
from typing import Dict, Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from .todo_tools import TodoTools


class MCPServer:
    """MCP server with user context."""
    
    def __init__(self, user_id: UUID):
        """
        Initialize MCP server for a specific user.
        
        Args:
            user_id: Internal user ID
        """
        self.user_id = user_id
        self.tools = self.register_tools()
    
    def register_tools(self) -> Dict[str, Dict[str, Any]]:
        """
        Register all todo tools.
        
        Returns:
            Dictionary of available tools
        """
        return {
            "create_todo": {
                "name": "create_todo",
                "description": "Create a new todo task",
                "parameters": {
                    "title": {"type": "string", "required": True},
                    "description": {"type": "string", "required": False},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "default": "medium"},
                    "due_date": {"type": "string", "format": "date-time", "required": False},
                    "tags": {"type": "array", "items": {"type": "string"}, "required": False}
                }
            },
            "list_todos": {
                "name": "list_todos",
                "description": "List all todos with optional filters",
                "parameters": {
                    "status": {"type": "string", "enum": ["pending", "in_progress", "completed"], "required": False},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "required": False}
                }
            },
            "update_todo": {
                "name": "update_todo",
                "description": "Update an existing todo",
                "parameters": {
                    "todo_id": {"type": "string", "format": "uuid", "required": True},
                    "updates": {"type": "object", "required": True}
                }
            },
            "delete_todo": {
                "name": "delete_todo",
                "description": "Delete a todo",
                "parameters": {
                    "todo_id": {"type": "string", "format": "uuid", "required": True}
                }
            },
            "search_todos": {
                "name": "search_todos",
                "description": "Search todos by keywords",
                "parameters": {
                    "query": {"type": "string", "required": True}
                }
            },
            "analyze_todos": {
                "name": "analyze_todos",
                "description": "Get productivity insights",
                "parameters": {}
            },
            "prioritize_todos": {
                "name": "prioritize_todos",
                "description": "Get prioritized list of todos",
                "parameters": {}
            },
            "get_statistics": {
                "name": "get_statistics",
                "description": "Get user statistics",
                "parameters": {}
            },
            "suggest_tasks": {
                "name": "suggest_tasks",
                "description": "Get task suggestions based on patterns",
                "parameters": {}
            }
        }
    
    async def execute_tool(
        self,
        tool_name: str,
        db: AsyncSession,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute tool with user context.
        
        Args:
            tool_name: Name of the tool to execute
            db: Database session
            params: Tool parameters
            
        Returns:
            Tool execution result
        """
        # Validate user access
        if not await self.validate_user_access(db, self.user_id):
            return {
                "success": False,
                "error": "User access denied"
            }
        
        # Execute tool
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }
        
        try:
            # Map tool names to TodoTools methods
            tool_map = {
                "create_todo": lambda **kwargs: TodoTools.create_todo_tool(db, self.user_id, **kwargs),
                "list_todos": lambda **kwargs: TodoTools.list_todos_tool(db, self.user_id, **kwargs),
                "update_todo": lambda **kwargs: TodoTools.update_todo_tool(db, self.user_id, **kwargs),
                "delete_todo": lambda **kwargs: TodoTools.delete_todo_tool(db, self.user_id, **kwargs),
                "search_todos": lambda **kwargs: TodoTools.search_todos_tool(db, self.user_id, **kwargs),
                "analyze_todos": lambda: TodoTools.analyze_todos_tool(db, self.user_id),
                "prioritize_todos": lambda: TodoTools.prioritize_todos_tool(db, self.user_id),
                "get_statistics": lambda: TodoTools.get_statistics_tool(db, self.user_id),
                "suggest_tasks": lambda: TodoTools.suggest_tasks_tool(db, self.user_id)
            }
            
            result = await tool_map[tool_name](**(params or {}))
            
            # Log agent action
            await self.log_agent_action(tool_name, params or {})
            
            return {
                "success": True,
                "result": result
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def validate_user_access(
        self,
        db: AsyncSession,
        resource_id: Optional[UUID] = None
    ) -> bool:
        """
        Authorization check for user access.
        
        Args:
            db: Database session
            resource_id: Optional resource ID to validate
            
        Returns:
            True if authorized, False otherwise
        """
        # Check if user exists
        from ..models.user import User
        from sqlalchemy import select
        
        result = await db.execute(
            select(User).where(User.id == self.user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return False
        
        # If resource_id is provided, check ownership
        if resource_id:
            from ..models.todo import Todo
            result = await db.execute(
                select(Todo).where(
                    Todo.id == resource_id,
                    Todo.user_id == self.user_id
                )
            )
            todo = result.scalar_one_or_none()
            return todo is not None
        
        return True
    
    async def log_agent_action(
        self,
        action: str,
        params: Dict[str, Any]
    ):
        """
        Audit trail for all agent actions.
        
        Args:
            action: Action name
            params: Action parameters
        """
        # This would typically log to a database table
        # For now, just print to console
        print(f"[MCP] User {self.user_id} executed action: {action} with params: {params}")


class MCPManager:
    """Manager for MCP server instances."""
    
    _instances: Dict[UUID, MCPServer] = {}
    
    @classmethod
    def get_server(cls, user_id: UUID) -> MCPServer:
        """
        Get or create MCP server instance for user.
        
        Args:
            user_id: Internal user ID
            
        Returns:
            MCPServer instance
        """
        if user_id not in cls._instances:
            cls._instances[user_id] = MCPServer(user_id)
        
        return cls._instances[user_id]
    
    @classmethod
    def remove_server(cls, user_id: UUID):
        """
        Remove MCP server instance for user.
        
        Args:
            user_id: Internal user ID
        """
        if user_id in cls._instances:
            del cls._instances[user_id]
    
    @classmethod
    def clear_all(cls):
        """Clear all MCP server instances."""
        cls._instances.clear()
