"""Groq AI agent integration with user-scoped instances."""
from typing import Optional, Dict, Any, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.user import User
from ..models.todo import Todo, TodoStatus
from ..services.user_service import UserService
from ..services.groq_service import GroqService
from ..agent import mcp_tool_registry


class GroqAgent:
    """User-specific Groq AI agent instances."""
    
    def __init__(self, user_id: UUID):
        """
        Initialize agent for a specific user.
        
        Args:
            user_id: Internal user ID
        """
        self.user_id = user_id
        self.groq_service = GroqService()
        self.context = {}
        self.system_prompt = ""
    
    async def initialize(self, db: AsyncSession):
        """
        Initialize Groq agent with user context.
        
        Args:
            db: Database session
        """
        # Load user's todos context
        await self.load_agent_context(db)
        
        # Configure system prompt with user context
        self.system_prompt = self.configure_system_prompt()
    
    async def load_agent_context(self, db: AsyncSession):
        """
        Load user's todos and statistics for context.
        
        Args:
            db: Database session
        """
        # Get user statistics
        stats = await UserService.get_user_stats(db, self.user_id)
        
        # Get recent todos
        result = await db.execute(
            select(Todo)
            .where(Todo.user_id == self.user_id)
            .order_by(Todo.created_at.desc())
            .limit(10)
        )
        recent_todos = result.scalars().all()
        
        # Get overdue todos
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Todo).where(
                Todo.user_id == self.user_id,
                Todo.due_date < now,
                Todo.status != TodoStatus.COMPLETED
            )
        )
        overdue_todos = result.scalars().all()
        
        self.context = {
            "user_stats": {
                "total_todos": stats.total_todos,
                "completed_todos": stats.completed_todos,
                "pending_todos": stats.pending_todos,
                "in_progress_todos": stats.in_progress_todos,
                "overdue_todos": stats.overdue_todos,
                "completion_rate": stats.completion_rate
            },
            "recent_todos": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "status": t.status.value,
                    "priority": t.priority.value
                }
                for t in recent_todos
            ],
            "overdue_todos": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "due_date": t.due_date.isoformat() if t.due_date else None
                }
                for t in overdue_todos
            ]
        }
    
    def configure_system_prompt(self) -> str:
        """
        Configure personalized system prompt with user context.
        
        Returns:
            System prompt string
        """
        stats = self.context.get("user_stats", {})
        overdue_count = len(self.context.get("overdue_todos", []))
        
        prompt = f"""You are an intelligent todo assistant helping user manage their tasks effectively.

Current User Context:
- Total tasks: {stats.get('total_todos', 0)}
- Completed tasks: {stats.get('completed_todos', 0)}
- Pending tasks: {stats.get('pending_todos', 0)}
- In progress tasks: {stats.get('in_progress_todos', 0)}
- Overdue tasks: {overdue_count}
- Completion rate: {stats.get('completion_rate', 0)}%

Your capabilities include:
1. Creating new todos with appropriate priority
2. Listing and searching existing todos
3. Updating todo status and details
4. Deleting completed or unnecessary todos
5. Analyzing productivity and providing insights
6. Suggesting task priorities based on due dates and importance
7. Recommending new tasks based on patterns

Guidelines:
- Always consider user's current workload and completion rate
- Prioritize overdue tasks when making suggestions
- Be proactive in suggesting task organization
- Provide clear, actionable recommendations
- Use available tools to interact with user's todos
- Maintain context of conversation for better assistance
- When you need to perform an action, use the appropriate tool
- After performing actions, summarize what you did clearly
"""
        return prompt
    
    def get_available_tools(self) -> List[Dict]:
        """
        Get available tools for agent in Groq format.
        
        Returns:
            List of tool definitions
        """
        return mcp_tool_registry.get_mcp_tools()
    
    async def process_message(
        self,
        message: str,
        db: AsyncSession,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Process user message and generate agent response.
        
        Args:
            message: User's message
            db: Database session
            conversation_history: Previous conversation messages
            
        Returns:
            Agent response with actions taken
        """
        # Reload context to ensure fresh data
        await self.load_agent_context(db)
        
        # Build messages for Groq
        messages = []
        
        # Add system prompt
        messages.append({
            "role": "system",
            "content": self.system_prompt
        })
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current user message
        messages.append({
            "role": "user",
            "content": message
        })
        
        try:
            # Get response from Groq
            response = await self.groq_service.chat_completion(
                messages=messages
            )

            # Just return the response
            return {
                "response": response.get("content", ""),
                "actions_taken": [],
                "context": self.context
            }
                
        except Exception as e:
            return {
                "response": f"I encountered an error: {str(e)}",
                "actions_taken": [],
                "context": self.context
            }
    
    async def execute_tool(
        self,
        tool_name: str,
        tool_args: Dict,
        db: AsyncSession
    ) -> Any:
        """
        Execute a tool by name.
        
        Args:
            tool_name: Name of the tool to execute
            tool_args: Arguments for the tool
            db: Database session
            
        Returns:
            Tool execution result
        """
        from ..agent.tools.todo_tools import TodoTools
        
        # Map tool names to TodoTools methods
        tool_mapping = {
            "create_todo": TodoTools.create_todo_tool,
            "list_todos": TodoTools.list_todos_tool,
            "update_todo": TodoTools.update_todo_tool,
            "delete_todo": TodoTools.delete_todo_tool,
            "search_todos": TodoTools.search_todos_tool,
            "analyze_todos": TodoTools.analyze_todos_tool,
            "prioritize_todos": TodoTools.prioritize_todos_tool,
            "get_statistics": TodoTools.get_statistics_tool,
            "suggest_tasks": TodoTools.suggest_tasks_tool,
            "get_user_stats": TodoTools.get_user_stats_tool
        }
        
        if tool_name in tool_mapping:
            # Parse arguments if they're a string
            if isinstance(tool_args, str):
                import json
                tool_args = json.loads(tool_args)
            
            # Execute the tool
            return await tool_mapping[tool_name](db, self.user_id, **tool_args)
        else:
            return f"Unknown tool: {tool_name}"


class AgentManager:
    """Manager for user-specific agent instances."""
    
    _instances: Dict[UUID, GroqAgent] = {}
    
    @classmethod
    async def get_agent(cls, user_id: UUID, db: AsyncSession) -> GroqAgent:
        """
        Get or create agent instance for user.
        
        Args:
            user_id: Internal user ID
            db: Database session
            
        Returns:
            GroqAgent instance
        """
        if user_id not in cls._instances:
            agent = GroqAgent(user_id)
            await agent.initialize(db)
            cls._instances[user_id] = agent
        else:
            # Refresh context for existing agent
            await cls._instances[user_id].load_agent_context(db)
        
        return cls._instances[user_id]
    
    @classmethod
    def remove_agent(cls, user_id: UUID):
        """
        Remove agent instance for user.
        
        Args:
            user_id: Internal user ID
        """
        if user_id in cls._instances:
            del cls._instances[user_id]
    
    @classmethod
    def clear_all(cls):
        """Clear all agent instances."""
        cls._instances.clear()
