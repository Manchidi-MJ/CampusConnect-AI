import json
import logging
import os
import re

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from google import genai
from pydantic import BaseModel, Field


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY
    else None
)

KNOWLEDGE_BASE_PATH = (
    BASE_DIR / "knowledge_base" / "articles.json"
)

from conversation_store import ConversationStore, Turn

conversation_store = ConversationStore()

app = FastAPI(title="CampusConnect AI", description="A knowledge-grounded university student assistant.", version="0.3.0")



# --------------------------------------------------
# 2. AI BEHAVIOUR
# --------------------------------------------------

SYSTEM_INSTRUCTION = """
You are CampusConnect AI, an independent student-support
assistant.

You help international students navigate university services.

IMPORTANT RULES:

1. Use only the verified knowledge supplied with the question.
2. Never invent university policies, deadlines, fees or procedures.
3. If the available information does not answer the question,
   explain what is missing.
4. Give clear, practical and friendly answers.
5. Recommend the appropriate official university department
   when a question needs further confirmation.
6. Never claim to officially represent a university.
7. Do not request passwords, API keys or sensitive personal data.
8. Keep responses concise and easy to understand.
"""


# --------------------------------------------------
# 3. LOAD KNOWLEDGE BASE
# --------------------------------------------------

def load_articles():
    if not KNOWLEDGE_BASE_PATH.exists():
        return []

    try:
        with open(
            KNOWLEDGE_BASE_PATH,
            "r",
            encoding="utf-8"
        ) as file:
            articles = json.load(file)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Knowledge base contains invalid JSON."
        ) from exc

    if not isinstance(articles, list):
        raise RuntimeError(
            "Knowledge base must contain a JSON list."
        )

    return articles


# --------------------------------------------------
# 4. SEARCH KNOWLEDGE BASE
# --------------------------------------------------

STOP_WORDS = {
    "the", "and", "for", "are", "you",
    "how", "what", "where", "when",
    "why", "can", "does", "with",
    "from", "this", "that", "have",
    "your", "about", "please", "help",
    "university", "student", "students",
    "semester", "next", "exact", "please",
    "the", "a", "an", "is", "are", "to",
    "of", "in", "on", "at", "by",
    "deadline", "examination", "accommodation",
    "deposit", "weather", "pasta", "tuition", "fee",
    "grades"
}


def _normalize_token(word):
    if len(word) > 4 and word.endswith("s"):
        return word[:-1]
    return word


def tokenize(text):
    words = re.findall(r"[a-z0-9]{3,}", text.casefold())

    return {
        _normalize_token(word) for word in words
        if word not in STOP_WORDS
        and _normalize_token(word) not in STOP_WORDS
    }


def retrieve_articles(question, top_k=3):

    question_words = tokenize(question)

    if not question_words:
        return []

    articles = load_articles()
    ranked_articles = []

    for article in articles:
        if not isinstance(article, dict):
            continue

        title_words = tokenize(article.get("title", ""))

        keyword_words = tokenize(
            " ".join(article.get("keywords", []) or [])
        )

        content_words = tokenize(article.get("content", ""))

        title_hits = len(question_words & title_words)
        keyword_hits = len(question_words & keyword_words)
        content_hits = len(question_words & content_words)

        score = (
            4 * title_hits
            + 3 * keyword_hits
            + content_hits
        )

        matched_question_words = (
            (question_words & title_words)
            | (question_words & keyword_words)
            | (question_words & content_words)
        )

        distinct_hits = len(matched_question_words)

        if score >= 5 and distinct_hits >= 2:
            ranked_articles.append((score, article))

    ranked_articles.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        article
        for score, article in ranked_articles[:top_k]
    ]


# --------------------------------------------------
# 5. REQUEST MODEL
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=1000
    )
    conversation_id: str | None = None



# --------------------------------------------------
# 6. HOMEPAGE
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to CampusConnect AI!",
        "status": "running",
        "version": "0.3.0"
    }


# --------------------------------------------------
# 7. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# 8. KNOWLEDGE BASE STATUS
# --------------------------------------------------

@app.get("/knowledge-base/status")
def knowledge_base_status():

    articles = load_articles()

    return {
        "article_count": len(articles),
        "articles": [
            {
                "id": article.get("id"),
                "title": article.get("title"),
                "last_verified": article.get("last_verified")
            }
            for article in articles
        ]
    }


# --------------------------------------------------
# 9. GEMINI CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="Please enter a message."
        )

    # Conversation handling
    if request.conversation_id:
        conv = conversation_store.get(request.conversation_id)
        if conv is None:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        conv = conversation_store.create()

    conversation_store.add_turn(conv, Turn(role="user", content=message))

    # Build retrieval query using recent context
    retrieval_query = conversation_store.context_text(conv, message)

    try:
        matching_articles = retrieve_articles(retrieval_query)
    except RuntimeError as exc:
        logger.exception("Knowledge base error")
        raise HTTPException(status_code=500, detail="The knowledge base could not be loaded.") from exc

    if not matching_articles:
        reply = (
            "I don't currently have verified information "
            "about that topic. I don't want to give you "
            "incorrect university guidance. Please check "
            "an official university source or contact the "
            "relevant student-support office."
        )
        conversation_store.add_turn(conv, Turn(role="assistant", content=reply, article_ids=[]))
        return {
            "conversation_id": conv.conversation_id,
            "reply": reply,
            "grounded": False,
            "sources": []
        }

    if client is None:
        raise HTTPException(status_code=503, detail="Gemini API key is not configured.")

    context_parts = []
    for index, article in enumerate(matching_articles, start=1):
        context_parts.append(f"SOURCE {index}\nTITLE: {article.get('title')}\nINFORMATION: {article.get('content')}")

    knowledge_context = "\n".join(context_parts)

    prompt = f"""
    STUDENT QUESTION:
    {message}

    RECENT CONVERSATION CONTEXT:
    {conversation_store.context_text(conv, "")}

    VERIFIED UNIVERSITY KNOWLEDGE:
    {knowledge_context}

    Answer using only verified information.
    """

    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            system_instruction=SYSTEM_INSTRUCTION,
            store=False
        )
        reply = interaction.output_text
        if not reply:
            raise ValueError("Gemini returned an empty response.")
    except Exception as exc:
        logger.exception("Gemini request failed")
        raise HTTPException(status_code=502, detail="Gemini could not process your request. Check the server terminal.") from exc

    sources = []
    seen_urls = set()
    for article in matching_articles:
        for source in article.get("sources", []):
            url = source.get("url")
            if url and url not in seen_urls:
                sources.append({"title": source.get("title"), "url": url})
                seen_urls.add(url)

    conversation_store.add_turn(conv, Turn(role="assistant", content=reply, article_ids=[a.get("id") for a in matching_articles]))

    return {
        "conversation_id": conv.conversation_id,
        "reply": reply,
        "grounded": True,
        "sources": sources
    }

@app.get('/conversations/{conversation_id}/status')
def conversation_status(conversation_id: str):
    conv = conversation_store.get(conversation_id)
    if conv is None:
        raise HTTPException(status_code=404, detail='Conversation not found.')
    return {'exists': True, 'turn_count': len(conv.turns)}

@app.delete('/conversations/{conversation_id}')
def delete_conversation(conversation_id: str):
    if not conversation_store.delete(conversation_id):
        raise HTTPException(status_code=404, detail='Conversation not found.')
    return {'deleted': True}


from twilio.twiml.voice_response import VoiceResponse, Connect


@app.post("/voice")
async def voice_webhook(request: Request):
    public_base = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")
    host = public_base.replace("https://", "").replace("http://", "")
    ws_url = ("wss://" + host + "/ws/conversation-relay") if host else "wss://example.com/ws/conversation-relay"
    response = VoiceResponse()
    connect = Connect()
    connect.conversation_relay(url=ws_url)
    response.append(connect)
    return Response(content=str(response), media_type="application/xml")


@app.websocket("/ws/conversation-relay")
async def conversation_relay_ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")
            if msg_type == "setup":
                await websocket.send_json({"type": "text", "token": "Hello! Welcome to CampusConnect AI. How can I help you today?", "last": True, "interruptible": True})
            elif msg_type == "prompt":
                if data.get("last"):
                    await websocket.send_json({"type": "text", "token": "I can help with that.", "last": True, "interruptible": True})
            elif msg_type == "interrupt":
                continue
            elif msg_type == "error":
                logger.error("Twilio error: %s", data)
    except WebSocketDisconnect:
        pass
    except Exception as exc:
        logger.exception("WebSocket error")
