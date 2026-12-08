import streamlit as st

import app_service

USER_ID = "user_1"

st.set_page_config(page_title="Chatbot Agent", page_icon="🤖")

if "session_id" not in st.session_state:
    st.session_state.session_id = None


with st.sidebar:
    st.title("🎓 Your Assistant")
    st.caption(f"Logged in as: {USER_ID}")

    if st.button("➕ New chat", width="stretch"):
        st.session_state.session_id = app_service.create_session(USER_ID)
        st.rerun()

    st.subheader("Your chats")
    for s in app_service.list_sessions(USER_ID):
        is_active = s["id"] == st.session_state.session_id
        if st.button(
            s["title"],
            key=s["id"],
            width="stretch",
            type="primary" if is_active else "secondary",
        ):
            st.session_state.session_id = s["id"]
            st.rerun()



session_id = st.session_state.session_id

if session_id is None:
    st.info("Start a new chat or pick one from the sidebar.")
else:
    for msg in app_service.get_messages(USER_ID, session_id):
        with st.chat_message(msg["role"]):
            st.markdown(msg["text"])

prompt = st.chat_input("Type a message...")
if prompt:
    if session_id is None:  # first message creates a session
        session_id = app_service.create_session(USER_ID)
        st.session_state.session_id = session_id

    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = app_service.send_message(USER_ID, session_id, prompt)
        st.markdown(reply)

    st.rerun()