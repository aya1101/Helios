"""Test authentication service"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

import psycopg2

# Test database connection
try:
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        database=os.getenv('DB_NAME', 'helios_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''),
        port=os.getenv('DB_PORT', '5432')
    )
    print("✅ Database connection successful")
    
    # Check if users table exists
    cur = conn.cursor()
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'users'
        )
    """)
    exists = cur.fetchone()[0]
    
    if exists:
        print("✅ Users table exists")
        
        # Get table structure
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'users'
            ORDER BY ordinal_position
        """)
        columns = cur.fetchall()
        print("\nTable structure:")
        for col_name, col_type in columns:
            print(f"  - {col_name}: {col_type}")
    else:
        print("❌ Users table does not exist!")
        print("\nYou need to run the schema.sql file first:")
        print("psql -U postgres -d helios_db -f SetUpFiles/Helios/schema.sql")
    
    cur.close()
    conn.close()
    
    # Test auth service import
    print("\n" + "="*50)
    print("Testing auth_service import...")
    try:
        from auth_service import register_user, login_user
        print("✅ Auth service imported successfully")
    except Exception as e:
        print(f"❌ Auth service import failed: {e}")
    
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    print("\nMake sure PostgreSQL is running and environment variables are set correctly")
