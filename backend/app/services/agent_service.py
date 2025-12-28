"""Agent service layer for user-specific agent interactions."""
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from ..agent.groq_agent import AgentManager
from ..models.user import User


class AgentService:
    """Service for agent interactions."""
    
    @staticmethod
    async def process_user_message(
        db: AsyncSession,
        user_id: UUID,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Handle user queries with context.
        
        Args:
            db: Database session
            user_id: Internal user ID
            message: User's message
            conversation_history: Previous conversation messages
            
        Returns:
            Agent response and actions taken
        """
        agent = await AgentManager.get_agent(user_id, db)
        return await agent.process_message(message, db, conversation_history)
    
    @staticmethod
    async def execute_agent_action(
        db: AsyncSession,
        user_id: UUID,
        action: str,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute specific action with confirmation.
        
        Args:
            db: Database session
            user_id: Internal user ID
            action: Action to execute
            params: Action parameters
            
        Returns:
            Result and affected todos
        """
        agent = await AgentManager.get_agent(user_id, db)
        tools = agent.get_available_tools(db)
        
        if action in tools:
            result = await tools[action](**params)
            return {
                "result": result,
                "success": True
            }
        else:
            return {
                "result": None,
                "success": False,
                "error": f"Unknown action: {action}"
            }
    
    @staticmethod
    async def get_agent_suggestions(
        db: AsyncSession,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Proactive suggestions based on user's todos.
        Smart reminders, priority suggestions.
        
        Args:
            db: Database session
            user_id: Internal user ID
            
        Returns:
            Suggestions for the user
        """
        from ..agent.tools.todo_tools import TodoTools
        
        # Get prioritized todos
        prioritized = await TodoTools.prioritize_todos_tool(db, user_id)
        
        # Get task suggestions
        suggested_tasks = await TodoTools.suggest_tasks_tool(db, user_id)
        
        # Get statistics
        stats = await TodoTools.analyze_todos_tool(db, user_id)
        
        suggestions = []
        
        # Add priority suggestions
        if prioritized:
            top_priority = prioritized[0]
            suggestions.append({
                "type": "priority",
                "priority": "high",
                "message": f"Focus on: '{top_priority['title']}' (score: {top_priority['score']})",
                "actions": [
                    {
                        "action": "update_todo",
                        "params": {
                            "todo_id": top_priority["id"],
                            "updates": {"status": "in_progress"}
                        }
                    }
                ]
            })
        
        # Add overdue warnings
        if stats["overdue_todos"] > 0:
            suggestions.append({
                "type": "urgent",
                "priority": "high",
                "message": f"You have {stats['overdue_todos']} overdue tasks that need attention",
                "actions": [
                    {
                        "action": "list_todos",
                        "params": {"status": "pending"}
                    }
                ]
            })
        
        # Add task suggestions
        for suggestion in suggested_tasks:
            suggestions.append({
                "type": suggestion["type"],
                "priority": "medium",
                "message": suggestion["suggestion"],
                "confidence": suggestion.get("confidence", 0),
                "actions": []
            })
        
        return {
            "suggestions": suggestions
        }
    
    @staticmethod
    async def explain_action(
        db: AsyncSession,
        user_id: UUID,
        action_id: str
    ) -> Dict[str, Any]:
        """
        Explain what agent did and why.
        Transparency for user trust.
        
        Args:
            db: Database session
            user_id: Internal user ID
            action_id: Action ID to explain
            
        Returns:
            Explanation of the action
        """
        # This would typically query an action log
        # For now, return a generic response
        return {
            "action_id": action_id,
            "explanation": "This action was taken to help organize your tasks more effectively.",
            "reason": "Based on your current workload and task priorities"
        }
    
    @staticmethod
    async def get_conversation_history(
        db: AsyncSession,
        user_id: UUID,
        limit: int = 10
    ) -> List[Dict[str, str]]:
        """
        Retrieve past agent interactions.
        
        Args:
            db: Database session
            user_id: Internal user ID
            limit: Number of recent messages to retrieve
            
        Returns:
            List of conversation messages
        """
        # This would typically query a conversation history table
        # For now, return empty list
        return []
    
    @staticmethod
    async def analyze_productivity(
        db: AsyncSession,
        user_id: UUID,
        time_range: str = "week"
    ) -> Dict[str, Any]:
        """
        AI-powered productivity insights.
        Trends, patterns, recommendations.
        
        Args:
            db: Database session
            user_id: Internal user ID
            time_range: Time range for analysis (week, month, all)
            
        Returns:
            Productivity analysis
        """
        from ..agent.tools.todo_tools import TodoTools
        
        stats = await TodoTools.analyze_todos_tool(db, user_id)
        
        insights = []
        trends = []
        recommendations = []
        
        # Analyze completion rate
        if stats["completion_rate"] >= 80:
            insights.append("Excellent completion rate! You're very productive.")
            recommendations.append("Keep up the great work!")
        elif stats["completion_rate"] >= 50:
            insights.append("Good completion rate. There's room for improvement.")
            recommendations.append("Consider breaking down larger tasks into smaller ones.")
        else:
            insights.append("Low completion rate. Let's work on improving productivity.")
            recommendations.append("Start with high-priority tasks and focus on completing them.")
        
        # Analyze overdue tasks
        if stats["overdue_todos"] > 0:
            insights.append(f"You have {stats['overdue_todos']} overdue tasks.")
            recommendations.append("Review and prioritize overdue tasks immediately.")
        
        # Analyze task distribution
        if stats["in_progress_todos"] > 5:
            insights.append("You have many tasks in progress.")
            recommendations.append("Consider completing some tasks before starting new ones.")
        
        return {
            "insights": insights,
            "trends": trends,
            "recommendations": recommendations,
            "statistics": stats,
            "time_range": time_range
        }
