from flask import Flask, request, jsonify, send_from_directory
import os
import requests
from dotenv import load_dotenv
from pathlib import Path
import json

# Import project prompts and settings
from config.prompts import system_prompt as config_system_prompt, vocative_instruction_template, self_reference_instruction
from config.settings import MODEL_NAME as CONFIG_MODEL_NAME, TEMPERATURE as CONFIG_TEMPERATURE, MAX_TOKENS as CONFIG_MAX_TOKENS, TOP_P as CONFIG_TOP_P

# Import database helper for user context
try:
    from db_helper import build_user_context_prompt, save_chat_session, get_user_profile
    DB_ENABLED = True
except ImportError:
    print("⚠️  Database helper not available. Running without user context.")
    DB_ENABLED = False

# Import test manager
try:
    from test_manager import (
        get_available_tests,
        get_test_details,
        start_test_session,
        save_test_response,
        complete_test_session,
        get_user_test_history,
        build_test_context_for_chatbot
    )
    TEST_ENABLED = True
except ImportError:
    print("⚠️  Test manager not available. Running without psychological tests.")
    TEST_ENABLED = False

# Tải các biến môi trường từ file .env một cách tường minh
dotenv_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

app = Flask(__name__)

# Enable CORS for local development
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

# Lấy cấu hình từ biến môi trường
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', os.getenv('MODEL_NAME', CONFIG_MODEL_NAME))
GEMINI_API_BASE = os.getenv('GEMINI_API_URL', 'https://generativelanguage.googleapis.com').rstrip('/')


def call_gemini_for_analysis(user_message: str, api_key: str):
    """
    Hàm gọi API Gemini chuyên để phân tích tin nhắn của người dùng và trả về các thẻ tâm lý.
    Sử dụng JSON mode để đảm bảo output có cấu trúc.
    """
    url = f"{GEMINI_API_BASE}/v1beta/models/{GEMINI_MODEL}:generateContent"
    
    analysis_prompt = (
        "You are an AI psychological analysis assistant. Your task is to analyze the user's message and identify potential psychological themes. "
        "Based on the content, select one or more relevant tags from the predefined list. "
        "Predefined tags: ['stress', 'anxiety', 'depression', 'relationship issues', 'work-life balance', 'self-esteem', 'grief', 'childhood trauma', 'loneliness', 'anger management', 'normal'].\n"
        "If the message is a simple greeting, casual conversation, or shows no clear signs of distress, return only the 'normal' tag. "
        "Do not add any tags that are not in the list. Your output MUST be a valid JSON object matching the provided schema."
    )

    # Gemini's JSON mode requires the prompt to be in the 'user' role
    contents = {
        "role": "user",
        "parts": [{"text": f"{analysis_prompt}\n\nUser Message: \"{user_message}\""}]
    }

    # Định nghĩa schema cho output JSON
    schema = {
        "type": "OBJECT",
        "properties": {
            "tags": {
                "type": "ARRAY",
                "items": {"type": "STRING"}
            }
        },
        "required": ["tags"]
    }
    
    body = {
        "contents": [contents],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
            "responseSchema": schema,
        }
    }
    
    params = {'key': api_key}
    
    try:
        resp = requests.post(url, json=body, params=params, timeout=30)
        resp.raise_for_status()
        response_data = resp.json()
        
        # Trích xuất và parse chuỗi JSON từ response
        json_string = response_data['candidates'][0]['content']['parts'][0]['text']
        parsed_json = json.loads(json_string)
        return parsed_json.get("tags", ["error_parsing"])
        
    except (requests.exceptions.RequestException, KeyError, IndexError, json.JSONDecodeError) as e:
        print(f"Error during analysis call: {e}")
        # Trả về tag lỗi nếu có vấn đề xảy ra
        return ["analysis_failed"]


def call_gemini_for_reply(model_name: str, system_prompt: str, conversation_history: list, api_key: str):
    """
    Hàm gọi API Gemini để tạo ra phản hồi trò chuyện.
    """
    url = f"{GEMINI_API_BASE}/v1beta/models/{model_name}:generateContent"
    
    # Use configuration values imported from config.settings where appropriate
    body = {
        "contents": conversation_history,
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {
            "temperature": float(os.getenv('TEMPERATURE', CONFIG_TEMPERATURE)),
            "topP": float(os.getenv('TOP_P', CONFIG_TOP_P)),
            "maxOutputTokens": int(os.getenv('MAX_TOKENS', CONFIG_MAX_TOKENS))
        }
    }
    
    params = {'key': api_key}
    resp = requests.post(url, json=body, params=params, timeout=40)
    resp.raise_for_status() 
    
    response_data = resp.json()
    
    try:
        text = response_data['candidates'][0]['content']['parts'][0]['text']
        return text
    except (KeyError, IndexError) as e:
        print(f"Error parsing reply response: {e}")
        return None


@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    if not data:
        return jsonify({'error': "Invalid JSON"}), 400

    message = data.get('message')
    session_id = data.get('session_id', 'default')
    history = data.get('history', [])
    user_id = data.get('user_id')  # Nhận user_id từ request (optional)

    if not message or not isinstance(message, str):
        return jsonify({'error': "Missing or invalid 'message' field"}), 400

    # Bước 1: Phân tích tin nhắn để lấy thẻ tâm lý
    tags = call_gemini_for_analysis(message, GEMINI_API_KEY)

    # Bước 2: Lấy user context từ database (nếu có user_id và DB enabled)
    user_context = ""
    user_name = None
    
    if DB_ENABLED and user_id:
        try:
            user_context = build_user_context_prompt(user_id)
            profile = get_user_profile(user_id)
            if profile:
                user_name = profile.get('username')
        except Exception as e:
            print(f"⚠️  Error fetching user context: {e}")
            user_context = ""

        # Detect user's vocative preference (English-friendly)
        def detect_vocative(message_text: str, history: list) -> str:
            """Simple English-safe vocative detection.

            Returns 'you' by default. If user explicitly states a preferred form (e.g. "call me ..."),
            returns 'name' so the assistant can prefer using the provided name.
            """
            if not message_text:
                return 'you'

            text = message_text.strip().lower()
            if 'call me ' in text or 'my name is ' in text:
                return 'name'
            return 'you'

    detected_vocative = detect_vocative(message, history)
    vocative_instruction = vocative_instruction_template.format(vocative=detected_vocative)

    # Compose final system prompt: base + self-reference + vocative + user context
    system_prompt = config_system_prompt + "\n\n" + self_reference_instruction + "\n\n" + vocative_instruction
    
    if user_context:
        system_prompt += "\n\n" + user_context

    
    history.append({'role': 'user', 'parts': [{'text': message}]})

    try:
        # Bước 3: Tạo phản hồi trò chuyện dựa trên lịch sử và user context
        reply_text = call_gemini_for_reply(GEMINI_MODEL, system_prompt, history, GEMINI_API_KEY)
        
        if reply_text:
            # Bước 4: Lưu chat session vào database (nếu có user_id)
            if DB_ENABLED and user_id:
                try:
                    save_chat_session(user_id, message, reply_text.strip(), tags)
                except Exception as e:
                    print(f"⚠️  Error saving chat session: {e}")
            
            # Trả về cả câu trả lời và các thẻ đã phân tích
            response_data = {
                'reply': reply_text.strip(), 
                'session_id': session_id,
                'tags': tags
            }
            
            # Thêm user_name vào response nếu có (để UI có thể hiển thị)
            if user_name:
                response_data['user_name'] = user_name
                
            return jsonify(response_data)
        else:
            return jsonify({'error': 'No valid reply from model'}), 502

    except requests.exceptions.HTTPError as e:
        status = e.response.status_code
        try:
            body = e.response.json()
        except Exception:
            body = e.response.text
        return jsonify({'error': 'Upstream API error', 'status': status, 'detail': body}), 502
    
    except Exception as e:
        return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500


# ==================== PSYCHOLOGICAL TEST ENDPOINTS ====================

if TEST_ENABLED:
    @app.route('/tests', methods=['GET'])
    def list_tests():
        """Get list of available psychological tests."""
        tests = get_available_tests()
        return jsonify({'tests': tests})


    @app.route('/tests/<test_code>', methods=['GET'])
    def get_test(test_code):
        """Get details of a specific test with questions and options."""
        test = get_test_details(test_code)
        
        if not test:
            return jsonify({'error': 'Test not found'}), 404
        
        return jsonify(test)


    @app.route('/tests/start', methods=['POST'])
    def api_start_test():
        """Start a new test session."""
        data = request.get_json()
        
        user_id = data.get('user_id')
        test_code = data.get('test_code')
        
        if not user_id or not test_code:
            return jsonify({'error': 'Missing user_id or test_code'}), 400
        
        session_id = start_test_session(user_id, test_code)
        
        if not session_id:
            return jsonify({'error': 'Failed to start test session'}), 500
        
        test = get_test_details(test_code)
        
        return jsonify({
            'session_id': session_id,
            'test': test
        })


    @app.route('/tests/answer', methods=['POST'])
    def api_save_answer():
        """Save a test answer."""
        data = request.get_json()
        
        session_id = data.get('session_id')
        question_id = data.get('question_id')
        selected_option_id = data.get('selected_option_id')
        
        if not all([session_id, question_id, selected_option_id]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        success = save_test_response(session_id, question_id, selected_option_id)
        
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to save response'}), 500


    @app.route('/tests/complete', methods=['POST'])
    def api_complete_test():
        """Complete test and get results."""
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Missing session_id'}), 400
        
        result = complete_test_session(session_id)
        
        if not result:
            return jsonify({'error': 'Failed to complete test'}), 500
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)


    @app.route('/tests/history', methods=['GET'])
    def api_test_history():
        """Get user test history."""
        user_id = request.args.get('user_id')
        test_code = request.args.get('test_code')
        limit = int(request.args.get('limit', 10))
        
        if not user_id:
            return jsonify({'error': 'Missing user_id'}), 400
        
        history = get_user_test_history(user_id, test_code, limit)
        
        return jsonify({'history': history})


# Serve static files from public/ folder
@app.route('/')
def index():
    public_dir = Path(__file__).resolve().parent.parent / 'public'
    return send_from_directory(public_dir, 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    public_dir = Path(__file__).resolve().parent.parent / 'public'
    return send_from_directory(public_dir, filename)


if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)

