"""Conversation service for managing chat history and context."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from datetime import datetime
from uuid import UUID

from ..models.conversation import Conversation
from ..schemas.chat import ConversationCreate, ConversationResponse
from ..models.user import User


class ConversationService:
    """Service for conversation management."""
    
    @staticmethod
    async def create_conversation(
        db: AsyncSession,
        user_id: UUID,
        title: str,
        initial_message: Optional[str] = None
    ) -> Conversation:
        """
        Create a new conversation for a user.
        
        Args:
            db: Database session
            user_id: User ID
            title: Conversation title
            initial_message: Optional initial message
            
        Returns:
            Created conversation
        """
        conversation = Conversation(
            user_id=user_id,
            title=title,
            messages=[{"role": "user", "content": initial_message}] if initial_message else [],
            conversation_metadata={}
        )
        
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        
        return conversation
    
    @staticmethod
    async def get_conversation(
        db: AsyncSession,
        conversation_id: UUID
    ) -> Optional[Conversation]:
        """
        Retrieve a conversation by ID.
        
        Args:
            db: Database session
            conversation_id: Conversation ID
            
        Returns:
            Conversation or None
        """
        result = await db.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_user_conversations(
        db: AsyncSession,
        user_id: UUID,
        limit: int = 20
    ) -> List[Conversation]:
        """
        Get all conversations for a user.
        
        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversations
        """
        result = await db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def add_message_to_conversation(
        db: AsyncSession,
        conversation_id: UUID,
        role: str,
        content: str
    ) -> Conversation:
        """
        Add a message to an existing conversation.
        
        Args:
            db: Database session
            conversation_id: Conversation ID
            role: Message role ('user' or 'assistant')
            content: Message content
            
        Returns:
            Updated conversation
        """
        conversation = await ConversationService.get_conversation(db, conversation_id)
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Add message
        conversation.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        conversation.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(conversation)
        
        return conversation
    
    @staticmethod
    async def update_conversation_metadata(
        db: AsyncSession,
        conversation_id: UUID,
        metadata: dict
    ) -> Conversation:
        """
        Update conversation metadata.
        
        Args:
            db: Database session
            conversation_id: Conversation ID
            metadata: Metadata to update
            
        Returns:
            Updated conversation
        """
        conversation = await ConversationService.get_conversation(db, conversation_id)
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        conversation.conversation_metadata = metadata
        conversation.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(conversation)
        
        return conversation
    
    @staticmethod
    async def delete_conversation(
        db: AsyncSession,
        conversation_id: UUID
    ) -> bool:
        """
        Delete a conversation.
        
        Args:
            db: Database session
            conversation_id: Conversation ID
            
        Returns:
            True if deleted successfully
        """
        conversation = await ConversationService.get_conversation(db, conversation_id)
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        await db.delete(conversation)
        await db.commit()
        
        return True
    
    @staticmethod
    async def get_conversation_message_count(
        db: AsyncSession,
        conversation_id: UUID
    ) -> int:
        """
        Get the number of messages in a conversation.
        
        Args:
            db: Database session
            conversation_id: Conversation ID
            
        Returns:
            Number of messages
        """
        conversation = await ConversationService.get_conversation(db, conversation_id)
        
        if not conversation:
            return 0
        
        return len(conversation.messages)
