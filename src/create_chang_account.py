"""Create a new user account for Chang"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from auth_service import register_user

try:
    # Register Chang's account
    user_info = register_user(
        email="chang@helios.com",
        password="chang123",
        username="Chang"
    )
    
    print("✅ Account created successfully!")
    print(f"\nUser Details:")
    print(f"  User ID: {user_info['user_id']}")
    print(f"  Username: {user_info['username']}")
    print(f"  Email: {user_info['email']}")
    print(f"\nLogin credentials:")
    print(f"  Email: chang@helios.com")
    print(f"  Password: chang123")
    
except ValueError as e:
    print(f"❌ Error: {e}")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
