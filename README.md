# JARVIS AI

A mobile-friendly personal AI assistant starter with Hindi/English chat, browser voice input/output, and a secure server-side OpenAI connection.

## Run
1. Use Python 3.11+.
2. Install: `pip install -r requirements.txt`
3. Set `OPENAI_API_KEY` as a server environment secret.
4. Optional: set `OPENAI_MODEL` to a model available to your API account.
5. Start: `uvicorn app:app --host 0.0.0.0 --port 8000`
6. Open the service URL on your Android phone.

Never put API keys in frontend code or commit them to GitHub.

## Deployment
Deploy as a Python web service. Set `OPENAI_API_KEY` in the hosting provider's secret settings. Start command:
`uvicorn app:app --host 0.0.0.0 --port $PORT`

## Roadmap
This is the initial voice/chat foundation. Persistent memory, GitHub coding tools, sandboxed code execution, automated builds, and approval workflows are future phases. Do not give an agent unrestricted repository credentials.
