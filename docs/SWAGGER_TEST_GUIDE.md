# Swagger API Testing Guide

This guide provides all the content you need to test your CRUD API endpoints in Swagger documentation.

## Access Swagger UI

Start your backend server and navigate to:
```
http://localhost:8000/docs
```

## Authentication Setup

Your application now has **built-in JWT authentication** with signup and login endpoints!

### Method 1: Signup and Get Access Token (Recommended)

**Step 1: Signup a New User**
```
POST /api/v1/auth/signup
{
  "email": "test@example.com",
  "password": "password123",
  "first_name": "Test",
  "last_name": "User"
}
```

**Step 2: Copy the Access Token**
From the response, copy the `access_token` value.

**Step 3: Authorize in Swagger**
1. Click the **"Authorize"** button (🔒 lock icon) at the top right
2. Enter: `Bearer <your_access_token>`
3. Click "Authorize" → "Close"

**Step 4: Test All Endpoints**
Now you can access all protected endpoints!

### Method 2: Login with Existing User

If you already have an account:
```
POST /api/v1/auth/login
{
  "email": "test@example.com",
  "password": "password123"
}
```

Copy the `access_token` and authorize in Swagger as above.

### Complete Auth Guide

For detailed authentication instructions, see [`AUTH_API_TESTING_GUIDE.md`](../backend/AUTH_API_TESTING_GUIDE.md:1)

---

## Authentication Endpoints

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/v1/auth/signup` | POST | Register new user | No |
| `/api/v1/auth/login` | POST | Login existing user | No |
| `/api/v1/auth/refresh` | POST | Refresh access token | No |
| `/api/v1/auth/change-password` | POST | Change password | Yes |
| `/api/v1/auth/logout` | POST | Logout user | Yes |

---

## 1. Database Connection Test

### Health Check Endpoint

**Endpoint:** `GET /health`

**Purpose:** Verify database connection and system status

**No request body required**

**Expected Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "clerk": "configured",
  "agent": "ready",
  "timestamp": "2025-12-28T04:21:00.000Z"
}
```

**Test Steps:**
1. Click on `GET /health` endpoint
2. Click "Try it out"
3. Click "Execute"
4. Verify response shows `"status": "healthy"` and `"database": "connected"`

---

## 2. User Endpoints

### 2.1 Get Current User Profile

**Endpoint:** `GET /api/users/me`

**Purpose:** Retrieve or create user profile based on Clerk authentication

**No request body required**

**Expected Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "clerk_user_id": "user_abc123",
  "email": "test@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "image_url": "https://example.com/avatar.jpg",
  "created_at": "2025-12-28T04:00:00.000Z",
  "updated_at": "2025-12-28T04:00:00.000Z",
  "last_sync_at": "2025-12-28T04:00:00.000Z",
  "metadata": null
}
```

**Test Steps:**
1. Click on `GET /api/users/me` endpoint
2. Click "Try it out"
3. Click "Execute"
4. Verify user profile is returned

---

### 2.2 Update Current User Profile

**Endpoint:** `PUT /api/users/me`

**Purpose:** Update user profile information

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "image_url": "https://example.com/new-avatar.jpg",
  "metadata": {
    "department": "Engineering",
    "location": "Remote"
  }
}
```

**Alternative Request Body (minimal):**
```json
{
  "first_name": "Updated"
}
```

**Expected Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "clerk_user_id": "user_abc123",
  "email": "test@example.com",
  "first_name": "Jane",
  "last_name": "Smith",
  "image_url": "https://example.com/new-avatar.jpg",
  "created_at": "2025-12-28T04:00:00.000Z",
  "updated_at": "2025-12-28T04:05:00.000Z",
  "last_sync_at": "2025-12-28T04:00:00.000Z",
  "metadata": {
    "department": "Engineering",
    "location": "Remote"
  }
}
```

**Test Steps:**
1. Click on `PUT /api/users/me` endpoint
2. Click "Try it out"
3. Paste the request body
4. Click "Execute"
5. Verify user profile is updated

---

### 2.3 Get User Statistics

**Endpoint:** `GET /api/users/me/stats`

**Purpose:** Get current user's todo statistics

**No request body required**

**Expected Response:**
```json
{
  "total_todos": 10,
  "completed_todos": 5,
  "pending_todos": 3,
  "in_progress_todos": 2,
  "overdue_todos": 1,
  "completion_rate": 50.0
}
```

**Test Steps:**
1. Click on `GET /api/users/me/stats` endpoint
2. Click "Try it out"
3. Click "Execute"
4. Verify statistics are returned

---

## 3. Todo CRUD Operations

### 3.1 Create Todo (POST)

**Endpoint:** `POST /api/todos`

**Purpose:** Create a new todo for the authenticated user

**Request Body - Simple Todo:**
```json
{
  "title": "Complete project documentation",
  "description": "Write comprehensive documentation for the project",
  "priority": "high",
  "status": "pending",
  "tags": ["documentation", "project"],
  "due_date": "2025-12-31T23:59:59.000Z"
}
```

**Request Body - Minimal Todo:**
```json
{
  "title": "Buy groceries"
}
```

**Request Body - Todo with Due Date:**
```json
{
  "title": "Submit quarterly report",
  "description": "Prepare and submit Q4 financial report",
  "priority": "high",
  "status": "in_progress",
  "tags": ["work", "report"],
  "due_date": "2025-12-30T17:00:00.000Z"
}
```

**Request Body - Low Priority Todo:**
```json
{
  "title": "Read documentation",
  "description": "Review the new API documentation",
  "priority": "low",
  "status": "pending",
  "tags": ["learning", "documentation"]
}
```

**Expected Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Complete project documentation",
  "description": "Write comprehensive documentation for the project",
  "status": "pending",
  "priority": "high",
  "due_date": "2025-12-31T23:59:59.000Z",
  "tags": ["documentation", "project"],
  "created_at": "2025-12-28T04:00:00.000Z",
  "updated_at": "2025-12-28T04:00:00.000Z",
  "completed_at": null,
  "created_by_agent": false,
  "agent_metadata": null
}
```

**Test Steps:**
1. Click on `POST /api/todos` endpoint
2. Click "Try it out"
3. Paste one of the request bodies above
4. Click "Execute"
5. Verify todo is created with the returned ID
6. **Save the ID** for subsequent tests (e.g., `550e8400-e29b-41d4-a716-446655440001`)

---

### 3.2 List Todos (GET)

**Endpoint:** `GET /api/todos`

**Purpose:** List user's todos with filtering and pagination

**Query Parameters (Basic):**
```
page: 1
page_size: 20
sort_by: created_at
sort_order: desc
```

**Query Parameters (Filter by Status):**
```
status: pending
page: 1
page_size: 20
sort_by: created_at
sort_order: desc
```

**Query Parameters (Filter by Priority):**
```
priority: high
page: 1
page_size: 20
sort_by: due_date
sort_order: asc
```

**Query Parameters (Filter by Tags):**
```
tags: documentation,work
page: 1
page_size: 20
sort_by: created_at
sort_order: desc
```

**Query Parameters (Search):**
```
search: documentation
page: 1
page_size: 20
sort_by: created_at
sort_order: desc
```

**Query Parameters (Due Date Range):**
```
due_date_from: 2025-12-28T00:00:00.000Z
due_date_to: 2025-12-31T23:59:59.000Z
page: 1
page_size: 20
sort_by: due_date
sort_order: asc
```

**Expected Response:**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Complete project documentation",
      "description": "Write comprehensive documentation for the project",
      "status": "pending",
      "priority": "high",
      "due_date": "2025-12-31T23:59:59.000Z",
      "tags": ["documentation", "project"],
      "created_at": "2025-12-28T04:00:00.000Z",
      "updated_at": "2025-12-28T04:00:00.000Z",
      "completed_at": null,
      "created_by_agent": false,
      "agent_metadata": null
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20,
  "total_pages": 1
}
```

**Test Steps:**
1. Click on `GET /api/todos` endpoint
2. Click "Try it out"
3. Fill in the query parameters
4. Click "Execute"
5. Verify todos are returned with pagination info

---

### 3.3 Get Single Todo (GET)

**Endpoint:** `GET /api/todos/{todo_id}`

**Purpose:** Get a single todo by ID

**Path Parameter:**
```
todo_id: 550e8400-e29b-41d4-a716-446655440001
```
(Use the ID saved from the POST request)

**No request body required**

**Expected Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Complete project documentation",
  "description": "Write comprehensive documentation for the project",
  "status": "pending",
  "priority": "high",
  "due_date": "2025-12-31T23:59:59.000Z",
  "tags": ["documentation", "project"],
  "created_at": "2025-12-28T04:00:00.000Z",
  "updated_at": "2025-12-28T04:00:00.000Z",
  "completed_at": null,
  "created_by_agent": false,
  "agent_metadata": null
}
```

**Test Steps:**
1. Click on `GET /api/todos/{todo_id}` endpoint
2. Click "Try it out"
3. Enter the todo ID (from POST response)
4. Click "Execute"
5. Verify the specific todo is returned

---

### 3.4 Update Todo (PUT)

**Endpoint:** `PUT /api/todos/{todo_id}`

**Purpose:** Update a todo

**Path Parameter:**
```
todo_id: 550e8400-e29b-41d4-a716-446655440001
```
(Use the ID saved from the POST request)

**Request Body - Update Status:**
```json
{
  "status": "in_progress"
}
```

**Request Body - Update Multiple Fields:**
```json
{
  "title": "Complete project documentation (updated)",
  "description": "Write comprehensive documentation for the project with examples",
  "status": "completed",
  "priority": "high",
  "tags": ["documentation", "project", "updated"],
  "due_date": "2025-12-30T18:00:00.000Z"
}
```

**Request Body - Update Title and Description:**
```json
{
  "title": "Updated todo title",
  "description": "Updated description with more details"
}
```

**Request Body - Update Priority:**
```json
{
  "priority": "low"
}
```

**Expected Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Complete project documentation (updated)",
  "description": "Write comprehensive documentation for the project with examples",
  "status": "completed",
  "priority": "high",
  "due_date": "2025-12-30T18:00:00.000Z",
  "tags": ["documentation", "project", "updated"],
  "created_at": "2025-12-28T04:00:00.000Z",
  "updated_at": "2025-12-28T04:05:00.000Z",
  "completed_at": "2025-12-28T04:05:00.000Z",
  "created_by_agent": false,
  "agent_metadata": null
}
```

**Test Steps:**
1. Click on `PUT /api/todos/{todo_id}` endpoint
2. Click "Try it out"
3. Enter the todo ID (from POST response)
4. Paste one of the request bodies above
5. Click "Execute"
6. Verify the todo is updated

---

### 3.5 Delete Todo (DELETE)

**Endpoint:** `DELETE /api/todos/{todo_id}`

**Purpose:** Delete a todo

**Path Parameter:**
```
todo_id: 550e8400-e29b-41d4-a716-446655440001
```
(Use the ID saved from the POST request)

**No request body required**

**Expected Response:**
```
Status: 204 No Content
(Empty response body)
```

**Test Steps:**
1. Click on `DELETE /api/todos/{todo_id}` endpoint
2. Click "Try it out"
3. Enter the todo ID (from POST response)
4. Click "Execute"
5. Verify response is 204 No Content
6. Try to GET the same todo ID again - should return 404

---

## 4. Advanced Features

### 4.1 Bulk Operations

**Endpoint:** `POST /api/todos/bulk`

**Purpose:** Perform bulk operations on multiple todos

**Request Body - Mark Multiple as Complete:**
```json
{
  "action": "mark_complete",
  "todo_ids": [
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002",
    "550e8400-e29b-41d4-a716-446655440003"
  ]
}
```

**Request Body - Mark Multiple as Pending:**
```json
{
  "action": "mark_pending",
  "todo_ids": [
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002"
  ]
}
```

**Request Body - Delete Multiple:**
```json
{
  "action": "delete",
  "todo_ids": [
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002"
  ]
}
```

**Request Body - Update Priority:**
```json
{
  "action": "update_priority",
  "todo_ids": [
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002"
  ],
  "priority": "high"
}
```

**Expected Response:**
```json
{
  "action": "mark_complete",
  "success_count": 3,
  "failed_count": 0,
  "errors": []
}
```

**Test Steps:**
1. Create multiple todos first using POST /api/todos
2. Save all the IDs
3. Click on `POST /api/todos/bulk` endpoint
4. Click "Try it out"
5. Paste one of the request bodies above with your todo IDs
6. Click "Execute"
7. Verify the operation results

---

### 4.2 Search Todos

**Endpoint:** `GET /api/todos/search`

**Purpose:** Full-text search in user's todos

**Query Parameter:**
```
query: documentation
```

**Query Parameter Examples:**
```
query: project
query: report
query: urgent
```

**Expected Response:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Complete project documentation",
    "description": "Write comprehensive documentation for the project",
    "status": "pending",
    "priority": "high",
    "due_date": "2025-12-31T23:59:59.000Z",
    "tags": ["documentation", "project"],
    "created_at": "2025-12-28T04:00:00.000Z",
    "updated_at": "2025-12-28T04:00:00.000Z",
    "completed_at": null,
    "created_by_agent": false,
    "agent_metadata": null
  }
]
```

**Test Steps:**
1. Create several todos with different content
2. Click on `GET /api/todos/search` endpoint
3. Click "Try it out"
4. Enter a search query
5. Click "Execute"
6. Verify matching todos are returned

---

## 5. Complete Test Workflow

### Step-by-Step Testing Sequence:

1. **Test Database Connection**
   - Call `GET /health`
   - Verify database is connected

2. **Get/Create User**
   - Call `GET /api/users/me`
   - Verify user profile exists

3. **Create Multiple Todos**
   - Call `POST /api/todos` 3-5 times with different data
   - Save all returned IDs

4. **List All Todos**
   - Call `GET /api/todos` with default parameters
   - Verify all created todos are listed

5. **Filter Todos**
   - Call `GET /api/todos` with `status: pending`
   - Call `GET /api/todos` with `priority: high`
   - Call `GET /api/todos` with `tags: documentation`

6. **Get Specific Todo**
   - Call `GET /api/todos/{todo_id}` with one of the saved IDs
   - Verify specific todo details

7. **Update Todo**
   - Call `PUT /api/todos/{todo_id}` with status change
   - Verify todo is updated

8. **Search Todos**
   - Call `GET /api/todos/search` with a query
   - Verify search results

9. **Bulk Operations**
   - Call `POST /api/todos/bulk` to mark multiple as complete
   - Verify operation results

10. **Get User Statistics**
    - Call `GET /api/users/me/stats`
    - Verify statistics match your todos

11. **Delete Todo**
    - Call `DELETE /api/todos/{todo_id}` for one todo
    - Verify deletion (404 when trying to GET it again)

12. **Update User Profile**
    - Call `PUT /api/users/me` with new data
    - Verify user profile is updated

---

## 6. Valid Field Values

### Status Values:
- `pending`
- `in_progress`
- `completed`

### Priority Values:
- `low`
- `medium`
- `high`

### Bulk Operation Actions:
- `mark_complete`
- `mark_pending`
- `delete`
- `update_priority`

### Sort By Fields:
- `created_at`
- `updated_at`
- `due_date`
- `priority`
- `status`

### Sort Order:
- `asc` (ascending)
- `desc` (descending)

---

## 7. Common Error Responses

### 404 Not Found:
```json
{
  "detail": "Todo not found"
}
```
or
```json
{
  "detail": "User not found"
}
```

### 422 Validation Error:
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 401 Unauthorized:
```json
{
  "detail": "Could not validate credentials"
}
```

---

## 8. Tips for Testing

1. **Save IDs:** Always save the IDs returned from POST operations for use in subsequent tests
2. **Use Valid Dates:** Ensure date strings are in ISO 8601 format: `YYYY-MM-DDTHH:MM:SS.sssZ`
3. **Test Edge Cases:** Try empty strings, null values, and boundary values
4. **Verify Cascading:** Check that updating status to "completed" sets `completed_at` timestamp
5. **Test Pagination:** Try different page sizes and page numbers
6. **Test Filtering:** Combine multiple filters (status + priority + tags)
7. **Test Sorting:** Try different sort fields and orders

---

## 9. Quick Reference Card

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/health` | Check DB connection | No |
| GET | `/api/users/me` | Get user profile | Yes |
| PUT | `/api/users/me` | Update user profile | Yes |
| GET | `/api/users/me/stats` | Get user stats | Yes |
| POST | `/api/todos` | Create todo | Yes |
| GET | `/api/todos` | List todos | Yes |
| GET | `/api/todos/{id}` | Get single todo | Yes |
| PUT | `/api/todos/{id}` | Update todo | Yes |
| DELETE | `/api/todos/{id}` | Delete todo | Yes |
| POST | `/api/todos/bulk` | Bulk operations | Yes |
| GET | `/api/todos/search` | Search todos | Yes |

---

## 10. Sample Test Data Set

### Create 5 Todos for Testing:

```json
// Todo 1 - High Priority
{
  "title": "Complete project documentation",
  "description": "Write comprehensive documentation for the project",
  "priority": "high",
  "status": "pending",
  "tags": ["documentation", "project"],
  "due_date": "2025-12-31T23:59:59.000Z"
}

// Todo 2 - Medium Priority
{
  "title": "Review pull requests",
  "description": "Review and approve pending pull requests",
  "priority": "medium",
  "status": "in_progress",
  "tags": ["code", "review"],
  "due_date": "2025-12-29T18:00:00.000Z"
}

// Todo 3 - Low Priority
{
  "title": "Organize workspace",
  "description": "Clean up and organize development workspace",
  "priority": "low",
  "status": "pending",
  "tags": ["organization"]
}

// Todo 4 - High Priority, Urgent
{
  "title": "Fix critical bug",
  "description": "Resolve the critical authentication bug",
  "priority": "high",
  "status": "pending",
  "tags": ["bug", "urgent", "authentication"],
  "due_date": "2025-12-28T12:00:00.000Z"
}

// Todo 5 - Completed
{
  "title": "Setup development environment",
  "description": "Configure local development environment",
  "priority": "medium",
  "status": "completed",
  "tags": ["setup", "development"],
  "due_date": "2025-12-27T23:59:59.000Z"
}
```

---

**Happy Testing!** 🚀
