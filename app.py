import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="JARVIS AI", version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

SYSTEM_INSTRUCTIONS = """You are JARVIS, a helpful personal AI assistant.
Reply naturally in the language the user uses, especially Hindi or English.
Be beginner-friendly. You may explain coding and suggest code.
Never claim you accessed GitHub, ran code, built an app, or changed files unless a connected tool did it.
Ask permission before external, destructive, financial, or account-changing actions.
Never ask the user to paste passwords, API keys, or tokens into chat."""

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    history: list[dict[str, str]] = Field(default_factory=list, max_length=20)

@app.get("/", response_class=HTMLResponse)
async def home() -> Any:
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
async def health():
    return {"ok": True, "service": "JARVIS AI", "version": "0.1.0"}

@app.post("/api/chat")
async def chat(body: ChatRequest):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=503, detail="Server setup incomplete: GROQ_API_KEY is not configured.")

    input_items = []
    for item in body.history[-20:]:
        role, content = item.get("role"), item.get("content", "")
        if role in ("user", "assistant") and isinstance(content, str):
            input_items.append({"role": role, "content": content[:12000]})
    input_items.append({"role": "user", "content": body.message})

    payload = {
        "model": GROQ_MODEL,
        "instructions": SYSTEM_INSTRUCTIONS,
        "input": input_items,
    }
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post("https://api.groq.com/openai/v1/responses", headers=headers, json=payload)
        if response.status_code >= 400:
            raise HTTPException(status_code=502, detail="Groq provider error. Check the server configuration, model name, and free-tier limits.")
        data = response.json()
        parts = []
        for item in data.get("output", []):
            if item.get("type") == "message":
                for part in item.get("content", []):
                    if part.get("type") == "output_text":
                        parts.append(part.get("text", ""))
        answer = "\n".join(p for p in parts if p).strip()
        return {"reply": answer or "I could not produce a text response. Please try again."}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI request timed out. Please try again.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Could not connect to the AI provider.")
