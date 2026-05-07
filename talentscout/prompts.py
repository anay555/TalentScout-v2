"""Backward-compatible prompt exports.

The application now keeps prompt engineering inside ``talentscout.prompts``.
This module remains so older imports such as ``from prompts import SYSTEM_PROMPT``
continue to work.
"""

from talentscout.prompts import SYSTEM_PROMPT
from talentscout.prompts import build_context_summary as _build_context_summary


def build_context_summary(
    candidate_info: dict,
    stage: str = "collecting",
    expected_field: str | None = None,
    technical_questions: list[str] | None = None,
    current_question_index: int = 0,
) -> str:
    """Compatibility wrapper for the package prompt helper."""

    return _build_context_summary(
        candidate_info=candidate_info,
        stage=stage,
        expected_field=expected_field,
        technical_questions=technical_questions,
        current_question_index=current_question_index,
    )


__all__ = ["SYSTEM_PROMPT", "build_context_summary"]
