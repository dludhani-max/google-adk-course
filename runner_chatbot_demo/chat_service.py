
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# 1. ENVIRONMENT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

# Verify that the .env file exists
if not ENV_FILE.is_file():
    raise FileNotFoundError(
        f".env file not found at: {ENV_FILE}"
    )

# Load environment variables before importing the agent
load_dotenv(dotenv_path=ENV_FILE)

# Validate Gemini API key
if not os.getenv("GOOGLE_API_KEY", "").strip():
    raise ValueError(
        "GOOGLE_API_KEY is missing. "
        "Please check your .env file."
    )

print("Environment configuration loaded successfully.")


# ============================================================
# 2. GOOGLE ADK IMPORTS
# ============================================================

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from chatbot_agent.agent import root_agent


# ============================================================
# 3. APPLICATION CONFIGURATION
# ============================================================

APP_NAME = "chatbot_agent"

# Use an absolute path for the SQLite database
DB_PATH = BASE_DIR / "sessions.db"
DB_URL = f"sqlite+aiosqlite:///{DB_PATH.as_posix()}"


# ============================================================
# 4. SESSION SERVICE
# ============================================================

session_service = DatabaseSessionService(
    db_url=DB_URL
)


# ============================================================
# 5. ADK RUNNER
# ============================================================

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)


# ============================================================
# 6. CREATE A NEW SESSION
# ============================================================

def create_session(user_id: str) -> str:

    session = asyncio.run(
        session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id
        )
    )

    return session.id


# ============================================================
# 7. SEND A MESSAGE TO THE AGENT
# ============================================================

def send_message(
    user_id: str,
    session_id: str,
    text: str
) -> str:

    if not text.strip():
        return ""

    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )

    reply = ""

    for event in runner.run(
        user_id=user_id,
        session_id=session_id,
        new_message=message
    ):

        if event.is_final_response():
            event_text = _event_text(event)

            if event_text:
                reply = event_text

    return reply


# ============================================================
# 8. RETRIEVE CONVERSATION HISTORY
# ============================================================

def get_messages(
    user_id: str,
    session_id: str
) -> list[dict]:

    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
    )

    # Handle a missing or deleted session
    if session is None:
        return []

    messages = []

    for event in session.events:

        text = _event_text(event)

        if text:

            role = (
                "user"
                if event.author == "user"
                else "assistant"
            )

            messages.append({
                "role": role,
                "text": text
            })

    return messages


# ============================================================
# 9. LIST ALL USER SESSIONS
# ============================================================

def list_sessions(user_id: str) -> list[dict]:

    response = asyncio.run(
        session_service.list_sessions(
            app_name=APP_NAME,
            user_id=user_id
        )
    )

    sessions = sorted(
        response.sessions,
        key=lambda session: session.last_update_time,
        reverse=True
    )

    result = []

    for session in sessions:

        messages = get_messages(
            user_id,
            session.id
        )

        title = (
            messages[0]["text"][:40]
            if messages
            else "New chat"
        )

        result.append({
            "id": session.id,
            "title": title
        })

    return result


# ============================================================
# 10. EXTRACT TEXT FROM ADK EVENTS
# ============================================================

def _event_text(event) -> str:

    if not event.content or not event.content.parts:
        return ""

    return "".join(
        part.text or ""
        for part in event.content.parts
        if not getattr(part, "thought", False)
    )
