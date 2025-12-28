# TODO Strands Agent Backend

AI-powered todo application with FastAPI, Neon Database, and Clerk authentication.

## Project Overview

This is the backend API for an AI-powered todo application that provides:
- RESTful API for todo management
- User authentication via Clerk
- Multi-tenant data isolation
- Async PostgreSQL database operations
- Ready for AI agent integration

## Tech Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM
- **AsyncPG** - Async PostgreSQL driver
- **Pydantic** - Data validation using Python type annotations
- **Clerk** - Authentication and user management
- **Neon Database** - Serverless PostgreSQL database
- **UV** - Fast Python package manager

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection and session
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── todo.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── todo.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/          # API endpoints
│   │       ├── __init__.py
│   │       ├── health.py
│   │       ├── users.py
│   │       └── todos.py
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   └── todo_service.py
│   ├── utils/               # Utilities
│   │   ├── __init__.py
│   │   └── dependencies.py  # Auth dependencies
│   ├── agent/               # AI agent (future)
│   │   ├── __init__.py
│   │   ├── strands_agent.py
│   │   └── tools/
│   ├── middleware/          # Custom middleware (future)
│   │   └── __init__.py
│   └── tests/               # Tests (future)
├── .env                    # Environment variables
├── .env.example           # Environment variables template
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.13+
- UV package manager
- Neon Database account
- Clerk account

### Installation

1. **Install UV** (if not already installed):
   ```bash
   # On Windows with PowerShell
   irm https://astral.sh/uv/install.ps1 | iex
   
   # On Linux/Mac
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clone the repository and navigate to the project**:
   ```bash
   cd TODO-STRANDS-AGENT
   ```

3. **Install dependencies**:
   ```bash
   uv sync
   ```

4. **Set up environment variables**:
   ```bash
   cp backend/.env.example backend/.env
   ```
   
   Edit `backend/.env` and fill in your credentials:
   ```env
   # Database
   DATABASE_URL=postgresql+asyncpg://user:password@ep-xxx.region.aws.neon.tech/tododb?sslmode=require
   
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
   API_V1_PREFIX=/api/v1
   ```

### Clerk Setup

1. Create a Clerk account at https://clerk.com
2. Create a new application
3. Get your API keys from the Clerk dashboard
4. Configure JWT templates in Clerk
5. Add your frontend URLs to Clerk's allowed origins

### Neon Database Setup

1. Create a Neon account at https://neon.tech
2. Create a new project
3. Get your connection string from the Neon dashboard
4. Update `DATABASE_URL` in your `.env` file

## Running Locally

### Start the development server:

```bash
uv run uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Or using the main.py script:

```bash
uv run python backend/app/main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health
- `GET /health` - Health check endpoint

### Users (Requires Clerk JWT)
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update current user profile
- `GET /api/v1/users/me/stats` - Get user's todo statistics

### Todos (Requires Clerk JWT)
- `POST /api/v1/todos` - Create a new todo
- `GET /api/v1/todos` - List user's todos (with filters and pagination)
- `GET /api/v1/todos/{id}` - Get a single todo
- `PUT /api/v1/todos/{id}` - Update a todo
- `DELETE /api/v1/todos/{id}` - Delete a todo
- `POST /api/v1/todos/bulk` - Perform bulk operations
- `GET /api/v1/todos/search` - Full-text search in todos

### Authentication

All protected endpoints require a Clerk JWT token in the Authorization header:

```
Authorization: Bearer <your_clerk_jwt_token>
```

## Database Models

### User
- `id` (UUID, primary key)
- `clerk_user_id` (String, unique, indexed)
- `email` (String, unique)
- `first_name` (String, optional)
- `last_name` (String, optional)
- `image_url` (String, optional)
- `created_at` (DateTime)
- `updated_at` (DateTime)
- `last_sync_at` (DateTime)
- `metadata` (JSON, optional)

### Todo
- `id` (UUID, primary key)
- `user_id` (UUID, foreign key to User, indexed)
- `title` (String, required)
- `description` (Text, optional)
- `status` (Enum: pending, in_progress, completed)
- `priority` (Enum: low, medium, high)
- `due_date` (DateTime, optional)
- `created_at` (DateTime)
- `updated_at` (DateTime)
- `completed_at` (DateTime, optional)
- `tags` (ARRAY, optional)
- `created_by_agent` (Boolean)
- `agent_metadata` (ARRAY, optional)

## Development

### Code Style

The project follows PEP 8 style guidelines. Use type hints throughout the codebase.

### Testing

Tests will be added in the `backend/tests/` directory.

### Adding New Features

1. Create/modify models in `backend/app/models/`
2. Create/modify schemas in `backend/app/schemas/`
3. Implement business logic in `backend/app/services/`
4. Add API routes in `backend/app/api/routes/`
5. Update documentation

## Future Enhancements

- AI agent integration with Strands AI
- MCP server for tool integration
- WebSocket support for real-time updates
- Clerk webhook handlers
- Comprehensive test suite
- Rate limiting
- Audit logging
- Performance monitoring

## Troubleshooting

### Database Connection Issues

If you encounter database connection issues:
1. Verify your `DATABASE_URL` in `.env`
2. Ensure SSL mode is enabled for Neon (`sslmode=require`)
3. Check your network connectivity

### Clerk Authentication Issues

If authentication fails:
1. Verify your Clerk keys in `.env`
2. Ensure your JWT verification key is correct
3. Check that the token is not expired
4. Verify the issuer and audience in the JWT

## License

This project is licensed under the MIT License.
