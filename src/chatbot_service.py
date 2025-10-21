"""
chatbot_service.py
Chatbot logic separated from main app
"""

import os
import requests
from dotenv import load_dotenv

# Import project config
from config.prompts import (
    system_prompt as config_system_prompt, 
    vocative_instruction_template, 
    self_reference_instruction
)
from config.settings import (
    MODEL_NAME as CONFIG_MODEL_NAME, 
    TEMPERATURE as CONFIG_TEMPERATURE, 
    MAX_TOKENS as CONFIG_MAX_TOKENS, 
    TOP_P as CONFIG_TOP_P
)

# Import database helpers
try:
    from db_helper import build_user_context_prompt, save_chat_session, get_user_profile
    DB_ENABLED = True
except ImportError:
    print("⚠️  Database helper not available for chatbot.")
    DB_ENABLED = False

load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', os.getenv('MODEL_NAME', CONFIG_MODEL_NAME))
GEMINI_API_BASE = os.getenv('GEMINI_API_URL', 'https://generativelanguage.googleapis.com').rstrip('/')


def call_gemini_for_analysis(user_message: str, api_key: str):
    """Analyze user message and extract psychological tags."""
    url = f"{GEMINI_API_BASE}/v1beta/models/{GEMINI_MODEL}:generateContent"
    
    analysis_prompt = (
        "You are an AI psychological analysis assistant. Your task is to analyze the user's message and identify potential psychological themes. "
        "Based on the content, select one or more relevant tags from the predefined list. "
        "Predefined tags: ['stress', 'anxiety', 'depression', 'relationship issues', 'work-life balance', 'self-esteem', 'grief', 'childhood trauma', 'loneliness', 'anger management', 'normal'].\n"
        f"User message: {user_message}\n"
        "Return ONLY a JSON object with a 'tags' key containing an array of strings."
    )
    
    body = {
        "contents": [{"parts": [{"text": analysis_prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json"
        }
    }
    
    params = {'key': api_key}
    
    try:
        resp = requests.post(url, json=body, params=params, timeout=40)
        resp.raise_for_status()
        response_data = resp.json()
        
        text = response_data['candidates'][0]['content']['parts'][0]['text']
        
        import json
        parsed = json.loads(text)
        tags = parsed.get('tags', [])
        
        if not tags:
            tags = ['normal']
        
        return tags
        
    except Exception as e:
        print(f"Error analyzing message: {e}")
        return ['normal']


def call_gemini_for_reply(model_name: str, system_prompt: str, conversation_history: list, api_key: str):
    """Generate chatbot reply."""
    url = f"{GEMINI_API_BASE}/v1beta/models/{model_name}:generateContent"
    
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
        print(f"Error parsing reply: {e}")
        return None


def detect_vocative(message_text: str, history: list) -> str:
    """Detect user's preferred addressing style in English contexts.

    Returns a simple vocative instruction token such as 'you'. For English we default
    to neutral 'you' unless explicit preferred name/title is detected in the message.
    """
    if not message_text:
        return 'you'

    text = message_text.strip().lower()

    # If user introduces their name or asks to be addressed by a title, return 'name'
    # Simple heuristic: look for 'call me <name>' or 'my name is <name>'
    if 'call me ' in text:
        return 'name'
    if 'my name is ' in text:
        return 'name'

    return 'you'


def process_chat(message: str, session_id: str, history: list, user_id: str = None):
    """
    Main chatbot processing function.
    
    Args:
        message: User's message
        session_id: Chat session ID
        history: Conversation history
        user_id: Optional user ID for personalization
        
    Returns:
        dict: {'reply': str, 'tags': list, 'user_name': str (optional)}
    """
    # Step 1: Analyze tags
    tags = call_gemini_for_analysis(message, GEMINI_API_KEY)
    
    # Step 2: Get user context from database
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
    
    # Step 3: Detect vocative
    detected_vocative = detect_vocative(message, history)
    vocative_instruction = vocative_instruction_template.format(vocative=detected_vocative)
    
    # Step 4: Build system prompt
    system_prompt = config_system_prompt + "\n\n" + self_reference_instruction + "\n\n" + vocative_instruction
    
    if user_context:
        system_prompt += "\n\n" + user_context
    
    # Step 5: Add message to history
    history.append({'role': 'user', 'parts': [{'text': message}]})
    
    # Step 6: Generate reply
    reply_text = call_gemini_for_reply(GEMINI_MODEL, system_prompt, history, GEMINI_API_KEY)
    
    if not reply_text:
        raise Exception("No valid reply from model")
    
    # Step 7: Save to database
    if DB_ENABLED and user_id:
        try:
            save_chat_session(user_id, message, reply_text.strip(), tags)
        except Exception as e:
            print(f"⚠️  Error saving chat: {e}")
    
    # Step 8: Return result
    result = {
        'reply': reply_text.strip(),
        'tags': tags
    }
    
    if user_name:
        result['user_name'] = user_name
    
    return result


if __name__ == "__main__":
    # Test chatbot service
    print("=== Testing Chatbot Service ===\n")
    
    test_message = "Hello, I feel stressed"
    test_history = []
    
    print(f"Message: {test_message}")
    
    result = process_chat(test_message, "test-session", test_history, None)
    
    print(f"\nTags: {result['tags']}")
    print(f"Reply: {result['reply'][:100]}...")
