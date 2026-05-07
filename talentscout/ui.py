"""Streamlit rendering helpers."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from .constants import FIELD_LABELS, INFO_FIELDS
from .session import profile_completion

STAGE_LABELS = {
    "collecting": "Profile",
    "technical": "Technical",
    "completed": "Complete",
}


def apply_theme() -> None:
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

:root {
  --ts-bg-dark: #0b0f19;
  --ts-panel: rgba(18, 24, 38, 0.6);
  --ts-panel-soft: rgba(255, 255, 255, 0.03);
  --ts-ink: #f8fafc;
  --ts-muted: #94a3b8;
  --ts-soft: #64748b;
  --ts-line: rgba(255, 255, 255, 0.1);
  --ts-line-soft: rgba(255, 255, 255, 0.05);
  --ts-accent: #06b6d4; /* Cyan */
  --ts-accent-2: #8b5cf6; /* Violet */
  --ts-rose: #f43f5e;
  --ts-warn: #f59e0b;
  --ts-success: #10b981;
  --ts-shadow: 0 18px 45px rgba(0, 0, 0, 0.4);
  --ts-shadow-soft: 0 10px 24px rgba(0, 0, 0, 0.2);
}

.stApp {
  background: 
    radial-gradient(circle at 15% 50%, rgba(6, 182, 212, 0.15), transparent 25%),
    radial-gradient(circle at 85% 30%, rgba(139, 92, 246, 0.15), transparent 25%),
    var(--ts-bg-dark);
  color: var(--ts-ink);
  font-family: 'Outfit', sans-serif !important;
}

.block-container {
  max-width: 1180px;
  padding-top: 1.25rem;
  padding-bottom: 2rem;
}

#MainMenu, header, footer { visibility: hidden; }

/* Force fonts on all elements */
* { font-family: 'Outfit', sans-serif !important; }

section[data-testid="stSidebar"] {
  background: rgba(11, 15, 25, 0.85);
  border-right: 1px solid var(--ts-line);
  backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] h3 { color: #fff; }
section[data-testid="stSidebar"] .stButton > button {
  background: rgba(255,255,255,0.05) !important;
  color: #fff !important;
  border-color: var(--ts-line) !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
  background: rgba(255,255,255,0.1) !important;
}

.ts-topbar, .ts-panel, .ts-chat-shell, .ts-prompt-card, .ts-progress-shell, .ts-completion {
  box-sizing: border-box;
}

.ts-topbar {
  position: relative;
  background: rgba(20, 26, 40, 0.7);
  border: 1px solid var(--ts-line);
  border-radius: 12px;
  padding: 1.2rem;
  margin-bottom: 1rem;
  box-shadow: var(--ts-shadow);
  overflow: hidden;
  backdrop-filter: blur(12px);
}
.ts-topbar::after {
  content: "";
  position: absolute;
  left: 0; right: 0; bottom: 0; height: 3px;
  background: linear-gradient(90deg, var(--ts-accent), var(--ts-accent-2));
}
.ts-header-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 1rem;
  align-items: center;
}
.ts-brand {
  display: flex; gap: 0.85rem; align-items: center;
}
.ts-mark {
  width: 48px; height: 48px;
  border-radius: 10px;
  display: grid; place-items: center;
  color: #fff; font-weight: 800; font-size: 1.2rem;
  background: linear-gradient(135deg, var(--ts-accent), var(--ts-accent-2));
  box-shadow: 0 0 20px rgba(6, 182, 212, 0.4);
}
.ts-title {
  color: #fff; font-size: 2rem; font-weight: 700; margin: 0; line-height: 1.1;
}
.ts-subtitle {
  color: var(--ts-muted); font-size: 0.95rem; margin-top: 0.25rem; font-weight: 300;
}
.ts-status-strip {
  display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 0.5rem;
}
.ts-pill {
  display: inline-flex; align-items: center;
  border: 1px solid var(--ts-line);
  border-radius: 20px;
  color: var(--ts-muted); background: rgba(255,255,255,0.05);
  font-size: 0.8rem; padding: 0.4rem 0.8rem;
  backdrop-filter: blur(8px);
}
.ts-pill strong { color: #fff; font-weight: 600; margin-right: 0.3rem; }

.ts-dashboard-grid {
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.8rem; margin: 0 0 1.2rem;
}
.ts-stat-card {
  position: relative;
  background: var(--ts-panel);
  border: 1px solid var(--ts-line);
  border-radius: 12px; padding: 1.2rem;
  box-shadow: var(--ts-shadow-soft);
  backdrop-filter: blur(12px);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.2s ease, border-color 0.2s ease;
}
.ts-stat-card::before {
  content: ""; position: absolute; inset: 0 auto 0 0; width: 4px;
  background: linear-gradient(180deg, var(--ts-accent), var(--ts-accent-2));
  border-radius: 4px 0 0 4px;
}
.ts-stat-card:hover {
  transform: translateY(-4px);
  border-color: rgba(6, 182, 212, 0.5);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
}
.ts-stat-label {
  color: var(--ts-muted); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;
}
.ts-stat-value {
  color: #fff; font-size: 1.5rem; font-weight: 700; margin-top: 0.5rem;
}
.ts-stat-note {
  color: var(--ts-soft); font-size: 0.8rem; margin-top: 0.2rem;
}

.ts-panel {
  background: var(--ts-panel); border: 1px solid var(--ts-line);
  border-radius: 12px; padding: 1.2rem; box-shadow: var(--ts-shadow-soft);
  backdrop-filter: blur(12px);
}
.ts-section-title {
  color: #fff; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1px;
  font-weight: 700; margin-bottom: 0.8rem;
}

.ts-stage-track {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.6rem; margin: 0.8rem 0 1.2rem;
}
.ts-stage-item {
  border: 1px solid var(--ts-line); background: rgba(255,255,255,0.02);
  border-radius: 10px; padding: 0.8rem;
  transition: all 0.3s ease;
}
.ts-stage-item.active {
  border-color: var(--ts-accent); background: rgba(6, 182, 212, 0.08);
  box-shadow: 0 0 15px rgba(6, 182, 212, 0.2);
}
.ts-stage-item.done {
  border-color: rgba(16, 185, 129, 0.4); background: rgba(16, 185, 129, 0.05);
}
.ts-stage-kicker { color: var(--ts-muted); font-size: 0.75rem; font-weight: 600; }
.ts-stage-name { color: #fff; font-size: 0.95rem; font-weight: 600; margin-top: 0.2rem; }

.ts-prompt-card {
  background: linear-gradient(135deg, rgba(20,26,40,0.8), rgba(30,40,60,0.6));
  border: 1px solid var(--ts-line);
  border-left: 4px solid var(--ts-accent-2);
  border-radius: 12px; padding: 1.2rem; margin: 0.8rem 0 1.2rem;
  box-shadow: var(--ts-shadow); backdrop-filter: blur(12px);
}
.ts-prompt-text { color: #fff; font-size: 1.05rem; line-height: 1.6; font-weight: 400; }

.ts-chat-shell {
  background: var(--ts-panel); border: 1px solid var(--ts-line);
  border-radius: 12px; padding: 1.5rem; box-shadow: var(--ts-shadow);
  backdrop-filter: blur(12px);
}
.ts-chat-label {
  color: var(--ts-muted); font-size: 0.85rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 1px; margin-bottom: 1rem;
}

@keyframes slideUpFade {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}

.ts-message {
  display: flex; gap: 0.8rem; align-items: flex-start; margin-bottom: 1.2rem;
  animation: slideUpFade 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
.ts-message.user { flex-direction: row-reverse; }

.ts-avatar {
  width: 38px; height: 38px; border-radius: 10px;
  display: grid; place-items: center; color: #fff; font-size: 0.85rem; font-weight: 700;
  flex: 0 0 38px; box-shadow: 0 4px 10px rgba(0,0,0,0.2);
}
.ts-avatar.assistant { background: linear-gradient(135deg, var(--ts-accent-2), #3b82f6); }
.ts-avatar.user { background: linear-gradient(135deg, #10b981, #059669); }

.ts-bubble-wrap { max-width: min(80%, 800px); }
.ts-message.user .ts-bubble-wrap { text-align: right; }

.ts-bubble {
  display: inline-block; text-align: left; border-radius: 12px;
  padding: 0.9rem 1.1rem; line-height: 1.6; font-size: 1rem;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
.ts-bubble.assistant {
  background: rgba(255,255,255,0.05); color: #fff; border: 1px solid var(--ts-line);
}
.ts-bubble.user {
  background: linear-gradient(135deg, var(--ts-accent), var(--ts-accent-2));
  color: #fff; border: 1px solid rgba(255,255,255,0.2);
}
.ts-time { color: var(--ts-soft); font-size: 0.75rem; margin-top: 0.4rem; font-weight: 500;}

.ts-row {
  display: grid; grid-template-columns: minmax(90px, 35%) 1fr; gap: 0.8rem;
  padding: 0.6rem 0; border-bottom: 1px solid var(--ts-line-soft);
}
.ts-row:last-child { border-bottom: none; }
.ts-key { color: var(--ts-muted); font-size: 0.85rem; font-weight: 500; }
.ts-value { color: #fff; font-size: 0.9rem; font-weight: 600; }

.ts-field-grid { display: grid; gap: 0.5rem; }
.ts-field-chip {
  display: flex; justify-content: space-between; align-items: center;
  padding: 0.6rem 0.8rem; border: 1px solid var(--ts-line);
  border-radius: 8px; background: rgba(255,255,255,0.02);
  transition: all 0.2s ease;
}
.ts-field-chip:hover { border-color: rgba(255,255,255,0.2); background: rgba(255,255,255,0.05); }
.ts-field-chip.complete {
  background: rgba(16, 185, 129, 0.1); border-color: rgba(16, 185, 129, 0.3);
}
.ts-field-name { color: #fff; font-size: 0.85rem; font-weight: 500; }
.ts-field-state { color: var(--ts-muted); font-size: 0.75rem; font-weight: 600; }
.ts-field-chip.complete .ts-field-state { color: var(--ts-success); }

.ts-warning {
  color: #fbbf24; background: rgba(245, 158, 11, 0.1);
  border: 1px solid rgba(245, 158, 11, 0.3);
  border-radius: 8px; padding: 0.8rem 1rem; font-size: 0.85rem; font-weight: 500;
}

.ts-completion {
  background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.4);
  color: #34d399; border-radius: 12px; padding: 1rem 1.2rem;
  font-weight: 600; margin-top: 1.2rem; text-align: center;
}

.stButton > button {
  border-radius: 8px !important; border: 1px solid var(--ts-line) !important;
  font-weight: 600 !important; color: #fff !important;
  background: rgba(255,255,255,0.05) !important;
  transition: all 0.2s ease !important;
}
.stButton > button:hover {
  transform: translateY(-2px);
  background: rgba(255,255,255,0.1) !important;
  border-color: rgba(255,255,255,0.3) !important;
  box-shadow: 0 8px 20px rgba(0,0,0,0.3) !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--ts-accent), var(--ts-accent-2)) !important;
  border: none !important; box-shadow: 0 4px 15px rgba(6, 182, 212, 0.4) !important;
}
.stButton > button[kind="primary"]:hover {
  box-shadow: 0 8px 25px rgba(6, 182, 212, 0.6) !important;
}

div[data-testid="stChatInput"] { background: transparent; }
div[data-testid="stChatInput"] textarea {
  border-radius: 12px !important; border: 1px solid var(--ts-line) !important;
  background: var(--ts-panel) !important; color: #fff !important;
  box-shadow: var(--ts-shadow) !important; font-size: 1rem !important;
  padding: 1rem !important; backdrop-filter: blur(12px);
}
div[data-testid="stChatInput"] textarea:focus {
  border-color: var(--ts-accent) !important; box-shadow: 0 0 0 2px rgba(6, 182, 212, 0.3) !important;
}

.ts-progress-shell {
  background: var(--ts-panel); border: 1px solid var(--ts-line);
  border-radius: 12px; padding: 1rem 1.2rem; box-shadow: var(--ts-shadow-soft);
  margin-bottom: 1rem; backdrop-filter: blur(12px);
}
.ts-progress-head {
  display: flex; justify-content: space-between; gap: 1rem;
  color: var(--ts-muted); font-size: 0.85rem; font-weight: 700;
  margin-bottom: 0.6rem; text-transform: uppercase; letter-spacing: 1px;
}
.ts-progress-rail {
  height: 10px; border-radius: 10px; background: rgba(255,255,255,0.05);
  overflow: hidden; box-shadow: inset 0 2px 4px rgba(0,0,0,0.2);
}
.ts-progress-fill {
  height: 100%; border-radius: 10px;
  background: linear-gradient(90deg, var(--ts-accent), var(--ts-accent-2));
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

@media (max-width: 860px) {
  .ts-header-grid, .ts-dashboard-grid, .ts-stage-track { grid-template-columns: 1fr; }
  .ts-status-strip { justify-content: flex-start; }
  .ts-bubble-wrap { max-width: 90%; }
}
</style>
        """,
        unsafe_allow_html=True,
    )


def _stage_label(state: Any) -> str:
    return STAGE_LABELS.get(str(state.get("stage", "collecting")), "Profile")


def _current_step(state: Any) -> str:
    stage = state.get("stage", "collecting")
    if stage == "technical":
        total = len(state.get("technical_questions", [])) or 0
        current = (
            min(total, len(state.get("technical_answers", [])) + 1) if total else 1
        )
        return f"{current} of {total or '?'}"
    if stage == "completed":
        return "Done"
    filled = sum(1 for field in INFO_FIELDS if state["candidate_info"].get(field))
    return f"{min(filled + 1, len(INFO_FIELDS))} of {len(INFO_FIELDS)}"


def _tech_stack_summary(state: Any) -> str:
    value = state["candidate_info"].get("tech_stack")
    if not value:
        return "Pending"
    parts = [part.strip() for part in str(value).split(",") if part.strip()]
    if len(parts) <= 2:
        return ", ".join(parts)
    return f"{parts[0]}, {parts[1]} +{len(parts) - 2}"


def _sentiment_label(scores: list[float]) -> str:
    if not scores:
        return "Neutral ⚪"
    recent = scores[-3:]
    avg = sum(recent) / len(recent)
    if avg >= 0.05:
        return "Positive 🟢"
    elif avg <= -0.05:
        return "Negative 🔴"
    return "Neutral ⚪"


def render_header(llm_status: str, model: str) -> None:
    st.markdown(
        f"""
<div class="ts-topbar">
  <div class="ts-header-grid">
    <div class="ts-brand">
      <div class="ts-mark">TS</div>
      <div>
        <div class="ts-title">TalentScout</div>
        <div class="ts-subtitle">Initial technical screening workspace</div>
      </div>
    </div>
    <div class="ts-status-strip">
      <span class="ts-pill"><strong>Runtime</strong>&nbsp;{html.escape(llm_status)}</span>
      <span class="ts-pill"><strong>Model</strong>&nbsp;{html.escape(model)}</span>
    </div>
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_summary_cards(state: Any) -> None:
    progress = profile_completion(state["candidate_info"])
    answered = len(state.get("technical_answers", []))
    total_questions = len(state.get("technical_questions", []))
    cards = [
        ("Stage", _stage_label(state), _current_step(state)),
        ("Profile", f"{progress}%", "completion"),
        ("Technical", f"{answered}/{total_questions}", "answered"),
        ("Stack", _tech_stack_summary(state), "focus"),
    ]
    card_html = "".join(
        "<div class='ts-stat-card'>"
        f"<div class='ts-stat-label'>{html.escape(label)}</div>"
        f"<div class='ts-stat-value'>{html.escape(value)}</div>"
        f"<div class='ts-stat-note'>{html.escape(note)}</div>"
        "</div>"
        for label, value, note in cards
    )
    st.markdown(
        f"<div class='ts-dashboard-grid'>{card_html}</div>", unsafe_allow_html=True
    )


def render_progress(state: Any) -> None:
    progress = profile_completion(state["candidate_info"])
    st.markdown(
        f"""
<div class="ts-progress-shell">
  <div class="ts-progress-head">
    <span>Profile completion</span>
    <span>{progress}%</span>
  </div>
  <div class="ts-progress-rail">
    <div class="ts-progress-fill" style="width:{progress}%"></div>
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_stage_tracker(state: Any) -> None:
    stage = state.get("stage", "collecting")
    order = ["collecting", "technical", "completed"]
    current_index = order.index(stage) if stage in order else 0
    items = []
    for index, key in enumerate(order):
        css_class = (
            "active"
            if index == current_index
            else "done" if index < current_index else ""
        )
        items.append(f"""
<div class="ts-stage-item {css_class}">
  <div class="ts-stage-kicker">Step {index + 1}</div>
  <div class="ts-stage-name">{html.escape(STAGE_LABELS[key])}</div>
</div>
            """)
    st.markdown(
        f"<div class='ts-stage-track'>{''.join(items)}</div>", unsafe_allow_html=True
    )


def latest_assistant_prompt(state: Any) -> str | None:
    for message in reversed(state["messages"]):
        if message.get("role") == "assistant":
            content = str(message.get("content", "")).strip()
            question_lines = [
                line.strip()
                for line in content.splitlines()
                if line.strip().startswith(("Profile question", "Technical question"))
            ]
            return question_lines[-1] if question_lines else content
    return None


def render_current_prompt(state: Any) -> None:
    if state.get("ended"):
        return
    prompt = latest_assistant_prompt(state)
    if not prompt:
        return

    st.markdown(
        f"""
<div class="ts-prompt-card">
  <div class="ts-section-title">Current Prompt</div>
  <div class="ts-prompt-text">{html.escape(prompt).replace(chr(10), "<br>")}</div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_messages(state: Any, streaming_content: str | None = None) -> None:
    chat_items = []
    for message in state["messages"]:
        role = "assistant" if message["role"] == "assistant" else "user"
        avatar = "TS" if role == "assistant" else "You"
        content = html.escape(str(message.get("content", ""))).replace("\n", "<br>")
        time = html.escape(str(message.get("time", "")))
        chat_items.append(f"""
<div class="ts-message {role}">
  <div class="ts-avatar {role}">{html.escape(avatar)}</div>
  <div class="ts-bubble-wrap">
    <div class="ts-bubble {role}">{content}</div>
    <div class="ts-time">{time}</div>
  </div>
</div>
            """)

    if streaming_content is not None:
        content = html.escape(streaming_content).replace("\n", "<br>")
        chat_items.append(f"""
<div class="ts-message assistant">
  <div class="ts-avatar assistant">TS</div>
  <div class="ts-bubble-wrap">
    <div class="ts-bubble assistant">{content}</div>
    <div class="ts-time">typing...</div>
  </div>
</div>
        """)
    st.markdown(
        f"""
<div class="ts-chat-shell">
  <div class="ts-chat-label">Conversation</div>
  {''.join(chat_items)}
</div>
        """,
        unsafe_allow_html=True,
    )


def _profile_rows(candidate_info: dict) -> str:
    rows = []
    for field in INFO_FIELDS:
        label = FIELD_LABELS[field]
        value = candidate_info.get(field) or "Not captured"
        rows.append(
            "<div class='ts-row'>"
            f"<div class='ts-key'>{html.escape(label)}</div>"
            f"<div class='ts-value'>{html.escape(str(value))}</div>"
            "</div>"
        )
    return "".join(rows)


def _field_status_grid(candidate_info: dict) -> str:
    chips = []
    for field in INFO_FIELDS:
        label = FIELD_LABELS[field]
        complete = bool(candidate_info.get(field))
        chips.append(
            "<div class='ts-field-chip complete'>"
            if complete
            else "<div class='ts-field-chip'>"
            f"<span class='ts-field-name'>{html.escape(label)}</span>"
            f"<span class='ts-field-state'>{'Captured' if complete else 'Open'}</span>"
            "</div>"
        )
    return f"<div class='ts-field-grid'>{''.join(chips)}</div>"


def render_sidebar(state: Any, llm_status: str) -> bool:
    with st.sidebar:
        st.markdown("### TalentScout")
        reset = st.button("Start new screening", use_container_width=True)
        progress = profile_completion(state["candidate_info"])
        sentiment = _sentiment_label(state.get("sentiment_scores", []))
        st.markdown(
            f"""
<div class="ts-panel">
  <div class="ts-section-title">Session</div>
  <div class="ts-row"><div class="ts-key">Stage</div><div class="ts-value">{html.escape(str(state.get("stage", "collecting")).title())}</div></div>
  <div class="ts-row"><div class="ts-key">Progress</div><div class="ts-value">{progress}%</div></div>
  <div class="ts-row"><div class="ts-key">Messages</div><div class="ts-value">{len(state["messages"])}</div></div>
  <div class="ts-row"><div class="ts-key">Sentiment</div><div class="ts-value">{sentiment}</div></div>
  <div class="ts-row"><div class="ts-key">Runtime</div><div class="ts-value">{html.escape(llm_status)}</div></div>
</div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        st.markdown(
            f"""
<div class="ts-panel">
  <div class="ts-section-title">Profile Checklist</div>
  {_field_status_grid(state["candidate_info"])}
</div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        st.markdown(
            f"""
<div class="ts-panel">
  <div class="ts-section-title">Candidate Details</div>
  {_profile_rows(state["candidate_info"])}
</div>
            """,
            unsafe_allow_html=True,
        )

        if state.get("technical_questions"):
            answered = len(state.get("technical_answers", []))
            total = len(state["technical_questions"])
            st.write("")
            st.markdown(
                f"""
<div class="ts-panel">
  <div class="ts-section-title">Technical Screen</div>
  <div class="ts-row"><div class="ts-key">Answered</div><div class="ts-value">{answered} of {total}</div></div>
</div>
                """,
                unsafe_allow_html=True,
            )

        warnings = state.get("runtime_warnings", [])
        if warnings:
            st.write("")
            latest = html.escape(str(warnings[-1]))
            st.markdown(
                f"<div class='ts-warning'>Using deterministic fallback. Latest runtime note: {latest}</div>",
                unsafe_allow_html=True,
            )
    return reset
