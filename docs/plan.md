 # strictly only use uv for project initialisation , package management and running the files 

 # strictly only use uv for project initialisation , package management and running the files 

Building a FastAPI backend for an AI-powered todo application using:

Strands AI Framework for agent capabilities
Neon Database (serverless Postgres) for data persistence
Clerk for authentication and user management
MCP (Model Context Protocol) server for tool integration
FastAPI for REST API endpoints
Phase 1: Project Setup & Infrastructure1.1 Initialize Project Structure
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── todo.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── todo.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── todos.py
│   │       ├── agent.py
│   │       └── users.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── todo_service.py
│   │   └── agent_service.py
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── strands_agent.py
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── todo_tools.py
│   │       └── mcp_server.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── clerk_auth.py
│   └── utils/
│       ├── __init__.py
│       ├── dependencies.py
│       └── clerk_client.py
├── tests/
├── .env
├── requirements.txt
└── README.md1.2 Install Dependencies
Create requirements.txt:
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
psycopg2-binary==2.9.9
alembic==1.13.1
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
strands-ai==<latest-version>
anthropic==<latest-version>
mcp==<latest-version>
clerk-backend-api==0.2.0
httpx==0.26.0
python-jose[cryptography]==3.3.0
PyJWT==2.8.01.3 Environment Configuration
Create .env file structure:
# Database
DATABASE_URL=postgresql://user:password@neon-host/dbname?sslmode=require

# Clerk Authentication
CLERK_SECRET_KEY=sk_test_xxxxx
CLERK_PUBLISHABLE_KEY=pk_test_xxxxx
CLERK_JWT_VERIFICATION_KEY=your_jwt_key
CLERK_API_URL=https://api.clerk.com/v1

# AI & Agent
ANTHROPIC_API_KEY=your_api_key

# Application
APP_ENV=development
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
API_V1_PREFIX=/api/v1Phase 2: Authentication Setup (Clerk Integration)2.1 Clerk Client Setup
File: app/utils/clerk_client.py
python# Initialize Clerk client
# Functions to implement:
- initialize_clerk() - Setup Clerk SDK
- verify_jwt_token(token) - Verify JWT from Clerk
- get_user_from_clerk(user_id) - Fetch user from Clerk
- sync_user_to_db(clerk_user) - Sync Clerk user to local DB2.2 Authentication Middleware
File: app/middleware/clerk_auth.py
python# Clerk authentication middleware
# Functions to implement:
- ClerkAuthMiddleware - Main middleware class
- verify_token(authorization_header) - Extract and verify token
- get_current_user(token) - Get user from token
- require_auth() - Dependency for protected routes
- optional_auth() - Dependency for optional auth2.3 Authentication Dependencies
File: app/utils/dependencies.py
python# FastAPI dependencies for auth
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Dependencies to create:
- get_current_user_id() - Extract user ID from JWT
- get_current_user() - Get full user object
- verify_user_owns_resource() - Authorization checkPhase 3: Database Layer with Multi-tenancy3.1 Setup Neon Database Connection
File: app/database.py
python# Neon-optimized connection setup
- Create SQLAlchemy engine with SSL mode required
- Configure connection pooling for serverless:
  * pool_size=5
  * max_overflow=10
  * pool_pre_ping=True
  * pool_recycle=300
- Setup async session if needed
- Create Base for declarative models3.2 User Model
File: app/models/user.py
python# User model (synced with Clerk)
Fields:
- id (UUID, primary key)
- clerk_user_id (String, unique, indexed)
- email (String, unique)
- first_name (String, optional)
- last_name (String, optional)
- image_url (String, optional)
- created_at (DateTime, auto)
- updated_at (DateTime, auto)
- last_sync_at (DateTime)
- metadata (JSON, optional)

# Relationship:
- todos (one-to-many with Todo)3.3 Todo Model
File: app/models/todo.py
python# Todo model with user ownership
Fields:
- id (UUID, primary key)
- user_id (UUID, foreign key to User, indexed)
- title (String, required)
- description (Text, optional)
- status (Enum: pending, in_progress, completed)
- priority (Enum: low, medium, high)
- due_date (DateTime, optional)
- created_at (DateTime, auto)
- updated_at (DateTime, auto)
- completed_at (DateTime, optional)
- tags (ARRAY or JSON field)
- created_by_agent (Boolean, default False)
- agent_metadata (JSON, optional)

# Relationship:
- user (many-to-one with User)

# Indexes:
- user_id
- status
- due_date
- created_at
- composite (user_id, status)3.4 Database Migration Setup
bash# Initialize Alembic
alembic init alembic

# Create migrations:
1. Initial migration - users table
2. Todos table with foreign key
3. Indexes for performanceMigration files to create:

001_create_users_table.py
002_create_todos_table.py
003_add_indexes.py
Phase 4: API Layer (CRUD Operations with Auth)4.1 Pydantic Schemas
File: app/schemas/user.py
python- UserBase - base user schema
- UserCreate - for user creation/sync
- UserResponse - for API responses
- UserUpdate - for profile updatesFile: app/schemas/todo.py
python- TodoBase - base schema with common fields
- TodoCreate - schema for creating todos (no user_id, from auth)
- TodoUpdate - schema for updating todos
- TodoResponse - schema with user info
- TodoList - list with pagination metadata
- TodoFilters - filtering options4.2 User Service Layer
File: app/services/user_service.py
python# User management service
Functions:
- get_or_create_user(clerk_user_id) - Sync user from Clerk
- get_user_by_clerk_id(clerk_user_id) - Retrieve user
- update_user(user_id, update_data) - Update user profile
- sync_user_from_clerk(clerk_user_id) - Force sync with Clerk
- get_user_stats(user_id) - Get user's todo statistics4.3 Todo Service Layer (Multi-tenant)
File: app/services/todo_service.py
python# CRUD operations with user isolation
Functions:
- create_todo(user_id, todo_data) - Create new todo for user
- get_todo(user_id, todo_id) - Retrieve with ownership check
- list_todos(user_id, filters, pagination) - List user's todos
- update_todo(user_id, todo_id, update_data) - Update with auth
- delete_todo(user_id, todo_id) - Delete with auth
- bulk_operations(user_id, operations) - Batch operations
- get_user_statistics(user_id) - Todo stats for user
- search_todos(user_id, query) - Full-text search4.4 REST API Endpoints with AuthenticationFile: app/api/routes/users.py
GET    /api/v1/users/me              - Get current user profile
PUT    /api/v1/users/me              - Update current user
GET    /api/v1/users/me/stats        - Get user's todo statistics
POST   /api/v1/users/sync            - Force sync with ClerkFile: app/api/routes/todos.py
# All routes require authentication via Clerk JWT

POST   /api/v1/todos                 - Create todo (user from JWT)
GET    /api/v1/todos                 - List user's todos (with filters)
GET    /api/v1/todos/{id}            - Get single todo (ownership check)
PUT    /api/v1/todos/{id}            - Update todo (ownership check)
DELETE /api/v1/todos/{id}            - Delete todo (ownership check)
PATCH  /api/v1/todos/{id}            - Partial update (ownership check)
POST   /api/v1/todos/bulk            - Bulk operations
GET    /api/v1/todos/search          - Search todosQuery Parameters for GET /api/v1/todos:
- status: filter by status
- priority: filter by priority
- tags: filter by tags
- due_date_from: filter by due date range
- due_date_to: filter by due date range
- search: search in title/description
- page: pagination
- page_size: items per page
- sort_by: field to sort by
- sort_order: asc/descPhase 5: Strands AI Agent Integration (User-Scoped)5.1 Agent Configuration
File: app/agent/strands_agent.py
python# User-specific agent instances
Functions:
- initialize_agent(user_id) - Create agent for user
- get_agent_context(user_id) - Load user's todos context
- configure_system_prompt(user_context) - Personalized prompt
- get_agent_instance(user_id) - Retrieve or create agent

System Prompt should include:
- User's todo statistics
- Recent activity patterns
- User preferences
- Current date/time context5.2 MCP Tool Definitions (User-Scoped)
File: app/agent/tools/todo_tools.py
python# All tools must receive user_id for data isolation

Tools to implement:
1. create_todo_tool(user_id, title, description, priority, due_date, tags)
   - Agent can create todos for the authenticated user
   
2. list_todos_tool(user_id, filters)
   - Agent can query user's todos with filters
   
3. update_todo_tool(user_id, todo_id, updates)
   - Agent can modify user's todos
   
4. delete_todo_tool(user_id, todo_id)
   - Agent can remove user's todos
   
5. search_todos_tool(user_id, query)
   - Agent can search user's todos by keywords
   
6. analyze_todos_tool(user_id)
   - Agent provides insights on user's productivity
   - Overdue tasks, completion rates, etc.
   
7. prioritize_todos_tool(user_id)
   - Agent suggests priority ordering
   - Based on due dates, current workload
   
8. schedule_todos_tool(user_id, preferences)
   - Agent suggests optimal scheduling
   - Considers due dates, priorities, user patterns
   
9. get_statistics_tool(user_id)
   - Agent can retrieve user's productivity stats
   
10. suggest_tasks_tool(user_id)
    - Agent can suggest new tasks based on patterns5.3 MCP Server Setup
File: app/agent/tools/mcp_server.py
python# MCP server with user context
Functions:
- initialize_mcp_server() - Setup MCP server
- register_tools() - Register all todo tools
- execute_tool(tool_name, user_id, params) - Execute with user context
- validate_user_access(user_id, resource_id) - Authorization check
- log_agent_action(user_id, action, params) - Audit trail

Security:
- All tool executions must validate user_id
- Prevent cross-user data access
- Rate limiting per user
- Audit logging for all agent actions5.4 Agent Service Layer
File: app/services/agent_service.py
python# User-specific agent interactions
Functions:
- process_user_message(user_id, message, conversation_history)
  * Handle user queries with context
  * Return agent response and actions taken
  
- execute_agent_action(user_id, action, params)
  * Execute specific action with confirmation
  * Return result and updated state
  
- get_agent_suggestions(user_id)
  * Proactive suggestions based on user's todos
  * Smart reminders, priority suggestions
  
- explain_action(user_id, action_id)
  * Explain what agent did and why
  * Transparency for user trust
  
- get_conversation_history(user_id, limit)
  * Retrieve past agent interactions
  
- analyze_productivity(user_id, time_range)
  * AI-powered productivity insights
  * Trends, patterns, recommendationsPhase 6: Agent API Endpoints (Protected)6.1 Agent Interaction Routes
File: app/api/routes/agent.py
# All routes require Clerk JWT authentication

POST   /api/v1/agent/chat
       - Chat with agent (user_id from JWT)
       - Body: { message, conversation_id? }
       - Returns: { response, actions_taken, conversation_id }

POST   /api/v1/agent/execute
       - Execute specific agent action
       - Body: { action, params, confirm? }
       - Returns: { result, affected_todos }

GET    /api/v1/agent/suggestions
       - Get proactive suggestions for current user
       - Returns: { suggestions: [{ type, priority, message, actions }] }

GET    /api/v1/agent/capabilities
       - List what agent can do
       - Returns: { capabilities: [...] }

POST   /api/v1/agent/feedback
       - Provide feedback on agent action
       - Body: { action_id, rating, comment }
       - Returns: { success: true }

GET    /api/v1/agent/history
       - Get conversation history
       - Query: page, page_size
       - Returns: paginated conversation history

GET    /api/v1/agent/insights
       - Get AI-powered productivity insights
       - Query: time_range (week, month, all)
       - Returns: { insights, trends, recommendations }6.2 WebSocket Support for Real-time Agent Chat
File: app/api/routes/agent.py (add WebSocket endpoint)
python@router.websocket("/ws/agent/chat")
async def agent_chat_websocket(websocket: WebSocket, token: str)
    # Verify Clerk JWT from query param
    # Establish WebSocket connection
    # Stream agent responses in real-time
    # Handle user messages
    # Maintain conversation contextPhase 7: Application Configuration & Security7.1 Main Application Setup
File: app/main.py
python# FastAPI application with Clerk integration

Setup:
- Initialize FastAPI app
- Configure CORS middleware (Clerk frontend origins)
- Add Clerk authentication middleware
- Setup exception handlers
- Include API routers (with prefix)
- Add startup events:
  * Initialize database connection
  * Verify Clerk configuration
  * Initialize MCP server
  * Setup agent framework
- Add shutdown events:
  * Close database connections
  * Cleanup agent resources
- Configure logging
- Add health check endpoint
- Add Clerk webhook endpoint for user sync7.2 Configuration Management
File: app/config.py
python# Pydantic Settings for configuration
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Clerk
    CLERK_SECRET_KEY: str
    CLERK_PUBLISHABLE_KEY: str
    CLERK_JWT_VERIFICATION_KEY: str
    CLERK_API_URL: str
    
    # AI
    ANTHROPIC_API_KEY: str
    
    # App
    APP_ENV: str
    CORS_ORIGINS: list[str]
    API_V1_PREFIX: str
    
    # Security
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"7.3 Clerk Webhook Handler
File: app/api/routes/webhooks.py
python# Handle Clerk webhooks for user sync

POST /api/v1/webhooks/clerk
    - Verify webhook signature
    - Handle events:
      * user.created - Create user in DB
      * user.updated - Update user in DB
      * user.deleted - Soft delete or anonymize user data
    - Return 200 OKPhase 8: Security & Authorization8.1 Security Measures
python# Implement throughout the application:

1. JWT Verification:
   - Verify Clerk JWT on every protected endpoint
   - Validate token expiration
   - Check token signature

2. User Data Isolation:
   - All queries filtered by user_id
   - Ownership verification for all operations
   - Prevent cross-user data access

3. Input Validation:
   - Pydantic schemas for all inputs
   - Sanitize user input for SQL injection
   - Validate agent-generated content

4. Rate Limiting:
   - Per-user rate limits on agent endpoints
   - Global rate limits on public endpoints
   - Use middleware or Redis for tracking

5. Audit Logging:
   - Log all agent actions
   - Track user activity
   - Security event logging8.2 Authorization Helpers
File: app/utils/dependencies.py
python# Authorization dependencies

async def verify_todo_ownership(
    todo_id: UUID,
    current_user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> Todo:
    # Verify user owns the todo
    # Raise 403 if not
    # Return todo if authorizedPhase 9: Testing Strategy9.1 Unit Tests
tests/
├── test_models/
│   ├── test_user.py
│   └── test_todo.py
├── test_services/
│   ├── test_user_service.py
│   ├── test_todo_service.py
│   └── test_agent_service.py
├── test_auth/
│   ├── test_clerk_middleware.py
│   └── test_dependencies.py
└── test_agent/
    ├── test_tools.py
    └── test_mcp_server.pyTest Coverage:

Database models and relationships
Service layer CRUD operations
Authentication and authorization
Agent tool execution
MCP server integration
Multi-tenancy isolation
9.2 Integration Tests
python# Test complete user flows:
1. User signup → Clerk webhook → User created in DB
2. Authenticated request → JWT verify → CRUD operation
3. Agent chat → Tool execution → Database update
4. Cross-user access attempts → 403 Forbidden9.3 Mock Clerk for Testing
python# Create mock Clerk JWT tokens for testing
# Mock Clerk API responses
# Test without actual Clerk connectionPhase 10: API Documentation10.1 OpenAPI/Swagger Docs

FastAPI automatic docs at /docs
Add detailed descriptions for each endpoint
Document authentication requirements
Include request/response examples
Add tags for organization:

Authentication
Todos
Agent
Users
Webhooks


10.2 Additional Documentation
Create README.md with:

Project overview
Setup instructions
Environment variables
Clerk setup guide
Neon database setup
Running locally
API endpoints overview
Agent capabilities
Testing instructions
Phase 11: Deployment Preparation11.1 Production Checklist
✓ Environment variables secured
✓ Database connection pooling optimized for Neon
✓ Clerk JWT verification working
✓ CORS configured for production frontend
✓ Error handling and logging
✓ Health check endpoint
✓ Rate limiting enabled
✓ SSL/TLS enforced for Neon
✓ Clerk webhook endpoint secured
✓ Agent tools tested and validated11.2 Health & Monitoring
File: app/api/routes/health.py
pythonGET /health
    - Check database connection
    - Check Clerk API connectivity
    - Check agent framework status
    - Return: { status, database, clerk, agent, timestamp }11.3 Environment-Specific Settings
python# Development
- Debug mode ON
- Detailed error messages
- Local Clerk development keys

# Production
- Debug mode OFF
- Generic error messages
- Production Clerk keys
- Connection pooling optimized
- Monitoring and logging