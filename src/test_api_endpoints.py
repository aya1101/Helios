"""
API endpoints cho psychological tests.
Thêm vào chatbot_api.py
"""

from test_manager import (
    get_available_tests,
    get_test_details,
    start_test_session,
    save_test_response,
    complete_test_session,
    get_user_test_history,
    build_test_context_for_chatbot
)

# ==================== TEST ENDPOINTS ====================

@app.route('/tests', methods=['GET'])
def list_tests():
    """Lấy danh sách các bài test có sẵn."""
    tests = get_available_tests()
    return jsonify({'tests': tests})


@app.route('/tests/<test_code>', methods=['GET'])
def get_test(test_code):
    """Lấy chi tiết một bài test với câu hỏi và options."""
    test = get_test_details(test_code)
    
    if not test:
        return jsonify({'error': 'Test not found'}), 404
    
    return jsonify(test)


@app.route('/tests/start', methods=['POST'])
def api_start_test():
    """
    Bắt đầu làm bài test.
    
    Body: {
        "user_id": "uuid",
        "test_code": "PHQ9"
    }
    
    Returns: {
        "session_id": 123,
        "test": {...}
    }
    """
    data = request.get_json()
    
    user_id = data.get('user_id')
    test_code = data.get('test_code')
    
    if not user_id or not test_code:
        return jsonify({'error': 'Missing user_id or test_code'}), 400
    
    # Start session
    session_id = start_test_session(user_id, test_code)
    
    if not session_id:
        return jsonify({'error': 'Failed to start test session'}), 500
    
    # Get test details
    test = get_test_details(test_code)
    
    return jsonify({
        'session_id': session_id,
        'test': test
    })


@app.route('/tests/answer', methods=['POST'])
def api_save_answer():
    """
    Lưu câu trả lời.
    
    Body: {
        "session_id": 123,
        "question_id": 45,
        "selected_option_id": 67
    }
    
    Returns: {
        "success": true
    }
    """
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
    """
    Hoàn thành bài test và nhận kết quả.
    
    Body: {
        "session_id": 123
    }
    
    Returns: {
        "session_id": 123,
        "test_code": "PHQ9",
        "total_score": 15,
        "interpretation": "Trầm cảm trung bình",
        "severity_level": "moderate",
        "recommendations": "Nên gặp chuyên gia..."
    }
    """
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
    """
    Lấy lịch sử làm bài test.
    
    Query params:
        - user_id (required)
        - test_code (optional)
        - limit (optional, default 10)
    
    Returns: {
        "history": [...]
    }
    """
    user_id = request.args.get('user_id')
    test_code = request.args.get('test_code')
    limit = int(request.args.get('limit', 10))
    
    if not user_id:
        return jsonify({'error': 'Missing user_id'}), 400
    
    history = get_user_test_history(user_id, test_code, limit)
    
    return jsonify({'history': history})
