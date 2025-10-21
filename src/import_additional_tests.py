"""
Import additional psychological tests to database
"""
import psycopg2
from psycopg2 import sql
import sys

def import_tests():
    """Import additional tests from SQL file"""
    try:
        # Connect to database
        conn = psycopg2.connect(
            host="localhost",
            database="mental_health_chatbot",
            user="postgres",  # Change this if needed
            password="123456"  # Change this to your password
        )
        
        print("✅ Connected to database")
        
        # Read SQL file
        sql_file = "../SetUpFiles/Helios/seed_additional_tests.sql"
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        print(f"✅ Read SQL file: {sql_file}")
        
        # Execute SQL
        cursor = conn.cursor()
        cursor.execute(sql_content)
        conn.commit()
        
        print("✅ SQL executed successfully")
        
        # Verify tests were added
        cursor.execute("""
            SELECT test_code, test_name, total_questions 
            FROM psychological_tests 
            ORDER BY created_at DESC
        """)
        
        tests = cursor.fetchall()
        
        print("\n" + "="*60)
        print("📋 PSYCHOLOGICAL TESTS IN DATABASE")
        print("="*60)
        for test_code, test_name, total_q in tests:
            print(f"  • {test_code}: {test_name} ({total_q} questions)")
        print("="*60)
        
        cursor.close()
        conn.close()
        
        print("\n✅ Import completed successfully!")
        print(f"✅ Total tests in database: {len(tests)}")
        
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 IMPORTING ADDITIONAL PSYCHOLOGICAL TESTS")
    print("="*60 + "\n")
    
    import_tests()
