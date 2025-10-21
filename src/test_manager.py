"""
test_manager.py
Module quản lý psychological tests (PHQ-9, GAD-7, etc.)
"""

import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json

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


# ==================== TEST LISTING ====================

def get_available_tests():
    """
    Lấy danh sách các bài test có sẵn.
    
    Returns:
        list: [{'id': 1, 'test_code': 'PHQ9', 'test_name': '...', 'category': 'depression', ...}]
    """
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, test_code, test_name, description, category, total_questions
            FROM psychological_tests
            ORDER BY category, test_code
        """)
        tests = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(t) for t in tests]
    except Exception as e:
        print(f"❌ Error fetching tests: {e}")
        if conn:
            conn.close()
        return []


def get_test_details(test_code: str):
    """
    Lấy thông tin chi tiết về một bài test.
    
    Args:
        test_code: 'PHQ9', 'GAD7', etc.
        
    Returns:
        dict: Test info + questions + options
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cur = conn.cursor()
        
        # Get test info
        cur.execute("""
            SELECT id, test_code, test_name, description, category, total_questions, 
                   scoring_method, interpretation_guide
            FROM psychological_tests
            WHERE test_code = %s
        """, (test_code,))
        test_info = cur.fetchone()
        
        if not test_info:
            cur.close()
            conn.close()
            return None
        
        test_id = test_info['id']
        
        # Get questions with options
        cur.execute("""
            SELECT 
                tq.id as question_id,
                tq.question_number,
                tq.question_text,
                tq.subscale,
                json_agg(
                    json_build_object(
                        'option_id', qo.id,
                        'option_text', qo.option_text,
                        'option_value', qo.option_value,
                        'option_order', qo.option_order
                    ) ORDER BY qo.option_order
                ) as options
            FROM test_questions tq
            LEFT JOIN question_options qo ON tq.id = qo.question_id
            WHERE tq.test_id = %s
            GROUP BY tq.id, tq.question_number, tq.question_text, tq.subscale
            ORDER BY tq.question_number
        """, (test_id,))
        
        questions = cur.fetchall()
        
        cur.close()
        conn.close()
        
        # Combine into result
        result = dict(test_info)
        result['questions'] = [dict(q) for q in questions]
        
        return result
        
    except Exception as e:
        print(f"❌ Error fetching test details: {e}")
        if conn:
            conn.close()
        return None


# ==================== TEST SESSION ====================

def start_test_session(user_id: str, test_code: str):
    """
    Bắt đầu một session làm bài test.
    
    Args:
        user_id: UUID của user
        test_code: 'PHQ9', 'GAD7', etc.
        
    Returns:
        int: session_id nếu thành công, None nếu lỗi
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cur = conn.cursor()
        
        # Get test_id
        cur.execute("SELECT id FROM psychological_tests WHERE test_code = %s", (test_code,))
        test = cur.fetchone()
        
        if not test:
            print(f"❌ Test {test_code} not found")
            cur.close()
            conn.close()
            return None
        
        test_id = test['id']
        
        # Create session
        cur.execute("""
            INSERT INTO user_test_sessions (user_id, test_id, started_at)
            VALUES (%s, %s, NOW())
            RETURNING id
        """, (user_id, test_id))
        
        session_id = cur.fetchone()['id']
        
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"✅ Started test session {session_id} for test {test_code}")
        return session_id
        
    except Exception as e:
        print(f"❌ Error starting test session: {e}")
        if conn:
            conn.rollback()
            conn.close()
        return None


def save_test_response(session_id: int, question_id: int, selected_option_id: int):
    """
    Lưu câu trả lời của user.
    
    Args:
        session_id: ID của test session
        question_id: ID của câu hỏi
        selected_option_id: ID của lựa chọn được chọn
        
    Returns:
        bool: True nếu thành công
    """
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cur = conn.cursor()
        
        # Get option score
        cur.execute("SELECT option_value FROM question_options WHERE id = %s", (selected_option_id,))
        option = cur.fetchone()
        
        if not option:
            print(f"❌ Option {selected_option_id} not found")
            cur.close()
            conn.close()
            return False
        
        score = option['option_value']
        
        # Save response (upsert)
        cur.execute("""
            INSERT INTO user_test_responses (session_id, question_id, selected_option_id, score)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (session_id, question_id) 
            DO UPDATE SET 
                selected_option_id = EXCLUDED.selected_option_id,
                score = EXCLUDED.score,
                answered_at = NOW()
        """, (session_id, question_id, selected_option_id, score))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving response: {e}")
        if conn:
            conn.rollback()
            conn.close()
        return False


def complete_test_session(session_id: int):
    """
    Hoàn thành bài test, tính điểm và phân tích.
    
    Args:
        session_id: ID của test session
        
    Returns:
        dict: Kết quả test với total_score, interpretation, severity_level, recommendations
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cur = conn.cursor()
        
        # Get test info and responses
        cur.execute("""
            SELECT 
                uts.id as session_id,
                uts.test_id,
                pt.test_code,
                pt.test_name,
                pt.total_questions,
                pt.interpretation_guide,
                COUNT(utr.id) as answered_questions,
                SUM(utr.score) as total_score
            FROM user_test_sessions uts
            JOIN psychological_tests pt ON uts.test_id = pt.id
            LEFT JOIN user_test_responses utr ON uts.id = utr.session_id
            WHERE uts.id = %s
            GROUP BY uts.id, uts.test_id, pt.test_code, pt.test_name, pt.total_questions, pt.interpretation_guide
        """, (session_id,))
        
        session = cur.fetchone()
        
        if not session:
            print(f"❌ Session {session_id} not found")
            cur.close()
            conn.close()
            return None
        
        # Check if all questions answered
        if session['answered_questions'] < session['total_questions']:
            print(f"⚠️ Only {session['answered_questions']}/{session['total_questions']} questions answered")
            cur.close()
            conn.close()
            return {
                'error': 'incomplete',
                'message': f"Chưa trả lời đủ câu hỏi ({session['answered_questions']}/{session['total_questions']})"
            }
        
        total_score = int(session['total_score'] or 0)
        interpretation_guide = session['interpretation_guide']
        
        # Find interpretation based on score
        severity_level = 'unknown'
        interpretation = 'Không xác định'
        recommendations = ''
        
        if interpretation_guide and 'ranges' in interpretation_guide:
            for range_info in interpretation_guide['ranges']:
                if range_info['min'] <= total_score <= range_info['max']:
                    severity_level = range_info['level']
                    interpretation = range_info['label']
                    recommendations = range_info.get('recommendation', '')
                    break
        
        # Update session
        cur.execute("""
            UPDATE user_test_sessions
            SET completed_at = NOW(),
                total_score = %s,
                interpretation = %s,
                severity_level = %s,
                recommendations = %s
            WHERE id = %s
        """, (total_score, interpretation, severity_level, recommendations, session_id))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return {
            'session_id': session_id,
            'test_code': session['test_code'],
            'test_name': session['test_name'],
            'total_score': total_score,
            'interpretation': interpretation,
            'severity_level': severity_level,
            'recommendations': recommendations
        }
        
    except Exception as e:
        print(f"❌ Error completing test: {e}")
        if conn:
            conn.rollback()
            conn.close()
        return None


# ==================== TEST HISTORY ====================

def get_user_test_history(user_id: str, test_code: str = None, limit: int = 10):
    """
    Lấy lịch sử làm bài test của user.
    
    Args:
        user_id: UUID của user
        test_code: Lọc theo test (optional)
        limit: Số lượng kết quả
        
    Returns:
        list: Test sessions với kết quả
    """
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cur = conn.cursor()
        
        query = """
            SELECT 
                uts.id,
                pt.test_code,
                pt.test_name,
                uts.started_at,
                uts.completed_at,
                uts.total_score,
                uts.interpretation,
                uts.severity_level
            FROM user_test_sessions uts
            JOIN psychological_tests pt ON uts.test_id = pt.id
            WHERE uts.user_id = %s
        """
        
        params = [user_id]
        
        if test_code:
            query += " AND pt.test_code = %s"
            params.append(test_code)
        
        query += " ORDER BY uts.started_at DESC LIMIT %s"
        params.append(limit)
        
        cur.execute(query, params)
        history = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return [dict(h) for h in history]
        
    except Exception as e:
        print(f"❌ Error fetching test history: {e}")
        if conn:
            conn.close()
        return []


def get_latest_test_result(user_id: str, test_code: str):
    """
    Lấy kết quả bài test gần nhất của user.
    
    Args:
        user_id: UUID của user
        test_code: 'PHQ9', 'GAD7', etc.
        
    Returns:
        dict hoặc None
    """
    history = get_user_test_history(user_id, test_code, limit=1)
    return history[0] if history else None


# ==================== CHATBOT INTEGRATION ====================

def build_test_context_for_chatbot(user_id: str):
    """
    Tạo context về kết quả tests để inject vào chatbot prompt.
    
    Args:
        user_id: UUID của user
        
    Returns:
        str: Context string
    """
    # Get recent completed tests
    conn = get_db_connection()
    if not conn:
        return ""
    
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                pt.test_name,
                pt.test_code,
                uts.total_score,
                uts.interpretation,
                uts.severity_level,
                uts.completed_at
            FROM user_test_sessions uts
            JOIN psychological_tests pt ON uts.test_id = pt.id
            WHERE uts.user_id = %s 
              AND uts.completed_at IS NOT NULL
            ORDER BY uts.completed_at DESC
            LIMIT 5
        """, (user_id,))
        
        tests = cur.fetchall()
        cur.close()
        conn.close()
        
        if not tests:
            return ""
        
        context_parts = ["\n**Kết quả Tests Tâm lý:**"]
        
        for test in tests:
            days_ago = (datetime.now() - test['completed_at']).days
            time_str = f"{days_ago} ngày trước" if days_ago > 0 else "hôm nay"
            
            context_parts.append(
                f"- {test['test_name']} ({time_str}): "
                f"{test['total_score']} điểm - {test['interpretation']} ({test['severity_level']})"
            )
        
        context_parts.append("\n**Hướng dẫn:** Tham khảo kết quả tests khi tư vấn và đưa ra lời khuyên.")
        
        return "\n".join(context_parts)
        
    except Exception as e:
        print(f"❌ Error building test context: {e}")
        if conn:
            conn.close()
        return ""


# ==================== TEST MODULE ====================

if __name__ == "__main__":
    print("=== Testing Psychological Test Manager ===\n")
    
    # Test user
    test_user_id = "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11"
    
    print("1. Available tests:")
    tests = get_available_tests()
    for t in tests:
        print(f"   - {t['test_code']}: {t['test_name']} ({t['total_questions']} câu)")
    
    if tests:
        print(f"\n2. Test details for {tests[0]['test_code']}:")
        details = get_test_details(tests[0]['test_code'])
        if details:
            print(f"   {details['test_name']}")
            print(f"   Questions: {len(details['questions'])}")
            print(f"   First question: {details['questions'][0]['question_text']}")
            print(f"   Options: {len(details['questions'][0]['options'])}")
    
    print("\n3. Test history:")
    history = get_user_test_history(test_user_id)
    if history:
        for h in history:
            print(f"   - {h['test_name']}: {h['total_score']} ({h['severity_level']})")
    else:
        print("   No history yet")
    
    print("\n4. Test context for chatbot:")
    context = build_test_context_for_chatbot(test_user_id)
    print(context if context else "   No test results")
