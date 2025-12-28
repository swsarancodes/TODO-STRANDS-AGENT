"""Todo model for task management."""
from sqlalchemy import Column, String, Text, DateTime, Boolean, Enum, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..database import Base


class TodoStatus(str, enum.Enum):
    """Todo status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TodoPriority(str, enum.Enum):
    """Todo priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Todo(Base):
    """Todo model for task management with user ownership."""
    
    __tablename__ = "todos"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(TodoStatus), default=TodoStatus.PENDING, nullable=False, index=True)
    priority = Column(Enum(TodoPriority), default=TodoPriority.MEDIUM, nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    tags = Column(ARRAY(String), nullable=True)
    created_by_agent = Column(Boolean, default=False, nullable=False)
    agent_metadata = Column(ARRAY(String), nullable=True)
    
    # Foreign key relationship with user
    user = relationship("User", back_populates="todos")
    
    # Composite indexes for performance
    __table_args__ = (
        Index('idx_user_status', 'user_id', 'status'),
    )
    
    def __repr__(self):
        return f"<Todo(id={self.id}, title={self.title}, status={self.status}, user_id={self.user_id})>"
