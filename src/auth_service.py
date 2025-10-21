"""
auth_service.py
User authentication and management service
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt
import os
from dotenv import load_dotenv

load_dotenv()

# Database connection
def get_db_connection():
    """Create database connection."""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        database=os.getenv('DB_NAME', 'helios_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''),
        port=os.getenv('DB_PORT', '5432')
    )


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def register_user(email: str, password: str, username: str = None) -> dict:
    """
    Register a new user.
    
    Args:
        email: User's email address
        password: User's password (will be hashed)
        username: Optional username (defaults to email prefix)
    
    Returns:
        dict: User info (id, username, email) if successful
    
    Raises:
        ValueError: If email already exists or validation fails
    """
    # Validate email
    if not email or '@' not in email:
        raise ValueError("Invalid email address")
    
    # Validate password
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters")
    
    # Generate username from email if not provided
    if not username:
        username = email.split('@')[0]
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Check if email already exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            raise ValueError("Email already registered")
        
        # Check if username already exists, modify if needed
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            # Append numbers to make unique
            base_username = username
            counter = 1
            while True:
                username = f"{base_username}{counter}"
                cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                if not cursor.fetchone():
                    break
                counter += 1
        
        # Hash password
        password_hash = hash_password(password)
        
        # Insert new user
        cursor.execute(
            """
            INSERT INTO users (email, username, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id, username, email
            """,
            (email, username, password_hash)
        )
        
        user = cursor.fetchone()
        conn.commit()
        
        return {
            'user_id': str(user['id']),
            'username': user['username'],
            'email': user['email']
        }
        
    except psycopg2.IntegrityError as e:
        conn.rollback()
        raise ValueError("Email already registered")
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


def login_user(email: str, password: str) -> dict:
    """
    Authenticate a user.
    
    Args:
        email: User's email address
        password: User's password
    
    Returns:
        dict: User info (id, username, email) if successful
    
    Raises:
        ValueError: If credentials are invalid
    """
    if not email or not password:
        raise ValueError("Email and password are required")
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Get user by email
        cursor.execute(
            "SELECT id, username, email, password_hash FROM users WHERE email = %s",
            (email,)
        )
        
        user = cursor.fetchone()
        
        if not user:
            raise ValueError("Invalid email or password")
        
        # Verify password
        if not verify_password(password, user['password_hash']):
            raise ValueError("Invalid email or password")
        
        return {
            'user_id': str(user['id']),
            'username': user['username'],
            'email': user['email']
        }
        
    finally:
        cursor.close()
        conn.close()


def get_user_by_id(user_id: str) -> dict:
    """
    Get user information by ID.
    
    Args:
        user_id: User's UUID
    
    Returns:
        dict: User info (id, username, email) or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute(
            "SELECT id, username, email FROM users WHERE id = %s",
            (user_id,)
        )
        
        user = cursor.fetchone()
        
        if not user:
            return None
        
        return {
            'user_id': str(user['id']),
            'username': user['username'],
            'email': user['email']
        }
        
    finally:
        cursor.close()
        conn.close()


def update_user_profile(user_id: str, **kwargs) -> dict:
    """
    Update user profile information.
    
    Args:
        user_id: User's UUID
        **kwargs: Fields to update (username, date_of_birth, gender)
    
    Returns:
        dict: Updated user info
    
    Raises:
        ValueError: If user not found or validation fails
    """
    allowed_fields = ['username', 'date_of_birth', 'gender']
    updates = {k: v for k, v in kwargs.items() if k in allowed_fields and v is not None}
    
    if not updates:
        raise ValueError("No valid fields to update")
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Build update query
        set_clause = ', '.join([f"{k} = %s" for k in updates.keys()])
        values = list(updates.values()) + [user_id]
        
        cursor.execute(
            f"""
            UPDATE users
            SET {set_clause}
            WHERE id = %s
            RETURNING id, username, email, date_of_birth, gender
            """,
            values
        )
        
        user = cursor.fetchone()
        
        if not user:
            raise ValueError("User not found")
        
        conn.commit()
        
        return {
            'user_id': str(user['id']),
            'username': user['username'],
            'email': user['email'],
            'date_of_birth': user['date_of_birth'].isoformat() if user['date_of_birth'] else None,
            'gender': user['gender']
        }
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
