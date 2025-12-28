"""Chat API routes for Groq agent with streaming support."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

from ...database import get_db
from ...agent.groq_agent import AgentManager
from ...utils.dependencies import get_current_user_id

router = APIRouter()


class ChatRequest(BaseModel):
    """Request model for agent chat."""
    message: str


class ChatResponse(BaseModel):
    """Response model for agent chat."""
    response: str
    actions_taken: list[str]


@router.post("/send", response_model=ChatResponse)
async def send_chat_message(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Send a single chat message to agent (non-streaming).
    
    **Request Body:**
    - message: User's message
    
    **Response:**
    - response: Agent's response
    - actions_taken: List of tool calls made
    """
    try:
        agent = await AgentManager.get_agent(UUID(user_id), db)
        response = await agent.process_message(request.message, db)
        
        return ChatResponse(
            response=response.get("response", ""),
            actions_taken=response.get("actions_taken", [])
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/stream")
async def send_chat_message_stream(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Send a chat message with streaming response.
    
    **Request Body:**
    - message: User's message
    
    **Response:**
    - Server-Sent Events (text/event-stream)
    """
    try:
        agent = await AgentManager.get_agent(UUID(user_id), db)
        
        async def generate():
            # Build messages
            messages = []
            
            # Add system prompt
            messages.append({
                "role": "system",
                "content": agent.system_prompt
            })
            
            # Add user message
            messages.append({
                "role": "user",
                "content": request.message
            })
            
            # Stream response from Groq
            from ...services.groq_service import GroqService
            groq_service = GroqService()
            
            async for chunk in groq_service.chat_completion_stream(
                messages=messages
            ):
                yield chunk
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffer-Time": "0"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
