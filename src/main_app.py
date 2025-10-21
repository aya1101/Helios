"""
main_app.py
Main Flask application integrating chatbot and psychological tests
"""

from flask import Flask, request, jsonify, send_from_directory
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
dotenv_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

# Import services
try:
    from chatbot_service import process_chat
    CHATBOT_ENABLED = True
    print("✅ Chatbot service loaded")
except ImportError as e:
    CHATBOT_ENABLED = False
    print(f"⚠️  Chatbot service not available: {e}")

try:
    from test_service import (
        list_all_tests,
        get_test_by_code,
        create_test_session,
        save_answer,
        finish_test,
        get_history
    )
    TEST_ENABLED = True
    print("✅ Test service loaded")
except ImportError as e:
    TEST_ENABLED = False
    print(f"⚠️  Test service not available: {e}")

try:
    from auth_service import register_user, login_user, get_user_by_id, update_user_profile
    AUTH_ENABLED = True
    print("✅ Auth service loaded")
except ImportError as e:
    AUTH_ENABLED = False
    print(f"⚠️  Auth service not available: {e}")


# Initialize Flask app
app = Flask(__name__, static_folder='../public', static_url_path='')

# Enable CORS
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response


# ==================== HOME & STATIC FILES ====================

@app.route('/')
def index():
    """Serve main page."""
    return send_from_directory('../public', 'index.html')


@app.route('/auth')
def auth_page():
    """Serve login/register page."""
    return send_from_directory('../public', 'auth.html')


@app.route('/<path:filename>')
def static_files(filename):
    """Serve static files."""
    return send_from_directory('../public', filename)


# ==================== CHATBOT ROUTES ====================

if CHATBOT_ENABLED:
    @app.route('/chat', methods=['POST'])
    def chat():
        """
        Chat endpoint.
        
        Request body:
        {
            "message": str,
            "session_id": str,
            "history": list (optional),
            "user_id": str (optional)
        }
        
        Response:
        {
            "reply": str,
            "tags": list,
            "session_id": str,
            "user_name": str (optional)
        }
        """
        data = request.get_json()
        
        if not data:
            return jsonify({'error': "Invalid JSON"}), 400
        
        message = data.get('message')
        session_id = data.get('session_id', 'default')
        history = data.get('history', [])
        user_id = data.get('user_id')
        
        if not message or not isinstance(message, str):
            return jsonify({'error': "Missing or invalid 'message' field"}), 400
        
        try:
            result = process_chat(message, session_id, history, user_id)
            
            response_data = {
                'reply': result['reply'],
                'session_id': session_id,
                'tags': result['tags']
            }
            
            if 'user_name' in result:
                response_data['user_name'] = result['user_name']
            
            return jsonify(response_data)
            
        except Exception as e:
            return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500
else:
    @app.route('/chat', methods=['POST'])
    def chat_disabled():
        return jsonify({'error': 'Chatbot service not available'}), 503


# ==================== PSYCHOLOGICAL TEST ROUTES ====================

if TEST_ENABLED:
    @app.route('/tests', methods=['GET'])
    def list_tests():
        """Get list of available tests."""
        tests = list_all_tests()
        return jsonify({'tests': tests})
    
    
    @app.route('/tests/<test_code>', methods=['GET'])
    def get_test(test_code):
        """Get test details."""
        test = get_test_by_code(test_code)
        
        if not test:
            return jsonify({'error': 'Test not found'}), 404
        
        return jsonify(test)
    
    
    @app.route('/tests/start', methods=['POST'])
    def start_test():
        """
        Start a new test session.
        
        Request body:
        {
            "user_id": str,
            "test_code": str
        }
        
        Response:
        {
            "session_id": int,
            "test": {...}
        }
        """
        data = request.get_json()
        
        user_id = data.get('user_id')
        test_code = data.get('test_code')
        
        if not user_id or not test_code:
            return jsonify({'error': 'Missing user_id or test_code'}), 400
        
        session_id = create_test_session(user_id, test_code)
        
        if not session_id:
            return jsonify({'error': 'Failed to start test session'}), 500
        
        test = get_test_by_code(test_code)
        
        return jsonify({
            'session_id': session_id,
            'test': test
        })
    
    
    @app.route('/tests/answer', methods=['POST'])
    def answer_question():
        """
        Save a test answer.
        
        Request body:
        {
            "session_id": int,
            "question_id": int,
            "selected_option_id": int
        }
        """
        data = request.get_json()
        
        session_id = data.get('session_id')
        question_id = data.get('question_id')
        selected_option_id = data.get('selected_option_id')
        
        if not all([session_id, question_id, selected_option_id]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        success = save_answer(session_id, question_id, selected_option_id)
        
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to save response'}), 500
    
    
    @app.route('/tests/complete', methods=['POST'])
    def complete_test():
        """
        Complete test and get results.
        
        Request body:
        {
            "session_id": int
        }
        
        Response:
        {
            "session_id": int,
            "test_code": str,
            "total_score": int,
            "interpretation": str,
            "severity_level": str,
            "recommendations": str
        }
        """
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Missing session_id'}), 400
        
        result = finish_test(session_id)
        
        if not result:
            return jsonify({'error': 'Failed to complete test'}), 500
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)
    
    
    @app.route('/tests/history', methods=['GET'])
    def test_history():
        """
        Get user test history.
        
        Query params:
        - user_id (required)
        - test_code (optional)
        - limit (optional, default 10)
        """
        user_id = request.args.get('user_id')
        test_code = request.args.get('test_code')
        limit = int(request.args.get('limit', 10))
        
        if not user_id:
            return jsonify({'error': 'Missing user_id'}), 400
        
        history = get_history(user_id, test_code, limit)
        
        return jsonify({'history': history})

else:
    @app.route('/tests', methods=['GET'])
    def tests_disabled():
        return jsonify({'error': 'Test service not available'}), 503


# ==================== AUTHENTICATION ROUTES ====================

if AUTH_ENABLED:
    @app.route('/api/auth/register', methods=['POST'])
    def register():
        """
        User registration endpoint.
        
        Request body:
        {
            "email": str,
            "password": str,
            "username": str (optional)
        }
        
        Response:
        {
            "user_id": str,
            "username": str,
            "email": str
        }
        """
        data = request.get_json()
        
        if not data:
            return jsonify({'error': "Invalid JSON"}), 400
        
        email = data.get('email')
        password = data.get('password')
        username = data.get('username')
        
        if not email or not password:
            return jsonify({'error': "Email and password are required"}), 400
        
        try:
            user_info = register_user(email, password, username)
            return jsonify(user_info), 201
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500

    
    @app.route('/api/auth/login', methods=['POST'])
    def login():
        """
        User login endpoint.
        
        Request body:
        {
            "email": str,
            "password": str
        }
        
        Response:
        {
            "user_id": str,
            "username": str,
            "email": str
        }
        """
        data = request.get_json()
        
        if not data:
            return jsonify({'error': "Invalid JSON"}), 400
        
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': "Email and password are required"}), 400
        
        try:
            user_info = login_user(email, password)
            return jsonify(user_info), 200
        except ValueError as e:
            return jsonify({'error': str(e)}), 401
        except Exception as e:
            return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500

    
    @app.route('/api/auth/user/<user_id>', methods=['GET'])
    def get_user(user_id):
        """
        Get user info by ID.
        
        Response:
        {
            "user_id": str,
            "username": str,
            "email": str
        }
        """
        try:
            user_info = get_user_by_id(user_id)
            if not user_info:
                return jsonify({'error': 'User not found'}), 404
            return jsonify(user_info), 200
        except Exception as e:
            return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500

    
    @app.route('/api/auth/user/<user_id>', methods=['PUT'])
    def update_user(user_id):
        """
        Update user profile.
        
        Request body:
        {
            "username": str (optional),
            "date_of_birth": str (optional),
            "gender": str (optional)
        }
        
        Response:
        {
            "user_id": str,
            "username": str,
            "email": str,
            "date_of_birth": str,
            "gender": str
        }
        """
        data = request.get_json()
        
        if not data:
            return jsonify({'error': "Invalid JSON"}), 400
        
        try:
            user_info = update_user_profile(user_id, **data)
            return jsonify(user_info), 200
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500
else:
    @app.route('/api/auth/register', methods=['POST'])
    @app.route('/api/auth/login', methods=['POST'])
    @app.route('/api/auth/user/<user_id>', methods=['GET', 'PUT'])
    def auth_disabled():
        """Auth service not available."""
        return jsonify({'error': 'Authentication service not available'}), 503


# ==================== HEALTH CHECK ====================

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'services': {
            'chatbot': CHATBOT_ENABLED,
            'tests': TEST_ENABLED,
            'auth': AUTH_ENABLED
        }
    })


# ==================== RUN APP ====================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 3000))
    
    print("\n" + "="*60)
    print("🚀 HELIOS - Mental Health Assistant")
    print("="*60)
    print(f"🌐 Server: http://localhost:{port}")
    print(f"💬 Chatbot: {'✅ Enabled' if CHATBOT_ENABLED else '❌ Disabled'}")
    print(f"📋 Tests: {'✅ Enabled' if TEST_ENABLED else '❌ Disabled'}")
    print(f"🔐 Auth: {'✅ Enabled' if AUTH_ENABLED else '❌ Disabled'}")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=port, debug=True)
