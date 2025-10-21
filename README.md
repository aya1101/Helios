# Helios — Mental Health Chatbot API

Helios is a mental health support chatbot built with Flask and the Gemini API. It provides:
- Empathetic, non-judgmental conversational support based on positive psychology and CBT principles
- Automatic tag extraction for psychological themes (e.g. stress, anxiety, depression)
- A friendly web chat UI with tag display and conversation history
- Subtle vocative adaptation and optional user-context-aware responses

## Quickstart

### 0. (Optional) PostgreSQL for User Context

If you want to enable user context (profiles, mood history, sessions) you can use PostgreSQL. If you encounter `psql is not recognized`, run the helper:

```powershell
.\check_postgres.ps1
```

This helper will try to locate PostgreSQL, add it to PATH, and guide you through installation if needed. For a full guide see `QUICKSTART_DATABASE.md`.

### 1. Create virtual environment

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 2. Configure

Create a `.env` file in the repository root and add your Gemini API key and optional settings:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-1.5-flash
PORT=3000
```

### 3. Run the server

Run the main application which integrates the chatbot and test services:

```powershell
python src\main_app.py
```

By default the app runs on `http://localhost:3000` (see `PORT` in `.env`).

### 4. Usage

Web UI (recommended):
- Login: `http://localhost:3000/auth`
![alt text](image-2.png)
- Chatbot: `http://localhost:3000/`
![alt text](image-3.png)
- Tests page: `http://localhost:3000/tests.html`
![alt text](image-1.png)
API (direct):
- Endpoint: `POST http://localhost:3000/chat`
- Request body (example):

```json
{
  "message": "I have been feeling anxious and having trouble sleeping...",
  "session_id": "optional-session-id",
  "history": []
}
```

Example response:

```json
{
  "reply": "I hear you — it sounds like sleep has been difficult lately. Would you like to talk about your routine?",
  "session_id": "optional-session-id",
  "tags": ["anxiety", "sleep"]
}
```

## Features

- Automatic psychological tag extraction (stress, anxiety, depression, etc.)
- Session-based conversation history
- Subtle vocative adaptation (addresses user naturally)
- Web chat UI with accessibility and responsive design
- CORS enabled for local development
- Configuration via `.env` and `src/config/`

## Project structure

```
Helios/
├── public/                # Web UI (HTML/CSS/JS)
├── src/
│   ├── main_app.py        # Main Flask app that integrates services
│   ├── chatbot_api.py     # Legacy API (kept for reference)
│   ├── chatbot_service.py # Chatbot processing logic
│   ├── test_service.py    # Test logic wrapper
│   ├── db_helper.py       # Database helpers and user context builder
│   └── config/
│       ├── prompts.py     # System prompt and templates
│       └── settings.py    # Model & runtime settings
├── SetUpFiles/            # DB schemas and seed data
├── requirements.txt
└── README.md
```

## Safety note

⚠️ Helios is a supportive tool and does not replace professional mental health care. If you or someone else is in immediate danger or crisis, please contact local emergency services or mental health hotlines.

## Development

See `src/README_SNIPPET.txt` for quick API examples (Postman, PowerShell, curl) and testing tips.
