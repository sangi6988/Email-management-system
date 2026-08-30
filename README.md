# MailMind — AI Email Assistant

Minimal project scaffold for the AI-based email classification and smart-reply assistant.

Quick start

1. Create a Python virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows activate:
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Train the baseline classifier (creates `ml/models`):

```bash
python ml/train.py
```

3. Run the backend API:

```bash
uvicorn backend.main:app --reload --port 8000
```

Endpoints

- `POST /classify-email` — classify an email (subject+body)
- `POST /generate-reply` — generate a reply given email and classification

The frontend includes login/register, a dashboard analysis workspace, authenticated inbox storage, email details, and history navigation. The backend uses SQLite and signed JWT-style tokens for the local MVP. Set `MAILMIND_AUTH_SECRET` in the environment before deployment to replace the development signing secret.

Gemini is intentionally optional: the application uses the local reply engine when no provider key is configured. This keeps local development and automated tests deterministic. The NLP emotion analyzer is in `ml/emotion.py` and does not require an external service.
