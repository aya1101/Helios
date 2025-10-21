"""
test_service.py
Psychological test logic separated from main app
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


# Simple wrapper functions for clarity

def list_all_tests():
    """Get list of all available psychological tests."""
    return get_available_tests()


def get_test_by_code(test_code: str):
    """Get full test details including questions and options."""
    return get_test_details(test_code)


def create_test_session(user_id: str, test_code: str):
    """Start a new test session for user."""
    return start_test_session(user_id, test_code)


def save_answer(session_id: int, question_id: int, selected_option_id: int):
    """Save user's answer to a question."""
    return save_test_response(session_id, question_id, selected_option_id)


def finish_test(session_id: int):
    """Complete test and calculate results."""
    return complete_test_session(session_id)


def get_history(user_id: str, test_code: str = None, limit: int = 10):
    """Get user's test history."""
    return get_user_test_history(user_id, test_code, limit)


def get_test_context(user_id: str):
    """Get test results context for chatbot."""
    return build_test_context_for_chatbot(user_id)


if __name__ == "__main__":
    # Test the service
    print("=== Testing Test Service ===\n")
    
    tests = list_all_tests()
    print(f"Available tests: {len(tests)}")
    for test in tests:
        print(f"  - {test['test_code']}: {test['test_name']}")
    
    if tests:
        details = get_test_by_code(tests[0]['test_code'])
        print(f"\n{details['test_name']}")
        print(f"Questions: {len(details['questions'])}")
        print(f"First question: {details['questions'][0]['question_text'][:50]}...")
