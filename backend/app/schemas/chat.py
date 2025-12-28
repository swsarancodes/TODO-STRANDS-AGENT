"""Pydantic schemas for chat and agent operations."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class ToolCall(BaseModel):
    """Represents a tool call made by the agent."""
    name: str = Field(..., description="Name of the tool that was called")
    arguments: dict = Field(..., description="Arguments passed to the tool")
    result: Optional[dict] = Field(None, description="Result of the tool execution")


class ChatMessage(BaseModel):
    """Represents a single chat message."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = Field(None, description="Message timestamp")


class ConversationCreate(BaseModel):
    """Schema for creating a new conversation."""
    title: str = Field(..., min_length=1, max_length=255, description="Conversation title")
    initial_message: Optional[str] = Field(None, description="Initial message to start the conversation")


class ConversationResponse(BaseModel):
    """Schema for conversation response."""
    id: str = Field(..., description="Conversation ID")
    user_id: str = Field(..., description="User ID who owns this conversation")
    title: str = Field(..., description="Conversation title")
    created_at: datetime = Field(..., description="Conversation creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    message_count: int = Field(..., description="Number of messages in conversation")
    messages: List[ChatMessage] = Field(default_factory=list, description="List of messages")


class ChatRequest(BaseModel):
    """Schema for sending a chat message."""
    message: str = Field(..., min_length=1, max_length=5000, description="User message to send")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID to continue")


class ChatResponse(BaseModel):
    """Schema for chat response."""
    message: str = Field(..., description="Assistant's response message")
    tool_calls: Optional[List[ToolCall]] = Field(None, description="Tool calls made by the agent")
    conversation_id: Optional[str] = Field(None, description="Conversation ID (if new or existing)")
