"""
Script để thêm user mẫu và data test vào database
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import uuid

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def setup_sample_data():
    """Tạo user mẫu với mood entries và sleep logs"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # User ID cố định để dễ test
        user_id = 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11'
        
        print("🔍 Checking if user exists...")
        cur.execute("SELECT id FROM users WHERE id = %s", (user_id,))
        existing = cur.fetchone()
        
        if existing:
            print(f"✅ User already exists: {user_id}")
        else:
            print("📝 Creating sample user...")
            cur.execute("""
                INSERT INTO users (id, username, email, password_hash, date_of_birth, gender, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                user_id,
                'nguyen_van_a',
                'a@test.com',
                'demo_hash',  # In production, use bcrypt
                '2000-05-15',
                'male',
                datetime.now()
            ))
            print(f"✅ Created user: nguyen_van_a ({user_id})")
        
        # Thêm mood entries cho 7 ngày qua
        print("\n📊 Adding mood entries...")
        moods = [
            ('anxious', 'Stress công việc deadline', 8),
            ('sad', 'Cảm thấy cô đơn', 5),
            ('anxious', 'Lo lắng về tương lai', 7),
            ('neutral', 'Bình thường', 3),
            ('happy', 'Gặp bạn bè', 2),
            ('anxious', 'Áp lực học tập', 6),
            ('sad', 'Mệt mỏi', 5)
        ]
        
        for i, (mood, notes, stress) in enumerate(moods):
            entry_date = datetime.now() - timedelta(days=6-i)
            cur.execute("""
                INSERT INTO mood_entries (user_id, mood, mood_notes, stress_level, recorded_at)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, mood, notes, stress, entry_date))
        
        print(f"✅ Added {len(moods)} mood entries")
        
        # Thêm sleep logs
        print("\n😴 Adding sleep logs...")
        for i in range(7):
            sleep_date = datetime.now() - timedelta(days=6-i)
            sleep_start = sleep_date.replace(hour=23, minute=30, second=0)
            sleep_end = sleep_start + timedelta(hours=6, minutes=30)
            quality = 5 + (i % 3)  # Quality varies 5-7
            
            cur.execute("""
                INSERT INTO sleep_logs (user_id, sleep_start, sleep_end, sleep_quality)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, sleep_start, sleep_end, quality))
        
        print(f"✅ Added 7 sleep logs")
        
        conn.commit()
        
        # Verify data
        print("\n✨ Verifying data...")
        cur.execute("SELECT username, email, gender FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        print(f"   User: {user['username']} ({user['gender']})")
        
        cur.execute("SELECT COUNT(*) as count FROM mood_entries WHERE user_id = %s", (user_id,))
        mood_count = cur.fetchone()['count']
        print(f"   Mood entries: {mood_count}")
        
        cur.execute("SELECT COUNT(*) as count FROM sleep_logs WHERE user_id = %s", (user_id,))
        sleep_count = cur.fetchone()['count']
        print(f"   Sleep logs: {sleep_count}")
        
        print(f"\n🎉 Setup complete! User ID for testing: {user_id}")
        print("\n📋 Next steps:")
        print("   1. Update .env with correct PostgreSQL password")
        print("   2. Test with: python src/test_db.py")
        print("   3. Run chatbot: python src/chatbot_api.py")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

if __name__ == "__main__":
    setup_sample_data()
