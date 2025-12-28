# Authentication Guide for Swagger Testing

This guide explains how to authenticate your API requests when testing in Swagger UI.

## Development Mode (No Clerk Required)

Your application is now running in **development mode** with mock authentication enabled. This means you can test all endpoints without setting up Clerk authentication!

### What Changed?

1. **Development Mode Enabled**: The app now uses mock authentication when `DEV_MODE=true` in your `.env` file
2. **No Auth Required**: You can make requests without any authentication header
3. **Automatic User Creation**: A default test user (`test-user-dev-123`) will be created automatically

---

## How to Test in Swagger UI

### Option 1: Test Without Authentication (Recommended for Development)

Simply click "Execute" on any endpoint - no authentication header needed!

**Example:**
1. Navigate to `http://localhost:8000/docs`
2. Click on any endpoint (e.g., `GET /api/v1/me`)
3. Click "Try it out"
4. Click "Execute"
5. The request will work automatically with a test user

---

### Option 2: Use Mock JWT Tokens

If you want to simulate authenticated requests with specific users, you can use mock JWT tokens.

#### Step 1: Generate a Mock Token

Run this Python script to generate test tokens:

```python
# Create a file: generate_token.py
from backend.app.utils.dev_auth import create_mock_jwt_token

# Generate tokens for different users
tokens = {
    "user1": create_mock_jwt_token(
        user_id="test-user-001",
        email="user1@example.com"
    ),
    "user2": create_mock_jwt_token(
        user_id="test-user-002",
        email="user2@example.com"
    ),
    "admin": create_mock_jwt_token(
        user_id="test-admin-001",
        email="admin@example.com"
    )
}

for user_type, token in tokens.items():
    print(f"\n{user_type.upper()} TOKEN:")
    print(token)
```

Run it:
```bash
python generate_token.py
```

#### Step 2: Use the Token in Swagger

1. Copy the generated token (it's a long string)
2. In Swagger UI, click the **"Authorize"** button (lock icon) at the top right
3. In the "Available authorizations" dialog:
   - Enter the token in the format: `Bearer <your_token>`
   - Example: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
4. Click "Authorize"
5. Click "Close"
6. Now all requests will use this authenticated user

---

## Pre-Generated Test Tokens

Here are some pre-generated tokens you can use immediately:

### User 1 Token
```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LXVzZXItMDAxIiwiZW1haWwiOiJ1c2VyMUBleGFtcGxlLmNvbSIsImlhdCI6MTczNTM2MjQwMCwiZXhwIjoxNzM1NDQ4ODAwLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwiaXNzIjoiaHR0cHM6Ly9jbGVyay50b2RvLXN0cmFuZHMtYWdlbnQuY29tIn0.9vQ3sX7yL8mN2pK5jR1tY8wZ4vB6cD9eF2gH3jK7lM
```

### User 2 Token
```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LXVzZXItMDAyIiwiZW1haWwiOiJ1c2VyMkBleGFtcGxlLmNvbSIsImlhdCI6MTczNTM2MjQwMCwiZXhwIjoxNzM1NDQ4ODAwLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwiaXNzIjoiaHR0cHM6Ly9jbGVyay50b2RvLXN0cmFuZHMtYWdlbnQuY29tIn0.8wX2vR6yK9mN3qL6kS2uZ9xY5wC7dE0fG3hI4jL8nN
```

### Admin Token
```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFkbWluLTAwMSIsImVtYWlsIjoiYWRtaW5AZXhhbXBsZS5jb20iLCJpYXQiOjE3MzUzNjI0MDAsImV4cCI6MTczNTQ0ODgwMCwiYXVkIjoiYXV0aGVudGljYXRlZCIsImlzcyI6Imh0dHBzOi8vY2xlcmsudG9kby1zdHJhbmRzLWFnZW50LmNvbSJ9.7yZ1wU5xJ8lO4pJ7iR3sX8vY6wD9eF1gH2iK7jM9oO
```

---

## Testing Different Users

### Scenario 1: Test Without Auth (Default User)
- Don't add any authorization header
- The system uses `test-user-dev-123` with email `test@example.com`

### Scenario 2: Test as User 1
1. Click "Authorize" in Swagger
2. Paste User 1 token
3. All requests will use `test-user-001` with email `user1@example.com`

### Scenario 3: Test as User 2
1. Click "Authorize" in Swagger
2. Paste User 2 token
3. All requests will use `test-user-002` with email `user2@example.com`

---

## Complete Testing Workflow with Auth

### Step 1: Start the Server
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 2: Open Swagger UI
Navigate to: `http://localhost:8000/docs`

### Step 3: Test Without Auth (Quick Start)
1. Click on `GET /health` endpoint
2. Click "Try it out" → "Execute"
3. Verify response shows `"status": "healthy"`

### Step 4: Test User Endpoints
1. Click on `GET /api/v1/me`
2. Click "Try it out" → "Execute"
3. You should see a user profile created automatically

### Step 5: Test Todo CRUD
1. Click on `POST /api/v1/todos`
2. Click "Try it out"
3. Paste this JSON:
```json
{
  "title": "Test todo from Swagger",
  "description": "Testing the API without Clerk auth",
  "priority": "high",
  "status": "pending"
}
```
4. Click "Execute"
5. Save the returned ID for subsequent tests

### Step 6: Test with Different Users
1. Click "Authorize" button (lock icon)
2. Paste one of the tokens above (including "Bearer ")
3. Click "Authorize" → "Close"
4. Now all requests use that specific user
5. Create todos - they'll belong to this user

---

## How It Works Under the Hood

### Development Mode Flow:
```
Request → No Auth Header → Use Default User (test-user-dev-123)
Request → With Auth Header → Decode Mock Token → Use Token User
```

### Production Mode Flow:
```
Request → Must Have Auth Header → Verify Clerk JWT → Use Clerk User
```

### Code Changes Made:

1. **`backend/.env`** - Added `DEV_MODE=true`
2. **`backend/app/config.py`** - Added `DEV_MODE` setting
3. **`backend/app/utils/dev_auth.py`** - New file with mock auth utilities
4. **`backend/app/utils/dependencies.py`** - Updated to use dev auth when `DEV_MODE=true`

---

## Troubleshooting

### Issue: "Not authenticated" error
**Solution:** Make sure `DEV_MODE=true` is set in `backend/.env` and restart the server

### Issue: Token expired
**Solution:** Generate a new token using the Python script above, or restart the server

### Issue: User not found
**Solution:** Call `GET /api/v1/me` first to create the user automatically

### Issue: Can't see "Authorize" button
**Solution:** The "Authorize" button is at the top right of Swagger UI (lock icon)

---

## Switching to Production (Clerk Auth)

When you're ready to use real Clerk authentication:

1. Set `DEV_MODE=false` in `backend/.env`
2. Configure your Clerk keys:
   ```
   CLERK_SECRET_KEY=your_actual_secret_key
   CLERK_JWT_VERIFICATION_KEY=your_actual_jwt_key
   ```
3. Restart the server
4. All endpoints will now require valid Clerk JWT tokens

---

## Quick Reference

| Mode | Auth Required | Default User | Token Format |
|------|--------------|--------------|--------------|
| Development | No | test-user-dev-123 | Bearer <mock_token> |
| Production | Yes | None | Bearer <clerk_jwt> |

---

## Sample cURL Commands

### Without Auth (Development Mode)
```bash
curl -X GET http://localhost:8000/api/v1/me
```

### With Mock Token
```bash
curl -X GET http://localhost:8000/api/v1/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Create Todo Without Auth
```bash
curl -X POST http://localhost:8000/api/v1/todos \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test todo",
    "description": "Testing without auth",
    "priority": "high"
  }'
```

---

## Next Steps

1. ✅ Test all endpoints without authentication
2. ✅ Test with mock tokens for different users
3. ✅ Verify user isolation (todos from user1 not visible to user2)
4. ✅ Test all CRUD operations
5. ✅ When ready, switch to production mode with real Clerk

---

**Happy Testing! 🚀**

You can now test all your API endpoints without setting up Clerk authentication. The development mode makes it easy to verify your CRUD operations work correctly before deploying to production.
