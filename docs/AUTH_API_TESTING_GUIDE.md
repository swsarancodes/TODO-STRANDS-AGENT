# Authentication API Testing Guide

This guide explains how to test the authentication endpoints (signup, login, refresh, logout) in Swagger UI.

## Access Swagger UI

Start your backend server and navigate to:
```
http://localhost:8000/docs
```

---

## Authentication Endpoints Overview

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/v1/auth/signup` | POST | Register new user | No |
| `/api/v1/auth/login` | POST | Login existing user | No |
| `/api/v1/auth/refresh` | POST | Refresh access token | No |
| `/api/v1/auth/change-password` | POST | Change password | Yes |
| `/api/v1/auth/logout` | POST | Logout user | Yes |

---

## 1. User Signup (Register)

### Endpoint: `POST /api/v1/auth/signup`

**Purpose:** Create a new user account and receive an access token

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Minimal Request Body:**
```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1NTBlODQwMC1lMjliLTQxZDQtYTcxNi00NDY2NTU0NDAwMDAiLCJlbWFpbCI6ImpvaG4uZG9lQGV4YW1wbGUuY29tIiwiaWF0IjoxNzM1MzYyNDAwLCJleHAiOjE3MzUzNjQyMDAsInR5cGUiOiJhY2Nlc3MifQ.example",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-12-28T04:00:00.000Z"
  }
}
```

**Test Steps:**
1. Click on `POST /api/v1/auth/signup` endpoint
2. Click "Try it out"
3. Paste the request body
4. Click "Execute"
5. **Save the `access_token`** from the response - you'll need it for authenticated requests

**Important Notes:**
- Email must be unique (you can't signup with the same email twice)
- Password must be at least 8 characters
- The response includes an access token that you can use immediately

---

## 2. User Login

### Endpoint: `POST /api/v1/auth/login`

**Purpose:** Authenticate with existing credentials and receive an access token

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "SecurePass123!"
}
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI1NTBlODQwMC1lMjliLTQxZDQtYTcxNi00NDY2NTU0NDAwMDAiLCJlbWFpbCI6ImpvaG4uZG9lQGV4YW1wbGUuY29tIiwiaWF0IjoxNzM1MzYyNDAwLCJleHAiOjE3MzUzNjQyMDAsInR5cGUiOiJhY2Nlc3MifQ.example",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-12-28T04:00:00.000Z"
  }
}
```

**Test Steps:**
1. Click on `POST /api/v1/auth/login` endpoint
2. Click "Try it out"
3. Paste the request body with your registered email and password
4. Click "Execute"
5. **Save the `access_token`** from the response

**Error Response (Invalid Credentials):**
```json
{
  "detail": "Invalid email or password"
}
```

---

## 3. How to Use Access Token

After getting your access token from signup or login, you need to use it for authenticated requests:

### Step 1: Click "Authorize" Button
- Look for the 🔒 (lock) icon at the top right of Swagger UI
- Click it to open the authorization dialog

### Step 2: Enter Your Token
- In the "Available authorizations" dialog
- Enter your token in this format: `Bearer <your_access_token>`
- Example: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
- Click "Authorize"
- Click "Close"

### Step 3: Make Authenticated Requests
- Now all your requests will include the authorization header
- You can access protected endpoints like:
  - `GET /api/v1/me` - Get your profile
  - `POST /api/v1/todos` - Create todos
  - `PUT /api/v1/me` - Update profile
  - etc.

---

## 4. Refresh Access Token

### Endpoint: `POST /api/v1/auth/refresh`

**Purpose:** Get a new access token without re-entering credentials

**Note:** The current implementation stores refresh tokens in the database. For testing, you'll need to use the access token from signup/login.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-12-28T04:00:00.000Z"
  }
}
```

**Test Steps:**
1. First, signup or login to get your tokens
2. Click on `POST /api/v1/auth/refresh` endpoint
3. Click "Try it out"
4. Enter your refresh token (stored in user metadata)
5. Click "Execute"
6. You'll receive a new access token

---

## 5. Change Password

### Endpoint: `POST /api/v1/auth/change-password`

**Purpose:** Change your password while authenticated

**Prerequisites:** Must be logged in (have valid access token)

**Request Body:**
```json
{
  "old_password": "SecurePass123!",
  "new_password": "NewSecurePass456!"
}
```

**Expected Response:**
```json
{
  "message": "Password changed successfully"
}
```

**Test Steps:**
1. Make sure you're authorized (click "Authorize" and enter your access token)
2. Click on `POST /api/v1/auth/change-password` endpoint
3. Click "Try it out"
4. Paste the request body
5. Click "Execute"
6. Verify success message

**Error Response (Wrong Old Password):**
```json
{
  "detail": "Current password is incorrect"
}
```

---

## 6. Logout

### Endpoint: `POST /api/v1/auth/logout`

**Purpose:** Invalidate your refresh token

**Prerequisites:** Must be logged in (have valid access token)

**No request body required**

**Expected Response:**
```json
{
  "message": "Logged out successfully"
}
```

**Test Steps:**
1. Make sure you're authorized
2. Click on `POST /api/v1/auth/logout` endpoint
3. Click "Try it out"
4. Click "Execute"
5. Verify success message

**Note:** After logout, your access token will still work until it expires (default 30 minutes), but you won't be able to refresh it.

---

## Complete Testing Workflow

### Scenario 1: New User Registration and Todo Creation

**Step 1: Signup**
```
POST /api/v1/auth/signup
{
  "email": "newuser@example.com",
  "password": "MySecurePass123!",
  "first_name": "New",
  "last_name": "User"
}
```
Save the `access_token` from response.

**Step 2: Authorize in Swagger**
- Click 🔒 button
- Paste: `Bearer <your_access_token>`
- Click "Authorize" → "Close"

**Step 3: Create Todo**
```
POST /api/v1/todos
{
  "title": "My first todo",
  "description": "Created after signup",
  "priority": "high"
}
```

**Step 4: Get User Profile**
```
GET /api/v1/me
```
Verify your profile is returned.

---

### Scenario 2: Login and Profile Update

**Step 1: Login**
```
POST /api/v1/auth/login
{
  "email": "existing@example.com",
  "password": "ExistingPass123!"
}
```
Save the `access_token`.

**Step 2: Authorize in Swagger**
- Click 🔒 button
- Paste: `Bearer <your_access_token>`
- Click "Authorize" → "Close"

**Step 3: Update Profile**
```
PUT /api/v1/me
{
  "first_name": "Updated",
  "last_name": "Name"
}
```

**Step 4: Verify Update**
```
GET /api/v1/me
```
Check that your name is updated.

---

### Scenario 3: Password Change

**Step 1: Login**
```
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "OldPassword123!"
}
```

**Step 2: Authorize in Swagger**
- Click 🔒 button
- Paste: `Bearer <your_access_token>`

**Step 3: Change Password**
```
POST /api/v1/auth/change-password
{
  "old_password": "OldPassword123!",
  "new_password": "NewPassword456!"
}
```

**Step 4: Login with New Password**
```
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "NewPassword456!"
}
```
Verify login succeeds with new password.

---

## Sample Test Data

### User 1
```json
{
  "email": "alice@example.com",
  "password": "AlicePass123!",
  "first_name": "Alice",
  "last_name": "Johnson"
}
```

### User 2
```json
{
  "email": "bob@example.com",
  "password": "BobPass456!",
  "first_name": "Bob",
  "last_name": "Smith"
}
```

### User 3
```json
{
  "email": "charlie@example.com",
  "password": "CharliePass789!",
  "first_name": "Charlie",
  "last_name": "Brown"
}
```

---

## Common Error Responses

### 400 Bad Request - Email Already Exists
```json
{
  "detail": "User with this email already exists"
}
```
**Solution:** Use a different email address

### 401 Unauthorized - Invalid Credentials
```json
{
  "detail": "Invalid email or password"
}
```
**Solution:** Check your email and password

### 401 Unauthorized - Invalid Token
```json
{
  "detail": "Invalid token: Token has expired"
}
```
**Solution:** Login again to get a new token

### 400 Bad Request - Password Too Short
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "ensure this value has at least 8 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```
**Solution:** Use a password with at least 8 characters

---

## Token Information

### Access Token
- **Purpose:** Authenticate API requests
- **Expiration:** 30 minutes (configurable)
- **Usage:** Include in Authorization header: `Bearer <token>`

### Refresh Token
- **Purpose:** Get new access token without re-login
- **Expiration:** 7 days
- **Storage:** Stored in user metadata in database
- **Usage:** Send to `/api/v1/auth/refresh` endpoint

---

## Testing Checklist

- [ ] Signup a new user
- [ ] Login with the new user
- [ ] Authorize in Swagger UI with the access token
- [ ] Create a todo while authenticated
- [ ] Get user profile
- [ ] Update user profile
- [ ] Change password
- [ ] Login with new password
- [ ] Logout
- [ ] Try to access protected endpoint after logout (should fail when token expires)
- [ ] Try to signup with duplicate email (should fail)
- [ ] Try to login with wrong password (should fail)

---

## Quick Reference

### Signup
```bash
POST /api/v1/auth/signup
{
  "email": "user@example.com",
  "password": "password123"
}
```

### Login
```bash
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "password123"
}
```

### Authorize in Swagger
```
Bearer <your_access_token>
```

### Create Todo
```bash
POST /api/v1/todos
{
  "title": "Test todo",
  "priority": "high"
}
```

---

## Tips for Testing

1. **Save Tokens:** Always copy and save the access token from signup/login responses
2. **Use Different Emails:** Each test user needs a unique email
3. **Test Errors:** Try invalid credentials to see error handling
4. **Check Expiration:** Access tokens expire after 30 minutes
5. **Test Multiple Users:** Create multiple users to test data isolation
6. **Verify Isolation:** Todos from User 1 should not be visible to User 2

---

## Next Steps

After testing authentication:

1. ✅ Test all CRUD operations with authenticated requests
2. ✅ Test user-specific data isolation
3. ✅ Test token refresh functionality
4. ✅ Test password change flow
5. ✅ Test logout functionality
6. ✅ Review and test error scenarios

---

**Happy Testing! 🚀**

You now have a complete authentication system with signup, login, token management, and password change functionality. All endpoints are ready to test in Swagger UI!
