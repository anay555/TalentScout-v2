"""Streamlit session-state helpers."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from .constants import INFO_FIELDS

SESSION_SCHEMA_VERSION = "2026-05-07-advanced-features"


def initial_state() -> dict[str, Any]:
    return {
        "schema_version": SESSION_SCHEMA_VERSION,
        "messages": [],
        "candidate_info": {},
        "stage": "collecting",
        "expected_field": "name",
        "ended": False,
        "technical_questions": [],
        "technical_answers": [],
        "current_question_index": 0,
        "runtime_warnings": [],
        "sentiment_scores": [],
    }


def init_session_state(state: Any) -> None:
    if state.get("schema_version") != SESSION_SCHEMA_VERSION:
        for key in list(state.keys()):
            del state[key]

    defaults = initial_state()
    for key, value in defaults.items():
        if key not in state:
            state[key] = value.copy() if isinstance(value, (dict, list)) else value


def reset_session_state(state: Any) -> None:
    for key in list(state.keys()):
        del state[key]
    init_session_state(state)


def add_message(state: Any, role: str, content: str) -> None:
    state["messages"].append(
        {
            "role": role,
            "content": content,
            "time": datetime.now().strftime("%H:%M"),
        }
    )


def first_missing_field(candidate_info: dict) -> str | None:
    for field in INFO_FIELDS:
        if not candidate_info.get(field):
            return field
    return None


def profile_completion(candidate_info: dict) -> int:
    filled = sum(1 for field in INFO_FIELDS if candidate_info.get(field))
    return int((filled / len(INFO_FIELDS)) * 100)
