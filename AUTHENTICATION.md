# Authentication System - Helios

## Overview
Helios now includes a complete user authentication system with login and registration functionality.

## Features

### 1. User Registration
- Email-based registration
- Secure password hashing using bcrypt
- Automatic username generation from email
- Password validation (minimum 6 characters)
- Duplicate email prevention

### 2. User Login
- Email and password authentication
- Secure password verification
- Session management via localStorage
- Automatic redirect to main chat after successful login

### 3. Protected Routes
- Main chat interface requires authentication
- Automatic redirect to login page if not authenticated
- User info displayed in header
- Logout functionality

## API Endpoints

### Register New User
```
POST /api/auth/register

Request Body:
{
  "email": "user@example.com",
  "password": "securepassword",
  "username": "optional_username"  // Optional, auto-generated if not provided
}

Response (201 Created):
{
  "user_id": "uuid",
  "username": "username",
  "email": "user@example.com"
}
```

### Login User
```
POST /api/auth/login

Request Body:
{
  "email": "user@example.com",
  "password": "securepassword"
}

Response (200 OK):
{
  "user_id": "uuid",
  "username": "username",
  "email": "user@example.com"
}
```

### Get User Info
```
GET /api/auth/user/{user_id}

Response (200 OK):
{
  "user_id": "uuid",
  "username": "username",
  "email": "user@example.com"
}
```

### Update User Profile
```
PUT /api/auth/user/{user_id}

Request Body:
{
  "username": "new_username",      // Optional
  "date_of_birth": "1990-01-01",  // Optional
  "gender": "other"                // Optional
}

Response (200 OK):
{
  "user_id": "uuid",
  "username": "new_username",
  "email": "user@example.com",
  "date_of_birth": "1990-01-01",
  "gender": "other"
}
```

## Pages

### Login/Registration Page
- **URL:** `/auth`
- **File:** `public/auth.html`
- Split-screen design with login and registration forms
- Smalt Blue (#577E89) color scheme
- Responsive mobile design
- Real-time validation and error handling

### Main Chat Interface
- **URL:** `/`
- **File:** `public/index.html`
- Protected route - requires authentication
- Displays logged-in user's name
- Logout button in header
- Personalized welcome message

## Database Schema

The authentication system uses the existing `users` table:

```sql
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    date_of_birth DATE,
    gender TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Security Features

1. **Password Hashing:** Uses bcrypt with automatic salt generation
2. **Input Validation:** Email format and password length validation
3. **Duplicate Prevention:** Prevents duplicate emails and generates unique usernames
4. **Secure Storage:** Passwords never stored in plain text
5. **Client-side Session:** Uses localStorage for user session (user_id, username, email)

## Usage

1. Start the server:
   ```bash
   python src\main_app.py
   ```

2. Navigate to `http://localhost:3000`
   - If not logged in, you'll be redirected to `/auth`

3. Register a new account:
   - Enter email and password
   - Confirm password
   - Click "Register"
   - Automatically redirected to main chat

4. Or login with existing account:
   - Enter email and password
   - Click "Login"
   - Redirected to main chat

5. Use the chat interface:
   - Your name appears in the header
   - Chat with Helios AI assistant
   - Click "Logout" to end session

## File Structure

```
public/
  ├── auth.html          # Login/Registration page
  ├── index.html         # Main chat interface (protected)
  ├── app.js             # Chat frontend with auth checks
  └── styles.css         # Updated with header styles

src/
  ├── auth_service.py    # Authentication business logic
  └── main_app.py        # Flask app with auth routes
```

## Dependencies

- **bcrypt:** Password hashing
- **psycopg2-binary:** PostgreSQL database connection
- **Flask:** Web framework

Install with:
```bash
pip install bcrypt
```

Or update all dependencies:
```bash
pip install -r requirements.txt
```

## Error Handling

### Registration Errors
- "Invalid email address" - Email format is incorrect
- "Password must be at least 6 characters" - Password too short
- "Email already registered" - Email exists in database
- "Passwords do not match" - Confirmation doesn't match

### Login Errors
- "Invalid email or password" - Credentials don't match
- "Email and password are required" - Missing fields

### General Errors
- "Connection error. Please try again." - Network/server issues
- "Internal server error" - Server-side exception

## Future Enhancements

Potential improvements:
- Password reset functionality
- Email verification
- Remember me / persistent sessions
- Two-factor authentication
- Social login (Google, Facebook)
- Password strength indicator
- Session timeout
- CSRF protection
- Rate limiting
- Account deletion
