import asyncio

from dotenv import load_dotenv
load_dotenv("chatbot_agent/.env")

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from chatbot_agent.agent import root_agent

APP_NAME = "chatbot_agent"

session_service = DatabaseSessionService(db_url="sqlite+aiosqlite:///./sessions.db")

runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

def create_session(user_id: str) -> str:
    session = asyncio.run(
        session_service.create_session(app_name=APP_NAME, user_id=user_id)
    )
    return session


def send_message(user_id: str, session_id: str, text: str) -> str:
    message = types.Content(role="user", parts=[types.Part(text=text)])
    reply = ""
    for event in runner.run(user_id=user_id, session_id=session_id, new_message=message):
        if event.is_final_response():
            reply = _event_text(event)
    return reply


def get_messages(user_id: str, session_id: str) -> list[dict]:
    session = asyncio.run(
        session_service.get_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
    )
    messages = []
    for event in session.events:
        text = _event_text(event)
        if text:
            role = "user" if event.author == "user" else "assistant"
            messages.append({"role": role, "text": text})
    return messages


def list_session(user_id: str) -> list[dict]:
    sessions = asyncio.run(
        session_service.list_sessions(app_name=APP_NAME, user_id=user_id)
    )
    sessions = sorted(response.sessions, key=lambda s: s.last_updated_at, reverse=True)

    result = []
    for s in sessions:
        messages = get_messages(user_id, s.id)
        title = messages[0]["text"][:40] if messages else "New Chat"
        result.append({"id": s.id, "title": title})

    return result


def _event_text(event) -> str:
    if not event.content or not event.content.parts:
        return ""
    return "".join(part.text or "" for part in event.content.parts)