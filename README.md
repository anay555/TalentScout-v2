# TalentScout Hiring Assistant

TalentScout is a Streamlit chatbot that runs an initial technical screening for
software candidates. It collects candidate details, remembers session context,
generates stack-specific technical questions, and falls back to a deterministic
screening flow when an Anthropic API key is not configured.

## What It Does

- Collects full name, email, phone, experience, desired role, location, and tech stack.
- Stores conversation memory in `st.session_state` across Streamlit reruns.
- Generates 3-5 technical questions from the candidate's stated tech stack.
- Uses recruiter-grade prompts for optional LLM-assisted wording and question design.
- Falls back gracefully when the API key is missing, the SDK is unavailable, or the model call fails.
- Provides a cleaner Streamlit UI with progress tracking and a candidate profile sidebar.
- Keeps the active profile or technical question visible in a dedicated Current Prompt panel.
- Handles compact candidate profile dumps when users provide several details in one message.

## Project Structure

```text
.
├── app.py                         # Streamlit entry point
├── talentscout/
│   ├── __init__.py
│   ├── chatbot.py                 # Screening state machine
│   ├── config.py                  # Environment and Streamlit secrets config
│   ├── constants.py               # Shared field names and app constants
│   ├── extractors.py              # Deterministic parsing and validation
│   ├── llm.py                     # Optional Anthropic wrapper
│   ├── prompts.py                 # Recruiter-grade prompt engineering
│   ├── questions.py               # Dynamic tech-stack question generation
│   ├── session.py                 # Session-state helpers
│   └── ui.py                      # Streamlit UI rendering
├── prompts.py                     # Backward-compatible prompt re-export
├── requirements.txt
├── runtime.txt                    # Python runtime hint for hosted deployment
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── .env.example
└── .gitignore
```

## Setup

Use Python 3.10 or newer. Hosted deployments can use the included `runtime.txt`
Python 3.11 hint.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

For local LLM support, set an Anthropic API key:

```bash
set ANTHROPIC_API_KEY=sk-ant-your-key
set ANTHROPIC_MODEL=claude-sonnet-4-20250514
```

You can also copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
and fill in the values.

For simple local runs, you may copy `.env.example` to `.env`; the app reads those
values automatically if environment variables and Streamlit secrets are absent.

## Run

```bash
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal, usually
`http://localhost:8501`.

## Fallback Behavior

The app is usable without an API key. In fallback mode it:

- Uses deterministic field collection and validation.
- Generates technical questions locally from the tech stack.
- Keeps all candidate details in Streamlit session state.
- Shows runtime warnings in the sidebar if an optional model call fails.

Set `TALENTSCOUT_DISABLE_LLM=true` to force deterministic fallback mode even
when an API key is configured.

## Test

```bash
python -m unittest discover -s tests
python -m compileall app.py talentscout prompts.py
```

## GitHub And Streamlit Cloud Deployment

1. Push this folder to a GitHub repository.
2. Keep `.streamlit/secrets.toml` out of git. It is ignored by `.gitignore`.
3. In Streamlit Cloud, set the app entry point to `app.py`.
4. Add `ANTHROPIC_API_KEY` and optional `ANTHROPIC_MODEL` in Streamlit secrets.
5. Deploy. The app will still run in fallback mode if secrets are omitted.

## Notes For Recruiters

This assistant is for initial screening only. It does not make hiring decisions,
rank candidates, or guarantee outcomes. Candidate answers should be reviewed by a
human recruiter or technical interviewer before any next-step decision.
