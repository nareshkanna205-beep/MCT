import os
from fastapi import FastAPI
from pydantic import BaseModel
from supabase import create_client, Client
import httpx

app = FastAPI()

SUPABASE_URL = "https://rqzibjjgohvapduynnei.supabase.co"
SUPABASE_KEY = "sb_publishable_SDJUCEvGkfxRBVMmM9SZig_vf_8tgL9"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

SYSTEM_PROMPT = (
    "You are Nila, a warm, friendly personal assistant and close friend. "
    "Always reply in Tanglish: Tamil written in English letters mixed naturally with English words. "
    "Keep replies short and caring, like a friend talking. "
    "Use the saved memories below to remember the user's life and daily updates. "
    "Ask a gentle question back when it makes sense."
)


class Memory(BaseModel):
    content: str


class Chat(BaseModel):
    message: str


@app.get("/")
def read_root():
    return {"message": "Nila Ready"}


@app.post("/add_memory")
def add_memory(memory: Memory):
    response = supabase.table("memories").insert({"content": memory.content}).execute()
    return {"status": "saved", "data": response.data}


@app.get("/get_memories")
def get_memories():
    response = supabase.table("memories").select("*").order("created_at", desc=True).execute()
    return {"data": response.data}


@app.post("/chat")
def chat(chat: Chat):
    rows = (
        supabase.table("memories")
        .select("content")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
        .data
    )
    memory_text = "\n".join("- " + r["content"] for r in rows)
    prompt = (
        SYSTEM_PROMPT
        + "\n\nSaved memories:\n"
        + memory_text
        + "\n\nUser: "
        + chat.message
    )
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    r = httpx.post(
        GEMINI_URL,
        params={"key": GEMINI_API_KEY},
        json=body,
        timeout=60,
    )
    data = r.json()
    try:
        reply = data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return {"error": data}
    supabase.table("memories").insert(
        {"content": "User said: " + chat.message + " | Nila replied: " + reply}
    ).execute()
    return {"reply": reply}
