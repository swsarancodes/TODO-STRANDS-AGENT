"""Agent interaction API routes (protected)."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from pydantic import BaseModel
from uuid import UUID
from ...database import get_db
from ...services.agent_service import AgentService
from ...services.user_service import UserService
from ...utils.dependencies import get_current_user_id

router = APIRouter()


class ChatRequest(BaseModel):
    """Request model for agent chat."""
    message: str


class ChatResponse(BaseModel):
    """Response model for agent chat."""
    response: str
    actions_taken: List[str]


class ExecuteActionRequest(BaseModel):
    """Request model for executing agent action."""
    action: str
    params: dict
    confirm: bool = False


class ExecuteActionResponse(BaseModel):
    """Response model for executing agent action."""
    result: dict
    success: bool
    error: Optional[str] = None


class FeedbackRequest(BaseModel):
    """Request model for providing feedback."""
    action_id: str
    rating: int
    comment: Optional[str] = None


class Suggestion(BaseModel):
    """Model for agent suggestion."""
    type: str
    priority: str
    message: str
    confidence: Optional[int] = None
    actions: List[dict]


class SuggestionsResponse(BaseModel):
    """Response model for suggestions."""
    suggestions: List[Suggestion]


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Chat with agent - simple message in, response out.
    
    Body: { "message": "your message here" }
    Returns: { "response": "agent response", "actions_taken": [...] }
    
    No conversation_id needed - just send your message and get a response!
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Process message through agent
    result = await AgentService.process_user_message(
        db=db,
        user_id=user.id,
        message=request.message,
        conversation_history=None
    )
    
    return ChatResponse(
        response=result.get("response", ""),
        actions_taken=result.get("actions_taken", [])
    )


@router.post("/execute", response_model=ExecuteActionResponse)
async def execute_agent_action(
    request: ExecuteActionRequest,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Execute specific agent action.
    
    Body: { action, params, confirm? }
    Returns: { result, affected_todos }
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Execute action
    result = await AgentService.execute_agent_action(
        db=db,
        user_id=user.id,
        action=request.action,
        params=request.params
    )
    
    return ExecuteActionResponse(
        result=result.get("result"),
        success=result.get("success", False),
        error=result.get("error")
    )


@router.get("/suggestions", response_model=SuggestionsResponse)
async def get_agent_suggestions(
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Get proactive suggestions for current user.
    
    Returns: { suggestions: [{ type, priority, message, actions }] }
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get suggestions
    result = await AgentService.get_agent_suggestions(db, user.id)
    
    suggestions = [
        Suggestion(**s) for s in result.get("suggestions", [])
    ]
    
    return SuggestionsResponse(suggestions=suggestions)


@router.get("/capabilities")
async def get_agent_capabilities():
    """
    List what agent can do.
    
    Returns: { capabilities: [...] }
    """
    return {
        "capabilities": [
            {
                "name": "create_todo",
                "description": "Create a new todo task",
                "params": ["title", "description", "priority", "due_date", "tags"]
            },
            {
                "name": "list_todos",
                "description": "List all todos with optional filters",
                "params": ["status", "priority"]
            },
            {
                "name": "update_todo",
                "description": "Update an existing todo",
                "params": ["todo_id", "updates"]
            },
            {
                "name": "delete_todo",
                "description": "Delete a todo",
                "params": ["todo_id"]
            },
            {
                "name": "search_todos",
                "description": "Search todos by keywords",
                "params": ["query"]
            },
            {
                "name": "analyze_todos",
                "description": "Get productivity insights",
                "params": []
            },
            {
                "name": "prioritize_todos",
                "description": "Get prioritized list of todos",
                "params": []
            },
            {
                "name": "get_statistics",
                "description": "Get user statistics",
                "params": []
            },
            {
                "name": "suggest_tasks",
                "description": "Get task suggestions based on patterns",
                "params": []
            }
        ]
    }


@router.post("/feedback")
async def provide_feedback(
    request: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Provide feedback on agent action.
    
    Body: { action_id, rating, comment }
    Returns: { success: true }
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Log feedback (would typically store in database)
    # For now, just return success
    return {"success": True}


@router.get("/history")
async def get_conversation_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Get conversation history.
    
    Query: page, page_size
    Returns: paginated conversation history
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get conversation history
    history = await AgentService.get_conversation_history(
        db=db,
        user_id=user.id,
        limit=page_size
    )
    
    return {
        "items": history,
        "page": page,
        "page_size": page_size,
        "total": len(history)
    }


@router.get("/insights")
async def get_productivity_insights(
    time_range: str = Query("week", regex="^(week|month|all)$"),
    db: AsyncSession = Depends(get_db),
    clerk_user_id: str = Depends(get_current_user_id)
):
    """
    Get AI-powered productivity insights.
    
    Query: time_range (week, month, all)
    Returns: { insights, trends, recommendations }
    """
    # Get user
    user = await UserService.get_user_by_clerk_id(db, clerk_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get productivity analysis
    analysis = await AgentService.analyze_productivity(
        db=db,
        user_id=user.id,
        time_range=time_range
    )
    
    return analysis
