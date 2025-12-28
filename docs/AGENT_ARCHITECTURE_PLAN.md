# Z.AI LLM Agent Integration Architecture Plan

## Overview

This document outlines the architecture for integrating Z.AI's LLM with MCP (Model Context Protocol) tools into the existing TODO application, enabling natural language interactions for todo management.

---

## Current System Architecture

### Existing Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + Clerk)               │
└──────────────────────┬────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Backend (Python)                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Authentication (JWT + Clerk)                  │   │
│  │ User Management                              │   │
│  │ Todo CRUD Operations                       │   │
│  │ Database (PostgreSQL + SQLAlchemy)           │   │
│  │ MCP Server (Basic)                         │   │
│  │ Agent Service (Strands)                    │   │
│  │ Todo Tools (MCP)                         │   │
│  └────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Proposed Architecture with Z.AI Integration

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Frontend (React + Clerk)               │
└──────────────────────┬────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│              FastAPI Backend (Python)                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Authentication (JWT + Clerk)                     │   │
│  │ User Management                                   │   │
│  │ Todo CRUD Operations                             │   │
│  │ Database (PostgreSQL + SQLAlchemy)             │   │
│  │ ┌────────────────────────────────────────────────┐   │   │
│  │ Z.AI LLM Agent Layer                     │   │   │
│  │  ┌────────────────────────────────────┐      │   │
│  │ Z.AI Client Service                 │   │   │
│  │ Conversation Manager              │   │   │
│  │ MCP Tool Registry                │   │   │
│  │ Prompt Templates                  │   │   │
│  │ Agent Configuration              │   │   │
│  └────────────────────────────────────┘      │   │
│  │ Enhanced MCP Server                        │   │
│  │ Todo Tools (MCP + Z.AI)                  │   │
│  │ Chat API Endpoint                           │   │
│  │ Agent Service (Updated)                       │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Design

### 1. Z.AI Client Service Module

**File:** `backend/app/services/zai_service.py`

**Purpose:** Centralized Z.AI SDK client management with configuration and error handling

**Key Features:**
- Singleton client instance
- Connection pooling and retry logic
- Timeout management
- Streaming support
- Tool calling integration
- Conversation context management
- Rate limiting

**Interface:**
```python
class ZAIService:
    """Z.AI LLM service for agent operations"""
    
    async def chat_completion(self, messages, tools=None, stream=False)
    async def chat_with_stream(self, messages, tools=None, callback=None)
    async def create_conversation(self, user_id, title)
    async def get_conversation(self, conversation_id)
    async def update_conversation(self, conversation_id, messages)
    async def delete_conversation(self, conversation_id)
    async def list_conversations(self, user_id)
```

### 2. MCP Tool Registry

**File:** `backend/app/agent/mcp_tool_registry.py`

**Purpose:** Register and manage MCP tools for Z.AI to call

**Tool Definitions:**

```python
MCP_TOOLS = {
    "create_todo": {
        "name": "create_todo",
        "description": "Create a new todo item",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                "due_date": {"type": "string", "format": "date-time"},
                "tags": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["title"]
        }
    },
    "list_todos": {
        "name": "list_todos",
        "description": "List all todos with optional filters",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                "tags": {"type": "array", "items": {"type": "string"}},
                "search": {"type": "string"},
                "due_date_from": {"type": "string", "format": "date-time"},
                "due_date_to": {"type": "string", "format": "date-time"}
            }
        }
    },
    "update_todo": {
        "name": "update_todo",
        "description": "Update an existing todo",
        "parameters": {
            "type": "object",
            "properties": {
                "todo_id": {"type": "string"},
                "title": {"type": "string"},
                "description": {"type": "string"},
                "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                "due_date": {"type": "string", "format": "date-time"},
                "tags": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["todo_id"]
        }
    },
    "delete_todo": {
        "name": "delete_todo",
        "description": "Delete a todo item",
        "parameters": {
            "type": "object",
            "properties": {
                "todo_id": {"type": "string"}
            },
            "required": ["todo_id"]
        }
    },
    "get_user_stats": {
        "name": "get_user_stats",
        "description": "Get user's todo statistics",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    "search_todos": {
        "name": "search_todos",
        "description": "Search todos by content",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"}
            },
            "required": ["query"]
        }
    }
}
```

### 3. Conversation Manager

**File:** `backend/app/services/conversation_service.py`

**Purpose:** Manage conversation history and context for agent interactions

**Database Schema:**
```python
class Conversation(Base):
    id: UUID (PK)
    user_id: UUID (FK to users)
    title: str
    messages: JSON (Array of message objects)
    created_at: DateTime
    updated_at: DateTime
    metadata: JSON (Additional context)
```

**Key Operations:**
- Create conversation
- Add messages to conversation
- Retrieve conversation with context
- Update conversation metadata
- List user conversations
- Delete conversation
- Search conversations

### 4. Enhanced Agent Service

**File:** `backend/app/services/zai_agent_service.py`

**Purpose:** Orchestrate Z.AI LLM interactions with MCP tools

**Core Flow:**
```python
class ZAIAgentService:
    async def process_user_message(self, user_id, message, conversation_id=None)
    async def process_streaming_message(self, user_id, message, callback, conversation_id=None)
    async def get_conversation_context(self, conversation_id)
    async def execute_tool_call(self, tool_name, tool_args, user_id)
```

**Process:**
1. Retrieve conversation history (if conversation_id provided)
2. Build system prompt with user context and available tools
3. Call Z.AI chat completion with tools
4. Parse tool calls from response
5. Execute MCP tool functions
6. Format tool results for user
7. Save conversation to database
8. Return streaming response to frontend

### 5. Chat API Endpoint

**File:** `backend/app/api/routes/chat.py`

**Endpoints:**

```python
POST /api/v1/chat/send
- Send a single message
- Request: {message: str, conversation_id: Optional[str]}
- Response: {message: str, tool_calls: Optional[ToolCall]}

POST /api/v1/chat/stream
- Send message with streaming response
- Request: {message: str, conversation_id: Optional[str]}
- Response: Server-Sent Events (text/event-stream)

POST /api/v1/chat/conversations
- Create new conversation
- Request: {title: str}
- Response: {conversation_id: str}

GET /api/v1/chat/conversations
- List user's conversations
- Response: [Conversation]

GET /api/v1/chat/conversations/{conversation_id}
- Get conversation with full history
- Response: Conversation with messages

DELETE /api/v1/chat/conversations/{conversation_id}
- Delete conversation
- Response: {success: bool}
```

### 6. Agent Configuration

**File:** `backend/app/config.py` (Extended)

**New Settings:**
```python
ZAI_API_KEY: str = env_vars.get("ZAI_API_KEY", "")
ZAI_MODEL: str = env_vars.get("ZAI_MODEL", "glm-4.7")
ZAI_BASE_URL: str = env_vars.get("ZAI_BASE_URL", "https://api.z.ai/api/paas/v4/")
ZAI_TEMPERATURE: float = float(env_vars.get("ZAI_TEMPERATURE", "0.7"))
ZAI_MAX_TOKENS: int = int(env_vars.get("ZAI_MAX_TOKENS", "2000"))
ZAI_TIMEOUT: int = int(env_vars.get("ZAI_TIMEOUT", "30"))
AGENT_SYSTEM_PROMPT: str = env_vars.get("AGENT_SYSTEM_PROMPT", "")
ENABLE_CONVERSATION_MEMORY: bool = env_vars.get("ENABLE_CONVERSATION_MEMORY", "true").lower() == "true"
MAX_CONVERSATION_MESSAGES: int = int(env_vars.get("MAX_CONVERSATION_MESSAGES", "50"))
```

### 7. Schemas

**File:** `backend/app/schemas/chat.py`

**New Schemas:**
```python
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[datetime] = None

class ToolCall(BaseModel):
    name: str
    arguments: dict
    result: Optional[dict] = None

class ConversationCreate(BaseModel):
    title: str
    initial_message: Optional[str] = None

class ConversationResponse(BaseModel):
    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    messages: List[ChatMessage]

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    tool_calls: Optional[List[ToolCall]] = None
    conversation_id: Optional[str] = None
```

---

## System Prompts

### System Prompt Template

```python
SYSTEM_PROMPT = """
You are an intelligent todo assistant for the TODO Strands Agent application. 

Your capabilities:
- Create, read, update, and delete todo items
- Search and filter todos by various criteria
- Provide statistics and insights about task management
- Help users organize and prioritize their tasks

Available Tools:
{tool_descriptions}

Guidelines:
- Always confirm with the user before performing destructive actions (delete, update)
- Ask for clarification when requests are ambiguous
- Provide helpful suggestions for task prioritization
- Use natural, conversational language
- Be concise but thorough in your responses
- When showing lists, format them clearly with status indicators

Context:
You have access to the user's todo data through MCP tools.
Use this context to provide personalized assistance.
"""
```

---

## Database Changes

### New Tables

```sql
-- Conversations table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    messages JSONB NOT NULL DEFAULT '[]'::jsonb,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_created_at ON conversations(created_at DESC);
```

---

## MCP Tool Implementation

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant ZAI
    participant MCP

    User->>API: POST /chat/send
    API->>ZAI: Chat completion with tools
    ZAI->>MCP: Tool call request
    MCP->>API: Execute todo operation
    API->>MCP: Return operation result
    MCP->>ZAI: Tool result
    ZAI->>API: Formatted response
    API->>Frontend: Response with tool_calls
```

### Tool Result Formatting

```python
def format_tool_result(tool_name, result):
    """Format tool execution results for Z.AI"""
    return {
        "tool_name": tool_name,
        "status": "success" if result else "failed",
        "result": result,
        "message": f"Successfully {tool_name}" if result else f"Failed to {tool_name}"
    }
```

---

## Streaming Implementation

### Server-Sent Events

```python
from fastapi.responses import StreamingResponse

async def chat_stream(user_id: str, message: str):
    async def generate():
        # Call Z.AI with streaming
        stream = await zai_service.chat_with_stream(
            messages=conversation_history,
            tools=mcp_tools,
            callback=handle_stream_chunk
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield f"data: {json.dumps({'content': chunk.choices[0].delta.content})}\n\n"
            elif chunk.choices[0].delta.tool_calls:
                yield f"data: {json.dumps({'tool_calls': chunk.choices[0].delta.tool_calls})}\n\n"
        
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffer-Time": "0"
        }
    )
```

---

## Security Considerations

### 1. API Key Management
- Store Z.AI API key in environment variables
- Never log API keys
- Use different keys for development and production
- Implement key rotation strategy

### 2. Rate Limiting
```python
from slowapi import Request
from slowapi_limiter import Limiter

limiter = Limiter(key_func=lambda r: f"chat:{r.client.host}")

@router.post("/chat/send")
@limiter.limit("10/minute")
async def send_chat(request: Request, ...):
    # Rate limit: 10 requests per minute per IP
    pass
```

### 3. Input Validation
- Validate user messages for length and content
- Sanitize tool arguments
- Validate conversation IDs
- Check user permissions before tool execution

### 4. Error Handling
```python
class ZAIServiceError(Exception):
    """Base exception for Z.AI service errors"""
    pass

class ToolExecutionError(ZAIServiceError):
    """Exception raised when tool execution fails"""
    pass

try:
    result = await zai_service.chat_completion(...)
except ZAIServiceError as e:
    logger.error(f"Z.AI service error: {e}")
    raise HTTPException(status_code=500, detail=str(e))
```

---

## Frontend Integration

### Chat Interface Components

```typescript
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
  toolCalls?: ToolCall[];
}

interface ToolCall {
  name: string;
  arguments: Record<string, any>;
  result?: any;
}

interface Conversation {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messageCount: number;
}
```

### WebSocket vs HTTP Streaming

**Option A: Server-Sent Events (SSE)**
```typescript
const eventSource = new EventSource('/api/v1/chat/stream');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.content) {
    appendMessage(data.content);
  } else if (data.toolCalls) {
    handleToolCalls(data.toolCalls);
  } else if (data === '[DONE]') {
    eventSource.close();
  }
};
```

**Option B: HTTP Streaming with Fetch API**
```typescript
const response = await fetch('/api/v1/chat/stream', {
  method: 'POST',
  body: JSON.stringify({message, conversationId}),
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const {done, value} = await reader.read();
  if (done) break;
  
  const lines = decoder.decode(value).split('\n');
  for (const line of lines) {
    if (line.startsWith('data: ')) {
      const data = JSON.parse(line.slice(6));
      handleChunk(data);
    }
  }
}
```

---

## Implementation Phases

### Phase 1: Foundation (Priority 1)
- [ ] Install Z.AI SDK dependency
- [ ] Configure Z.AI API key in environment
- [ ] Create Z.AI service module
- [ ] Set up conversation database table
- [ ] Create MCP tool registry
- [ ] Implement basic chat endpoint

### Phase 2: Core Features (Priority 2)
- [ ] Implement conversation management service
- [ ] Create system prompt templates
- [ ] Implement tool calling logic
- [ ] Add streaming support
- [ ] Create chat API routes
- [ ] Update agent service to use Z.AI
- [ ] Implement error handling and logging

### Phase 3: Enhanced Features (Priority 3)
- [ ] Add conversation history retrieval
- [ ] Implement conversation search
- [ ] Add conversation metadata
- [ ] Implement tool result formatting
- [ ] Add rate limiting
- [ ] Create monitoring and metrics
- [ ] Add conversation export/import

### Phase 4: Frontend Integration (Priority 4)
- [ ] Design chat UI components
- [ ] Implement message display
- [ ] Add tool call visualization
- [ ] Create conversation management UI
- [ ] Add streaming support
- [ ] Implement real-time updates
- [ ] Add typing indicators

### Phase 5: Testing & Deployment (Priority 5)
- [ ] Write unit tests for Z.AI service
- [ ] Test tool calling with MCP
- [ ] Test streaming functionality
- [ ] Test conversation management
- [ ] Performance testing
- [ ] Security testing
- [ ] Deploy to production
- [ ] Monitor and optimize

---

## Configuration Examples

### Development Environment (.env)

```bash
# Z.AI Configuration
ZAI_API_KEY=your-zai-api-key
ZAI_MODEL=glm-4.7
ZAI_BASE_URL=https://api.z.ai/api/paas/v4/
ZAI_TEMPERATURE=0.7
ZAI_MAX_TOKENS=2000
ZAI_TIMEOUT=30

# Agent Configuration
AGENT_SYSTEM_PROMPT="You are a helpful todo assistant."
ENABLE_CONVERSATION_MEMORY=true
MAX_CONVERSATION_MESSAGES=50

# Rate Limiting
CHAT_RATE_LIMIT_PER_MINUTE=10
CHAT_RATE_LIMIT_PER_HOUR=100
```

### Production Environment

```bash
# Use production Z.AI endpoint
ZAI_BASE_URL=https://api.z.ai/api/paas/v4/

# Lower temperature for more deterministic responses
ZAI_TEMPERATURE=0.5

# Enable monitoring
ENABLE_MONITORING=true
LOG_LEVEL=INFO

# Use Redis for conversation storage (if scaling)
CONVERSATION_STORAGE_TYPE=database
REDIS_URL=redis://localhost:6379/0
```

---

## Monitoring & Observability

### Metrics to Track

1. **API Metrics**
   - Request count per endpoint
   - Average response time
   - Error rate
   - Token usage
   - Tool call success rate

2. **Agent Metrics**
   - Conversations created
   - Messages per conversation
   - Tool calls per type
   - Average conversation length

3. **User Metrics**
   - Active users
   - Messages per user
   - Feature usage patterns

### Logging Strategy

```python
import logging

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/zai_agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('zai_agent')

# Log key events
logger.info(f"Conversation {conversation_id} created by user {user_id}")
logger.info(f"Tool {tool_name} executed with result: {result}")
logger.error(f"Z.AI API error: {error}")
```

---

## Performance Optimization

### 1. Connection Pooling
```python
import httpx

# Configure connection pool for Z.AI client
http_client = httpx.AsyncClient(
    limits=httpx.Limits(
        max_keepalive_connections=20,
        max_connections=100,
        keepalive_expiry=30.0
    ),
    timeout=httpx.Timeout(30.0, connect=5.0)
)
```

### 2. Caching Strategy
```python
from functools import lru_cache
from datetime import timedelta

# Cache user statistics (5 minutes)
@lru_cache(maxsize=100, ttl=300)
async def get_user_stats_cached(user_id: str):
    return await get_user_stats(user_id)

# Cache tool definitions
@lru_cache(maxsize=10)
def get_mcp_tools():
    return MCP_TOOLS
```

### 3. Async Operations
- Use async/await for all Z.AI API calls
- Implement concurrent request handling
- Use background tasks for non-blocking operations
- Optimize database queries with indexes

---

## Testing Strategy

### Unit Tests

```python
# tests/test_zai_service.py
import pytest
from app.services.zai_service import ZAIService

@pytest.mark.asyncio
async def test_chat_completion():
    service = ZAIService()
    response = await service.chat_completion(
        messages=[{"role": "user", "content": "Hello"}]
    )
    assert response.message is not None

@pytest.mark.asyncio
async def test_tool_calling():
    service = ZAIService()
    response = await service.chat_completion(
        messages=[{"role": "user", "content": "Create a todo"}],
        tools=[create_todo_tool]
    )
    assert len(response.tool_calls) > 0
```

### Integration Tests

```python
# tests/test_agent_integration.py
import pytest
from fastapi.testclient import TestClient

def test_full_conversation_flow():
    client = TestClient(app)
    
    # Create conversation
    conv = client.post("/api/v1/chat/conversations", json={"title": "Test"})
    conv_id = conv.json()["id"]
    
    # Send message
    response = client.post(f"/api/v1/chat/send", json={
        "message": "Create a todo",
        "conversation_id": conv_id
    })
    
    # Verify tool call
    assert "tool_calls" in response.json()
    assert response.json()["tool_calls"][0]["name"] == "create_todo"
```

### Load Testing

```python
# Use locust for load testing
from locust import HttpUser, task, between

class ChatUser(HttpUser):
    def on_start(self):
        self.client.headers = {"Authorization": f"Bearer {self.token}"}

@task
def chat_conversation():
    conv = self.client.post("/api/v1/chat/conversations", json={"title": "Load Test"})
    with between(1, 5):
        self.client.post(f"/api/v1/chat/send", json={
            "message": "Test message",
            "conversation_id": conv["id"]
        })
```

---

## Deployment Checklist

### Pre-Deployment
- [ ] All environment variables configured
- [ ] Database migrations run
- [ ] API keys rotated and secured
- [ ] Rate limiting configured
- [ ] Monitoring and logging set up
- [ ] Error handling tested
- [ ] Performance optimized
- [ ] Security audit completed

### Post-Deployment
- [ ] Monitor API response times
- [ ] Track error rates
- [ ] Monitor Z.AI API costs
- [ ] Set up alerts for failures
- [ ] Regular security reviews
- [ ] Backup conversation data
- [ ] Update documentation

---

## Next Steps

1. Review and approve this architecture plan
2. Begin Phase 1 implementation (foundation)
3. Progress through each phase systematically
4. Test each component thoroughly
5. Deploy incrementally with monitoring

---

**Document Version:** 1.0  
**Last Updated:** 2025-12-28  
**Author:** Z.AI Integration Architecture Plan
