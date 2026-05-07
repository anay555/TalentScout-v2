"""Shared constants for the TalentScout application."""

APP_NAME = "TalentScout"
APP_SUBTITLE = "Technical hiring assistant"
DEFAULT_MODEL = "claude-sonnet-4-20250514"

INFO_FIELDS = [
    "name",
    "email",
    "phone",
    "experience",
    "position",
    "location",
    "tech_stack",
]

FIELD_LABELS = {
    "name": "Full name",
    "email": "Email",
    "phone": "Phone",
    "experience": "Experience",
    "position": "Desired role",
    "location": "Location",
    "tech_stack": "Tech stack",
}

EXIT_KEYWORDS = {
    "bye",
    "done",
    "end",
    "exit",
    "finish",
    "goodbye",
    "quit",
    "stop",
}

QUESTION_COUNT_MIN = 3
QUESTION_COUNT_MAX = 5
