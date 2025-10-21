"""
db_helper.py
Helper functions để truy vấn thông tin user từ PostgreSQL database.
Cung cấp context cho chatbot để cá nhân hóa phản hồi.
"""

import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')


def get_db_connection():
    """Tạo connection đến PostgreSQL database."""
    try:
        conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return None


def get_user_profile(user_id: str) -> dict:
    """
    Lấy thông tin profile của user.
    
    Args:
        user_id: UUID của user
        
    Returns:
        dict với keys: id, username, email, date_of_birth, gender, age
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, username, email, date_of_birth, gender, created_at
            FROM users
            WHERE id = %s
        """, (user_id,))
        
        user = cur.fetchone()
        
        if user:
            # Tính tuổi từ date_of_birth
            if user['date_of_birth']:
                today = datetime.now().date()
                age = today.year - user['date_of_birth'].year - (
                    (today.month, today.day) < (user['date_of_birth'].month, user['date_of_birth'].day)
                )
                user['age'] = age
            else:
                user['age'] = None
                
        cur.close()
        conn.close()
        return dict(user) if user else None
        
    except Exception as e:
        print(f"❌ Error fetching user profile: {e}")
        if conn:
            conn.close()
        return None


def get_recent_mood_entries(user_id: str, days: int = 7) -> list:
    """
    Lấy mood entries của user trong X ngày gần nhất.
    
    Args:
        user_id: UUID của user
        days: số ngày muốn lấy (default 7)
        
    Returns:
        list of dict: mood, mood_notes, stress_level, recorded_at
    """
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT mood, mood_notes, stress_level, recorded_at
            FROM mood_entries
            WHERE user_id = %s
              AND recorded_at >= NOW() - INTERVAL '%s days'
            ORDER BY recorded_at DESC
        """, (user_id, days))
        
        moods = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(m) for m in moods]
        
    except Exception as e:
        print(f"❌ Error fetching mood entries: {e}")
        if conn:
            conn.close()
        return []


def get_sleep_summary(user_id: str, days: int = 7) -> dict:
    """
    Lấy tóm tắt giấc ngủ của user trong X ngày gần nhất.
    
    Returns:
        dict: avg_hours, avg_quality, total_nights
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                COUNT(*) as total_nights,
                AVG(EXTRACT(EPOCH FROM (sleep_end - sleep_start)) / 3600) as avg_hours,
                AVG(sleep_quality) as avg_quality
            FROM sleep_logs
            WHERE user_id = %s
              AND created_at >= NOW() - INTERVAL '%s days'
        """, (user_id, days))
        
        result = cur.fetchone()
        cur.close()
        conn.close()
        
        if result and result['total_nights'] > 0:
            return {
                'total_nights': int(result['total_nights']),
                'avg_hours': round(float(result['avg_hours']), 1) if result['avg_hours'] else 0,
                'avg_quality': round(float(result['avg_quality']), 1) if result['avg_quality'] else 0
            }
        return None
        
    except Exception as e:
        print(f"❌ Error fetching sleep summary: {e}")
        if conn:
            conn.close()
        return None


def get_recent_chat_history(user_id: str, limit: int = 5) -> list:
    """
    Lấy lịch sử chat gần nhất của user với Helios.
    
    Args:
        user_id: UUID của user
        limit: số lượng messages muốn lấy
        
    Returns:
        list of dict: message, response, timestamp
    """
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT message, response, timestamp
            FROM health_assistant_sessions
            WHERE user_id = %s
            ORDER BY timestamp DESC
            LIMIT %s
        """, (user_id, limit))
        
        chats = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(c) for c in chats]
        
    except Exception as e:
        print(f"❌ Error fetching chat history: {e}")
        if conn:
            conn.close()
        return []


def save_chat_session(user_id: str, message: str, response: str, tags: list = None):
    """
    Lưu một lượt chat vào database và tự động tạo mood entry từ psychological tags.
    
    Args:
        user_id: UUID của user
        message: tin nhắn của user
        response: phản hồi của chatbot
        tags: danh sách tags phân tích (e.g., ['stress', 'anxiety', 'normal'])
    """
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cur = conn.cursor()
        
        # 1. Lưu chat session
        cur.execute("""
            INSERT INTO health_assistant_sessions (user_id, message, response, timestamp)
            VALUES (%s, %s, %s, NOW())
        """, (user_id, message, response))
        
        # 2. Nếu có tags, tạo mood entry tự động
        if tags and len(tags) > 0:
            # Map psychological tags sang mood types
            tag_to_mood = {
                'anxiety': 'anxious',
                'stress': 'anxious',
                'depression': 'sad',
                'grief': 'sad',
                'loneliness': 'sad',
                'anger management': 'angry',
                'self-esteem': 'neutral',
                'normal': 'neutral',
                'relationship issues': 'neutral',
                'work-life balance': 'neutral',
                'childhood trauma': 'sad'
            }
            
            # Ước tính stress level dựa trên tags
            stress_scores = {
                'anxiety': 8,
                'stress': 7,
                'depression': 9,
                'anger management': 7,
                'grief': 8,
                'childhood trauma': 9,
                'loneliness': 6,
                'relationship issues': 6,
                'work-life balance': 5,
                'self-esteem': 5,
                'normal': 2
            }
            
            # Lấy tag quan trọng nhất (không phải 'normal')
            primary_tag = next((t for t in tags if t.lower() != 'normal'), tags[0] if tags else 'normal')
            primary_tag_lower = primary_tag.lower()
            
            mood_type = tag_to_mood.get(primary_tag_lower, 'neutral')
            stress_level = stress_scores.get(primary_tag_lower, 5)
            
            # Tạo note từ tags
            tags_text = ', '.join(tags)
            mood_notes = f"Phát hiện từ chat: {tags_text}"
            
            cur.execute("""
                INSERT INTO mood_entries (user_id, mood, mood_notes, stress_level, recorded_at)
                VALUES (%s, %s, %s, %s, NOW())
            """, (user_id, mood_type, mood_notes, stress_level))
            
            print(f"✅ Saved mood entry: {mood_type} (tags: {tags_text})")
        
        conn.commit()
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error saving chat session: {e}")
        if conn:
            conn.rollback()
            conn.close()
        return False


def build_user_context_prompt(user_id: str) -> str:
    """
    Build subtle user context to inject into system prompt.
    Provides natural background information without being obvious.
    
    Args:
        user_id: User's UUID
        
    Returns:
        str: Context prompt ready to add to system instruction
    """
    # Get profile
    profile = get_user_profile(user_id)
    if not profile:
        return ""
    
    context_parts = []
    
    # Basic info
    name = profile.get('username', 'friend')
    age = profile.get('age')
    
    context_parts.append(f"**User background (use naturally, don't mention explicitly):**")
    context_parts.append(f"- Name: {name}")
    if age:
        context_parts.append(f"- Age: {age}")
    
    # Recent moods - simplified
    moods = get_recent_mood_entries(user_id, days=7)
    if moods:
        # Only summarize if there's a clear pattern
        mood_summary = {}
        stress_levels = []
        
        for m in moods:
            mood_type = m['mood']
            mood_summary[mood_type] = mood_summary.get(mood_type, 0) + 1
            if m['stress_level']:
                stress_levels.append(m['stress_level'])
        
        # Only mention mood if there's something notable
        dominant_mood = max(mood_summary, key=mood_summary.get) if mood_summary else None
        if dominant_mood and mood_summary[dominant_mood] >= 3:
            context_parts.append(f"\n**Recent emotional pattern (past week):**")
            context_parts.append(f"- User has been feeling mostly {dominant_mood}")
            
            if stress_levels:
                avg_stress = sum(stress_levels) / len(stress_levels)
                if avg_stress >= 7:
                    context_parts.append(f"- Stress levels have been high")
                elif avg_stress >= 4:
                    context_parts.append(f"- Experiencing moderate stress")
    
    # Sleep - only if concerning
    sleep = get_sleep_summary(user_id, days=7)
    if sleep and sleep['total_nights'] >= 3:
        if sleep['avg_hours'] < 6 or sleep['avg_quality'] < 5:
            context_parts.append(f"\n**Sleep note:**")
            if sleep['avg_hours'] < 6:
                context_parts.append(f"- Sleep duration has been limited recently")
            if sleep['avg_quality'] < 5:
                context_parts.append(f"- Sleep quality hasn't been optimal")
    
    # Instructions for natural use
    context_parts.append(f"\n**Important guidelines:**")
    context_parts.append(f"- Call the user '{name}' naturally in conversation")
    context_parts.append(f"- Use background info SUBTLY - never say 'I see from your data' or 'your history shows'")
    context_parts.append(f"- Match their current emotional tone, don't dwell on past difficulties when they're happy")
    context_parts.append(f"- Be supportive but not analytical unless they ask for reflection")
    
    return "\n".join(context_parts)


# Test functions (chạy trực tiếp file này để test)
if __name__ == "__main__":
    # Test với user_id mẫu
    test_user_id = "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11"
    
    print("=== Testing Database Helper ===\n")
    
    print("1. User Profile:")
    profile = get_user_profile(test_user_id)
    if profile:
        print(f"   Name: {profile['username']}, Age: {profile.get('age', 'N/A')}")
    else:
        print("   ❌ User not found")
    
    print("\n2. Recent Moods:")
    moods = get_recent_mood_entries(test_user_id, days=7)
    print(f"   Found {len(moods)} mood entries")
    for mood in moods[:3]:
        print(f"   - {mood['mood']} (stress: {mood['stress_level']})")
    
    print("\n3. Sleep Summary:")
    sleep = get_sleep_summary(test_user_id, days=7)
    if sleep:
        print(f"   Avg: {sleep['avg_hours']}h/night, Quality: {sleep['avg_quality']}/10")
    else:
        print("   No sleep data")
    
    print("\n4. Full Context Prompt:")
    context = build_user_context_prompt(test_user_id)
    print(context)
