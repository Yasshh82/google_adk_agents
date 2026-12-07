import asyncio

from dotenv import load_dotenv

load_dotenv("session_agent/.env")

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from session_agent.agent import root_agent

APP_NAME = "session_agent"
USER_ID = "yash"


session_service = InMemorySessionService()


runner = Runner(agent=root_agent, 
                app_name=APP_NAME, 
                session_service=session_service
            )

def create_session():
    session = asyncio.run(
        session_service.create_session(app_name=APP_NAME, user_id=USER_ID)
    )
    print("New session created")
    print(f"  id:          {session.id}")
    print(f"  app_name:    {session.app_name}")
    print(f"  user_id:     {session.user_id}")
    print(f"  events:      {len(session.events)}\n")
    return session


def ask(session_id: str, text: str):
    print(f"User: {text}")
    message = types.Content(role="user", 
                            parts=[types.Part(text=text)]
                        )

    for event in runner.run(user_id=USER_ID, session_id=session_id, new_message=message):
        if event.is_final_response():
            print(f"Agent: {event.content.parts[0].text}\n")


# ---------------------------------------------------------------
# Demo
# ---------------------------------------------------------------
print("=== Conversation 1 ===")
chat_1 = create_session()
ask(chat_1.id, "Hi, my name is Yash.")
ask(chat_1.id, "What is my name?")        # same session -> remembers

print("=== Conversation 2 ===")
chat_2 = create_session()
ask(chat_2.id, "What is my name?")