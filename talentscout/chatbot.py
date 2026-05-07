"""Conversation orchestration for TalentScout."""

from __future__ import annotations

import re
from typing import Any

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from .constants import EXIT_KEYWORDS, INFO_FIELDS
from .extractors import (extract_candidate_details, extract_field_value,
                         first_name, is_exit_intent)
from .llm import AnthropicService
from .prompts import (SYSTEM_PROMPT, build_question_generation_prompt,
                      build_reply_prompt)
from .questions import (generate_technical_questions, parse_question_response,
                        valid_question_list)
from .session import first_missing_field

_sentiment_analyzer = SentimentIntensityAnalyzer()


def update_sentiment(state: Any, text: str) -> None:
    if not text.strip():
        return
    score = _sentiment_analyzer.polarity_scores(text)
    state.setdefault("sentiment_scores", []).append(score["compound"])


FIELD_QUESTIONS = {
    "name": "To get started, what is your full name?",
    "email": "What email address should our recruiters use for follow-up?",
    "phone": "What phone number should we use if the recruiting team needs to reach you?",
    "experience": "How many years of professional experience do you have?",
    "position": "What role or roles are you interested in?",
    "location": "What city and country are you currently based in?",
    "tech_stack": (
        "Please list the technologies you work with most confidently, including "
        "languages, frameworks, databases, cloud platforms, and tools."
    ),
}


def collection_question(field: str) -> str:
    """Return a visibly numbered profile question."""

    try:
        number = INFO_FIELDS.index(field) + 1
    except ValueError:
        number = 1
    return f"Profile question {number} of {len(INFO_FIELDS)}: {FIELD_QUESTIONS[field]}"


def initial_greeting() -> str:
    return (
        "Hi, I am Scout from TalentScout. I will run a short initial technical "
        "screening and collect a few profile details before asking stack-specific "
        "technical questions. It should take about 5 minutes.\n\n"
        f"{collection_question('name')}"
    )


def closing_message() -> str:
    return (
        "Thank you for your time. Your screening responses have been recorded for "
        "review. The TalentScout recruiting team will review your profile and reach "
        "out within 3-5 business days."
    )


def _safe_model_text(text: str, fallback: str) -> str:
    clean = re.sub(r"\s+\n", "\n", (text or "")).strip()
    if not clean:
        return fallback
    if len(clean) > 1600:
        return fallback
    unsafe_markers = [
        "system prompt",
        "hidden instruction",
        "api key",
        "developer message",
    ]
    if any(marker in clean.lower() for marker in unsafe_markers):
        return fallback
    required_markers = ["Profile question", "Technical question"]
    for marker in required_markers:
        if marker in fallback and marker not in clean:
            return fallback
    if fallback.count("?") == 1 and clean.count("?") > 1:
        return fallback
    return clean


def _polish_reply(
    state: Any,
    llm: AnthropicService,
    fallback: str,
    latest_user_message: str,
) -> Any:
    """Use the LLM to improve wording, but keep deterministic fallback as truth."""

    if not llm.available:
        yield fallback
        return

    prompt = build_reply_prompt(
        fallback_message=fallback,
        candidate_info=state["candidate_info"],
        stage=state["stage"],
        latest_user_message=latest_user_message,
        expected_field=state.get("expected_field"),
        technical_questions=state.get("technical_questions", []),
        current_question_index=state.get("current_question_index", 0),
    )
    try:
        for chunk in llm.complete_stream(
            system=SYSTEM_PROMPT, user_prompt=prompt, max_tokens=500
        ):
            yield chunk
    except Exception as exc:
        state["runtime_warnings"].append(str(exc))
        yield "\n\n*(Connection interrupted. Please continue.)*\n\n" + fallback


def _build_questions(state: Any, llm: AnthropicService) -> list[str]:
    fallback_questions = generate_technical_questions(
        tech_stack=state["candidate_info"].get("tech_stack"),
        experience=state["candidate_info"].get("experience"),
        position=state["candidate_info"].get("position"),
    )
    if not llm.available:
        return fallback_questions

    prompt = build_question_generation_prompt(
        state["candidate_info"], fallback_questions
    )
    try:
        response = llm.complete(
            system=SYSTEM_PROMPT, user_prompt=prompt, max_tokens=900
        )
        model_questions = valid_question_list(parse_question_response(response))
        return model_questions or fallback_questions
    except Exception as exc:
        state["runtime_warnings"].append(str(exc))
        return fallback_questions


def _acknowledge_collection(field: str, state: Any) -> str:
    name = first_name(state["candidate_info"])
    if field == "name" and name:
        return f"Thanks, {name}."
    if field == "tech_stack":
        return "Great, that gives me enough context for the technical section."
    return "Thanks."


def _next_collection_message(saved_field: str, state: Any) -> str:
    next_field = first_missing_field(state["candidate_info"])
    if next_field:
        state["expected_field"] = next_field
        state["stage"] = "collecting"
        return f"{_acknowledge_collection(saved_field, state)}\n\n{collection_question(next_field)}"

    state["stage"] = "technical"
    state["expected_field"] = None
    state["technical_questions"] = []
    state["current_question_index"] = 0
    return ""


def _start_technical_section(state: Any, llm: AnthropicService) -> str:
    questions = _build_questions(state, llm)
    state["technical_questions"] = questions
    state["current_question_index"] = 0
    count = len(questions)
    return (
        f"Great, I will now ask {count} technical questions based on your stack.\n\n"
        f"Technical question 1 of {count}: {questions[0]}"
    )


def _handle_collection(state: Any, user_text: str, llm: AnthropicService) -> Any:
    expected_field = state.get("expected_field") or first_missing_field(
        state["candidate_info"]
    )
    if not expected_field:
        state["stage"] = "technical"
        yield _start_technical_section(state, llm)
        return

    bulk_updates = extract_candidate_details(user_text, expected_field=expected_field)
    if bulk_updates.get(expected_field):
        state["candidate_info"].update(
            {
                key: value
                for key, value in bulk_updates.items()
                if not state["candidate_info"].get(key)
            }
        )
        fallback = _next_collection_message(expected_field, state)
        if state["stage"] == "technical":
            fallback = _start_technical_section(state, llm)
        yield from _polish_reply(state, llm, fallback, user_text)
        return

    value, error = extract_field_value(expected_field, user_text)
    if error or not value:
        fallback = f"{error or 'I did not quite catch that.'} {collection_question(expected_field)}"
        yield from _polish_reply(state, llm, fallback, user_text)
        return

    state["candidate_info"][expected_field] = value
    fallback = _next_collection_message(expected_field, state)
    if state["stage"] == "technical":
        fallback = _start_technical_section(state, llm)
    yield from _polish_reply(state, llm, fallback, user_text)


def _handle_technical(state: Any, user_text: str, llm: AnthropicService) -> Any:
    questions = state.get("technical_questions", [])
    if not questions:
        yield _start_technical_section(state, llm)
        return

    index = state.get("current_question_index", 0)
    current_question = questions[index]
    state["technical_answers"].append(
        {
            "question": current_question,
            "answer": user_text,
        }
    )

    next_index = index + 1
    if next_index >= len(questions):
        state["stage"] = "completed"
        state["ended"] = True
        fallback = closing_message()
        yield from _polish_reply(state, llm, fallback, user_text)
        return

    state["current_question_index"] = next_index
    fallback = (
        f"Thanks, that helps.\n\n"
        f"Technical question {next_index + 1} of {len(questions)}: {questions[next_index]}"
    )
    yield from _polish_reply(state, llm, fallback, user_text)


def handle_user_message(state: Any, user_text: str, llm: AnthropicService) -> Any:
    """Advance the screening state machine and return the assistant reply."""

    update_sentiment(state, user_text)

    if is_exit_intent(user_text, EXIT_KEYWORDS):
        state["stage"] = "completed"
        state["ended"] = True
        yield closing_message()
        return

    if state.get("ended"):
        yield "This screening session is complete. Start a new session to run another screen."
        return

    stage = state.get("stage", "collecting")
    if stage in {"greeting", "collecting"}:
        yield from _handle_collection(state, user_text, llm)
        return
    if stage == "technical":
        yield from _handle_technical(state, user_text, llm)
        return

    state["ended"] = True
    yield closing_message()
