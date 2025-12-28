# Quick Start Guide - Testing the API

This guide will help you quickly test all the API endpoints using Swagger UI.

## Step 1: Start the Server

### Option A: Using the script (Linux/Mac)
```bash
cd backend
chmod +x start_server.sh
./start_server.sh
```

### Option B: Manual start (Windows/Linux/Mac)
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Option C: Using uv (recommended)
```bash
cd backend
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Step 2: Open Swagger UI

Once the server is running, open your browser and navigate to:
```
http://localhost:8000/docs
```

## Step 3: Test Authentication

### 3.1 Signup a New User

1. In Swagger UI, find `POST /api/v1/auth/signup`
2. Click "Try it out"
3. Paste this JSON:
```json
{
  "email": "test@example.com",
  "password": "password123",
  "first_name": "Test",
  "last_name": "User"
}
```
4. Click "Execute"
5. **Important:** Copy the `access_token` from the response

### 3.2 Authorize in Swagger

1. Click the 🔒 (lock) icon at the top right of Swagger UI
2. In the dialog, paste: `Bearer <your_access_token>`
   - Example: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
3. Click "Authorize"
4. Click "Close"

Now you're authenticated! All requests will use your access token.

## Step 4: Test CRUD Operations

### 4.1 Create a Todo

1. Find `POST /api/v1/todos`
2. Click "Try it out"
3. Paste:
```json
{
  "title": "My first todo",
  "description": "Testing the API",
  "priority": "high",
  "status": "pending"
}
```
4. Click "Execute"
5. **Save the `id`** from the response (e.g., `550e8400-e29b-41d4-a716-446655440001`)

### 4.2 List All Todos

1. Find `GET /api/v1/todos`
2. Click "Try it out"
3. Click "Execute"
4. You should see your created todo

### 4.3 Get a Specific Todo

1. Find `GET /api/v1/todos/{todo_id}`
2. Click "Try it out"
3. Enter the todo ID you saved from step 4.1
4. Click "Execute"

### 4.4 Update a Todo

1. Find `PUT /api/v1/todos/{todo_id}`
2. Click "Try it out"
3. Enter the todo ID
4. Paste:
```json
{
  "status": "in_progress",
  "description": "Updated description"
}
```
5. Click "Execute"

### 4.5 Delete a Todo

1. Find `DELETE /api/v1/todos/{todo_id}`
2. Click "Try it out"
3. Enter the todo ID
4. Click "Execute"

## Step 5: Test User Endpoints

### 5.1 Get Your Profile

1. Find `GET /api/v1/me`
2. Click "Try it out"
3. Click "Execute"

### 5.2 Update Your Profile

1. Find `PUT /api/v1/me`
2. Click "Try it out"
3. Paste:
```json
{
  "first_name": "Updated",
  "last_name": "Name"
}
```
4. Click "Execute"

### 5.3 Get Your Statistics

1. Find `GET /api/v1/me/stats`
2. Click "Try it out"
3. Click "Execute"

## Step 6: Test More Users (Optional)

### 6.1 Signup Another User

Use a different email:
```json
{
  "email": "user2@example.com",
  "password": "password123",
  "first_name": "User",
  "last_name": "Two"
}
```

### 6.2 Login as User 2

1. Find `POST /api/v1/auth/login`
2. Click "Try it out"
3. Paste:
```json
{
  "email": "user2@example.com",
  "password": "password123"
}
```
4. Copy the new `access_token`
5. Click 🔒 and update the authorization with the new token
6. Create todos - they will belong to User 2 only

### 6.3 Verify Data Isolation

1. Create todos as User 1
2. Logout (remove token from authorization)
3. Login as User 2
4. List todos - you should only see User 2's todos

## Step 7: Test Advanced Features

### 7.1 Bulk Operations

Create multiple todos first, then:

1. Find `POST /api/v1/todos/bulk`
2. Click "Try it out"
3. Paste:
```json
{
  "action": "mark_complete",
  "todo_ids": [
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002"
  ]
}
```
4. Click "Execute

### 7.2 Search Todos

1. Find `GET /api/v1/todos/search`
2. Click "Try it out"
3. Enter a search term: `test`
4. Click "Execute"

### 7.3 Filter Todos

1. Find `GET /api/v1/todos`
2. Click "Try it out"
3. Set filters:
   - status: `pending`
   - priority: `high`
   - page: `1`
   - page_size: `10`
4. Click "Execute"

## Step 8: Test Password Management

### 8.1 Change Password

1. Find `POST /api/v1/auth/change-password`
2. Click "Try it out"
3. Paste:
```json
{
  "old_password": "password123",
  "new_password": "newpassword456"
}
```
4. Click "Execute"

### 8.2 Login with New Password

1. Find `POST /api/v1/auth/login`
2. Login with your email and new password

## Step 9: Test Logout

1. Find `POST /api/v1/auth/logout`
2. Click "Try it out"
3. Click "Execute"

## Common Issues & Solutions

### Issue: "User with this email already exists"
**Solution:** Use a different email address

### Issue: "Invalid email or password"
**Solution:** Check your credentials carefully

### Issue: "Not authenticated"
**Solution:** Make sure you've clicked the 🔒 button and entered `Bearer <token>`

### Issue: Token expired
**Solution:** Login again to get a new token

### Issue: Can't see todos
**Solution:** Make sure you're logged in as the correct user (check the authorization token)

## Testing Checklist

Use this checklist to verify everything works:

- [ ] Server starts successfully
- [ ] Swagger UI loads at http://localhost:8000/docs
- [ ] Signup creates a new user
- [ ] Login returns an access token
- [ ] Authorization works in Swagger UI
- [ ] Can create a todo
- [ ] Can list todos
- [ ] Can get a specific todo
- [ ] Can update a todo
- [ ] Can delete a todo
- [ ] Can get user profile
- [ ] Can update user profile
- [ ] Can get user statistics
- [ ] Bulk operations work
- [ ] Search works
- [ ] Filtering works
- [ ] Password change works
- [ ] Logout works
- [ ] Data isolation between users works

## Next Steps

After completing all tests:

1. ✅ Review the API documentation in Swagger UI
2. ✅ Read the detailed testing guides:
   - [`AUTH_API_TESTING_GUIDE.md`](AUTH_API_TESTING_GUIDE.md)
   - [`SWAGGER_TEST_GUIDE.md`](../docs/SWAGGER_TEST_GUIDE.md)
3. ✅ Start building your frontend
4. ✅ Integrate with the API

## API Endpoints Summary

### Authentication
- `POST /api/v1/auth/signup` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/change-password` - Change password
- `POST /api/v1/auth/logout` - Logout user

### Users
- `GET /api/v1/me` - Get current user
- `PUT /api/v1/me` - Update current user
- `GET /api/v1/me/stats` - Get user statistics

### Todos
- `POST /api/v1/todos` - Create todo
- `GET /api/v1/todos` - List todos (with filters)
- `GET /api/v1/todos/{todo_id}` - Get specific todo
- `PUT /api/v1/todos/{todo_id}` - Update todo
- `DELETE /api/v1/todos/{todo_id}` - Delete todo
- `POST /api/v1/todos/bulk` - Bulk operations
- `GET /api/v1/todos/search` - Search todos

### Health
- `GET /health` - Check database connection

---

**Happy Testing! 🚀**

If you encounter any issues, check the detailed guides or review the error messages in Swagger UI.
