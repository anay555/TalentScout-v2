"""Streamlit entry point for the TalentScout hiring assistant."""

from __future__ import annotations

import streamlit as st

from talentscout.chatbot import handle_user_message, initial_greeting
from talentscout.config import load_config
from talentscout.llm import AnthropicService
from talentscout.session import (add_message, init_session_state,
                                 reset_session_state)
from talentscout.ui import (apply_theme, render_current_prompt, render_header,
                            render_messages, render_progress, render_sidebar,
                            render_stage_tracker, render_summary_cards)

st.set_page_config(
    page_title="TalentScout Hiring Assistant",
    page_icon=":briefcase:",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def get_llm_service(api_key: str | None, model: str, enabled: bool) -> AnthropicService:
    """Cache the optional Anthropic client across Streamlit reruns."""

    return AnthropicService(api_key=api_key, model=model, enabled=enabled)


config = load_config(st.secrets)
llm = get_llm_service(
    api_key=config.anthropic_api_key,
    model=config.anthropic_model,
    enabled=config.llm_enabled,
)

init_session_state(st.session_state)
if not st.session_state["messages"]:
    add_message(st.session_state, "assistant", initial_greeting())

apply_theme()

if render_sidebar(st.session_state, llm.status_label):
    reset_session_state(st.session_state)
    add_message(st.session_state, "assistant", initial_greeting())
    st.rerun()

render_header(llm.status_label, config.anthropic_model)
render_summary_cards(st.session_state)
render_progress(st.session_state)
render_stage_tracker(st.session_state)
render_current_prompt(st.session_state)
messages_placeholder = st.empty()

if st.session_state.get("ended"):
    with messages_placeholder:
        render_messages(st.session_state)
    st.markdown(
        "<div class='ts-completion'>Screening session complete. The profile is ready for recruiter review.</div>",
        unsafe_allow_html=True,
    )
    if st.button("Start another screening", type="primary"):
        reset_session_state(st.session_state)
        add_message(st.session_state, "assistant", initial_greeting())
        st.rerun()
else:
    if "pending_user_text" in st.session_state:
        user_text = st.session_state.pop("pending_user_text")
        full_reply = ""
        for chunk in handle_user_message(st.session_state, user_text, llm):
            full_reply += chunk
            with messages_placeholder:
                render_messages(st.session_state, streaming_content=full_reply)
        add_message(st.session_state, "assistant", full_reply)
        st.rerun()
    else:
        with messages_placeholder:
            render_messages(st.session_state)

        user_text = st.chat_input("Reply to Scout...")
        if user_text:
            add_message(st.session_state, "user", user_text)
            st.session_state["pending_user_text"] = user_text
            st.rerun()
