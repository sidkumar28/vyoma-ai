import os
import uvicorn
import webbrowser
import threading
import secrets
import asyncio
import logging
import re
import hmac
import hashlib
from datetime import datetime, timezone, timedelta
from collections import deque
from fastapi import FastAPI, HTTPException, Request, Cookie, Depends, Response, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from google.adk.runners import Runner
from google.adk.sessions import BaseSessionService, Session
from google.genai import types
from google_auth_oauthlib.flow import Flow
from google.auth.transport import requests as google_requests
from rag_agent.agent import root_agent
from dotenv import load_dotenv

load_dotenv("rag_agent/.env")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Custom exception for unsafe input
class UnsafeInputException(Exception):
    def __init__(self, message: str):
        self.message = message

@app.exception_handler(UnsafeInputException)
async def unsafe_input_exception_handler(request: Request, exc: UnsafeInputException):
    return JSONResponse(
        status_code=400,
        content={"detail": exc.message or "Your input seems unsafe. Please ask in normal language."}
    )

# Environment configuration
ENV = os.getenv("ENV", "development")
IS_PRODUCTION = ENV == "production"

# CORS Protection
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if IS_PRODUCTION else ["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    max_age=3600,
)

# HTTPS Enforcement Middleware
@app.middleware("http")
async def force_https(request: Request, call_next):
    if IS_PRODUCTION:
        if request.url.scheme == "http":
            forwarded_proto = request.headers.get("x-forwarded-proto")
            if forwarded_proto != "https":
                url = str(request.url).replace("http://", "https://", 1)
                return RedirectResponse(url, status_code=301)
    return await call_next(request)

# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    if IS_PRODUCTION:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client["vyoma_ai"]
chats_collection = db["chats"]
messages_collection = db["messages"]
sessions_collection = db["sessions"]
users_collection = db["users"]
shared_chats_collection = db["shared_chats"]

# OAuth configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
REDIRECT_URI = f"{BASE_URL}/auth/callback"

# Excluded emails from trial restrictions
EXCLUDED_EMAILS = ["harshadpotdar02@gmail.com", "hpotdar51@gmail.com","sidofficial28@gmail.com"]
TRIAL_DAYS = 365

# Query pricing tiers (amount: queries)
QUERY_PRICING = {
    99: 20,
    499: 105,
    999: 215,
    1999: 440,
    4999: 1100
}

# Session configuration
SESSION_EXPIRY_HOURS = 24
SESSION_REFRESH_THRESHOLD_HOURS = 6

# CSRF configuration
CSRF_SECRET = os.getenv("CSRF_SECRET", secrets.token_urlsafe(32))
CSRF_TOKEN_EXPIRY_HOURS = 24

if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
    logger.warning("Google OAuth credentials not found in .env file")
    logger.warning("Please add GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET to rag_agent/.env")

# Authentication dependency
async def get_current_user(session_token: Optional[str] = Cookie(None)):
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    user = users_collection.find_one({"session_token": session_token})
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # Check session expiry
    if "session_expires_at" in user:
        expires_at = datetime.fromisoformat(user["session_expires_at"])
        if datetime.now(timezone.utc) > expires_at:
            # Session expired, clear it
            users_collection.update_one(
                {"_id": user["_id"]},
                {"$unset": {"session_token": "", "session_expires_at": ""}}
            )
            raise HTTPException(status_code=401, detail="Session expired")
    
    return user


def generate_session_token():
    """Generate a secure session token"""
    return secrets.token_urlsafe(32)


def create_user_session(user_id: str):
    """Create a new session for a user"""
    session_token = generate_session_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=SESSION_EXPIRY_HOURS)
    
    users_collection.update_one(
        {"_id": user_id},
        {
            "$set": {
                "session_token": session_token,
                "session_expires_at": expires_at.isoformat(),
                "last_activity": datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    return session_token, expires_at


async def refresh_session_if_needed(user: dict):
    """Refresh session token if it's close to expiry"""
    if "session_expires_at" not in user:
        return None
    
    expires_at = datetime.fromisoformat(user["session_expires_at"])
    time_until_expiry = expires_at - datetime.now(timezone.utc)
    
    # Refresh if less than threshold hours remaining
    if time_until_expiry < timedelta(hours=SESSION_REFRESH_THRESHOLD_HOURS):
        new_token, new_expires = create_user_session(user["_id"])
        logger.info(f"Session refreshed for user {user['_id']}")
        return new_token
    
    # Update last activity
    users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_activity": datetime.now(timezone.utc).isoformat()}}
    )
    
    return None


def generate_csrf_token(session_token: str) -> str:
    """Generate CSRF token"""
    timestamp = str(int(datetime.now(timezone.utc).timestamp()))
    message = f"{session_token}:{timestamp}"
    signature = hmac.new(CSRF_SECRET.encode(), message.encode(), hashlib.sha256).hexdigest()
    return f"{timestamp}.{signature}"


def verify_csrf_token(csrf_token: str, session_token: str) -> bool:
    """Verify CSRF token"""
    try:
        timestamp_str, signature = csrf_token.split(".")
        timestamp = int(timestamp_str)
        if (datetime.now(timezone.utc).timestamp() - timestamp) > (CSRF_TOKEN_EXPIRY_HOURS * 3600):
            return False
        message = f"{session_token}:{timestamp_str}"
        expected = hmac.new(CSRF_SECRET.encode(), message.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(signature, expected)
    except:
        return False


async def verify_csrf(request: Request, x_csrf_token: Optional[str] = Header(None), user: dict = Depends(get_current_user)):
    """Verify CSRF token"""
    if not x_csrf_token:
        raise HTTPException(status_code=403, detail="CSRF token missing")
    if not verify_csrf_token(x_csrf_token, user.get("session_token", "")):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")
    return user


# Rate limiter class
class RateLimiter:
    def __init__(self, max_requests=8, time_window=60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = {}
        self.lock = asyncio.Lock()
    
    async def acquire(self, identifier: str = "global"):
        async with self.lock:
            now = datetime.now(timezone.utc)
            
            if identifier not in self.requests:
                self.requests[identifier] = deque()
            
            user_requests = self.requests[identifier]
            
            while user_requests and (now - user_requests[0]).total_seconds() > self.time_window:
                user_requests.popleft()
            
            if len(user_requests) >= self.max_requests:
                raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")
            
            user_requests.append(now)

# Initialize rate limiters
rag_rate_limiter = RateLimiter(max_requests=20, time_window=60) # 20 requests per minute for RAG
auth_rate_limiter = RateLimiter(max_requests=5, time_window=60) # 5 requests per minute for auth


# MongoDB-backed session service
class MongoSessionService(BaseSessionService):
    def get_session(self, app_name: str, session_id: str, user_id: str):
        session_doc = sessions_collection.find_one({
            "session_id": session_id,
            "app_name": app_name,
            "user_id": user_id
        })
        if session_doc:
            return Session(
                id=session_doc["session_id"],
                app_name=app_name,
                user_id=user_id,
                state=session_doc.get("state", {})
            )
        return None
    
    def create_session(self, app_name: str, user_id: str, session_id: str, state: dict):
        session_doc = {
            "session_id": session_id,
            "app_name": app_name,
            "user_id": user_id,
            "state": state,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        sessions_collection.insert_one(session_doc)
        return Session(id=session_id, app_name=app_name, user_id=user_id, state=state)
    
    def update_session(self, app_name: str, session_id: str, user_id: str, state: dict):
        sessions_collection.update_one(
            {"session_id": session_id, "app_name": app_name, "user_id": user_id},
            {"$set": {"state": state, "updated_at": datetime.now(timezone.utc).isoformat()}}
        )
    
    def delete_session(self, app_name: str, session_id: str, user_id: str):
        sessions_collection.delete_one({
            "session_id": session_id,
            "app_name": app_name,
            "user_id": user_id
        })
    
    def list_sessions(self, app_name: str, user_id: str):
        session_docs = sessions_collection.find({"app_name": app_name, "user_id": user_id})
        return [
            Session(
                id=doc["session_id"],
                app_name=app_name,
                user_id=user_id,
                state=doc.get("state", {})
            )
            for doc in session_docs
        ]
    
    def list_events(self, app_name: str, session_id: str, user_id: str):
        return []


# Initialize ADK runner with MongoDB session service
session_service = MongoSessionService()
runner = Runner(
    app_name="legal_rag_app",
    agent=root_agent,
    session_service=session_service
)

APP_NAME = "legal_rag_app"

# Mount static files for UI
app.mount("/static", StaticFiles(directory="static_ui"), name="static")


# Pydantic models
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"
    chat_id: Optional[str] = None


class Message(BaseModel):
    role: str
    content: str
    timestamp: str


class Chat(BaseModel):
    name: str
    session_id: str


class TopUpRequest(BaseModel):
    amount: int


def check_trial_status(user):
    """Check if user's trial has expired"""
    if user["email"] in EXCLUDED_EMAILS:
        return True
    
    created_at = datetime.fromisoformat(user["created_at"])
    days_since_registration = (datetime.now(timezone.utc) - created_at).days
    return days_since_registration < TRIAL_DAYS


def check_query_balance(user):
    """Check if user has queries remaining"""
    if user["email"] in EXCLUDED_EMAILS:
        return True
    return user.get("query_balance", 0) > 0


def deduct_query(user_id: str):
    """Deduct one query from user balance (only if balance > 0)"""
    result = users_collection.update_one(
        {"_id": user_id, "query_balance": {"$gt": 0}},
        {
            "$inc": {"query_balance": -1, "total_queries_used": 1},
            "$set": {"last_query_at": datetime.now(timezone.utc).isoformat()}
        }
    )
    return result.modified_count > 0


def validate_input_text(text: str):
    if not text or not text.strip():
        raise UnsafeInputException("Input cannot be empty.")

    # Block HTML/script tags
    if re.search(r'<\s*script|<\s*iframe|<\s*object|<\s*embed', text, re.IGNORECASE):
        raise UnsafeInputException("HTML or script tags are not allowed.")

    # Block common code/snippet patterns - more specific to avoid false positives
    code_patterns = [
        r'\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER)\s+(FROM|INTO|TABLE|DATABASE)\b',
        r'^\s*(import|from)\s+\w+\s*(import|as)',
        r'\b(function|const|let|var)\s+\w+\s*[=\(]',
        r'\b(public|private|protected)\s+(class|static|void)\s+\w+',
        r'<\?php',
        r'def\s+\w+\s*\(',
    ]

    for pattern in code_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            raise UnsafeInputException("Detected code or snippet. Please ask your question in natural language.")

    # Too many special characters check
    special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
    if len(text) > 0 and (special_chars / len(text)) > 0.35:
        raise UnsafeInputException("Too many special characters detected. Please use plain language.")


@app.post("/chat")
async def chat(request: ChatRequest, response: Response, user: dict = Depends(verify_csrf)):
    # Validate input text for code or injection (outside try-except)
    validate_input_text(request.message)
    
    # Check query balance
    if not check_query_balance(user):
        raise HTTPException(status_code=403, detail="no_queries_remaining")
    
    # Refresh session if needed
    new_token = await refresh_session_if_needed(user)
    if new_token:
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=IS_PRODUCTION,
            samesite="strict",
            max_age=SESSION_EXPIRY_HOURS * 3600
        )
    
    try:
        # Apply rate limiting BEFORE processing
        await rag_rate_limiter.acquire(user["_id"])
        
        if not check_trial_status(user):
            raise HTTPException(status_code=403, detail="trial_expired")
        
        # Try to get existing session
        session = session_service.get_session(
            app_name=APP_NAME,
            session_id=request.session_id,
            user_id=user["_id"]
        )
        
        # If session doesn't exist, create it
        if session is None:
            logger.info(f"Session not found, creating new one with ID: {request.session_id}")
            session = session_service.create_session(
                app_name=APP_NAME,
                user_id=user["_id"],
                session_id=request.session_id,
                state={}
            )
            logger.info(f"Session created: {session}")
        else:
            logger.info(f"Using existing session: {session.id}")
        
        if session is None:
            logger.error("create_session returned None")
            raise HTTPException(status_code=500, detail="Failed to create session")
        
        logger.info(f"Session ID: {session.id}")
        
        # Load conversation history (LIMIT TO LAST 50 MESSAGES)
        history_text = ""
        if request.chat_id:
            msgs = list(messages_collection.find(
                {"chat_id": request.chat_id}
            ).sort("timestamp", -1).limit(50))
            
            if msgs:
                msgs.reverse()  # Reverse to chronological order
                history_text = "Previous conversation context:\n"
                for msg in msgs:
                    role = "User" if msg["role"] == "user" else "Assistant"
                    # Truncate long messages to reduce token usage
                    content = msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content']
                    history_text += f"{role}: {content}\n"
                history_text += "\nCurrent question:\n"
                logger.info(f"Loaded {len(msgs)} messages from history")
        
        # Create message content
        message_text = history_text + request.message if history_text else request.message
        content = types.Content(
            role='user',
            parts=[types.Part(text=message_text)]
        )
        
        # Run agent with proper error handling
        final_response = ""
        logger.info(f"Starting agent run with session ID: {session.id}")
        
        try:
            async for event in runner.run_async(
                session_id=session.id,
                user_id=user["_id"],
                new_message=content
            ):
                logger.debug(f"Event received: partial={event.partial}")
                if not event.partial and event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            final_response = part.text
                            logger.info(f"Got response: {final_response[:100]}...")
        
        except asyncio.TimeoutError:
            final_response = "The request took too long to process. Please try asking a more specific question."
            logger.error("Agent run timed out")
        
        except Exception as e:
            logger.error(f"Error during agent run: {str(e)}")
            final_response = "I apologize, but I encountered an error processing your request. Please try again."
        
        if not final_response:
            final_response = "I apologize, but I couldn't generate a response. Please try rephrasing your question."
        
        # Save messages to MongoDB
        if request.chat_id:
            timestamp = datetime.now(timezone.utc).isoformat()
            try:
                result = messages_collection.insert_many([
                    {
                        "chat_id": request.chat_id,
                        "role": "user",
                        "content": request.message,
                        "timestamp": timestamp
                    },
                    {
                        "chat_id": request.chat_id,
                        "role": "assistant",
                        "content": final_response,
                        "timestamp": timestamp
                    }
                ])
                logger.info(f"Messages saved to MongoDB for chat {request.chat_id}: {len(result.inserted_ids)} messages")
                
                chats_collection.update_one(
                    {"_id": request.chat_id},
                    {"$set": {"last_activity": timestamp}}
                )
                logger.info(f"Chat {request.chat_id} last_activity updated")
            except Exception as e:
                logger.error(f"Error saving messages to MongoDB: {str(e)}")
        
        # Deduct query after successful response
        if deduct_query(user["_id"]):
            updated_user = users_collection.find_one({"_id": user["_id"]})
            new_balance = updated_user.get("query_balance", 0)
            logger.info(f"Query deducted for user {user['_id']}, remaining: {new_balance}")
        else:
            new_balance = 0
            logger.warning(f"Failed to deduct query for user {user['_id']} - balance already 0")
        
        return {
            "response": final_response, 
            "session_id": request.session_id,
            "queries_remaining": new_balance
        }
    
    except UnsafeInputException:
        raise
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in /chat: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/login", response_class=HTMLResponse)
async def get_login_page():
    with open("static_ui/login.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/", response_class=HTMLResponse)
async def get_chat_ui():
    with open("static_ui/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.post("/chats")
async def create_chat(chat: Chat, response: Response, user: dict = Depends(verify_csrf)):
    # Refresh session if needed
    new_token = await refresh_session_if_needed(user)
    if new_token:
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=IS_PRODUCTION,
            samesite="strict",
            max_age=SESSION_EXPIRY_HOURS * 3600
        )
    
    if not check_trial_status(user):
        raise HTTPException(status_code=403, detail="trial_expired")
    
    chat_doc = {
        "_id": f"chat_{datetime.now(timezone.utc).timestamp()}",
        "name": chat.name,
        "session_id": chat.session_id,
        "user_id": user["_id"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_activity": datetime.now(timezone.utc).isoformat()
    }
    result = chats_collection.insert_one(chat_doc)
    logger.info(f"Chat created for user {user['_id']}: {chat_doc['_id']}")
    return {
        "chat_id": chat_doc["_id"],
        "name": chat_doc["name"],
        "session_id": chat_doc["session_id"]
    }


@app.get("/chats")
async def get_chats(user: dict = Depends(get_current_user)):
    if not check_trial_status(user):
        raise HTTPException(status_code=403, detail="trial_expired")
    
    chats = list(chats_collection.find({"user_id": user["_id"]}).sort("last_activity", -1))
    for chat in chats:
        chat["id"] = chat.pop("_id")
    return chats


@app.get("/chats/{chat_id}/messages")
async def get_chat_messages(chat_id: str, user: dict = Depends(get_current_user)):
    # Verify chat ownership
    chat = chats_collection.find_one({"_id": chat_id, "user_id": user["_id"]})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    messages = list(messages_collection.find({"chat_id": chat_id}).sort("timestamp", 1))
    for msg in messages:
        msg.pop("_id", None)
        msg.pop("chat_id", None)
    return messages


@app.delete("/chats/{chat_id}")
async def delete_chat(chat_id: str, user: dict = Depends(verify_csrf)):
    # Verify ownership before deletion
    result = chats_collection.delete_one({"_id": chat_id, "user_id": user["_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    messages_collection.delete_many({"chat_id": chat_id})
    return {"status": "deleted"}


@app.put("/chats/{chat_id}")
async def update_chat(chat_id: str, name: str, user: dict = Depends(verify_csrf)):
    # Verify ownership before update
    result = chats_collection.update_one(
        {"_id": chat_id, "user_id": user["_id"]},
        {"$set": {"name": name}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"status": "updated"}


@app.post("/auth/logout")
async def auth_logout(response: Response, user: dict = Depends(get_current_user)):
    # Clear session token and expiry
    users_collection.update_one(
        {"_id": user["_id"]},
        {"$unset": {"session_token": "", "session_expires_at": ""}}
    )
    response.delete_cookie(
        key="session_token",
        httponly=True,
        secure=IS_PRODUCTION,
        samesite="strict"
    )
    logger.info(f"User {user['_id']} logged out")
    return {"status": "logged_out"}


@app.get("/auth/login")
async def auth_login(request: Request):
    # Rate limit by IP
    client_ip = request.client.host
    await auth_rate_limiter.acquire(client_ip)
    
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        raise HTTPException(status_code=500, detail="OAuth not configured")
    
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI]
            }
        },
        scopes=[
            "openid",
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile"
        ]
    )
    flow.redirect_uri = REDIRECT_URI
    
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true"
    )
    
    return {"auth_url": authorization_url}


@app.get("/auth/callback")
async def auth_callback(request: Request):
    # Rate limit by IP
    client_ip = request.client.host
    await auth_rate_limiter.acquire(client_ip)
    
    code = request.query_params.get("code")
    
    if not code:
        raise HTTPException(status_code=400, detail="No authorization code")
    
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI]
            }
        },
        scopes=[
            "openid",
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile"
        ]
    )
    flow.redirect_uri = REDIRECT_URI
    
    flow.fetch_token(code=code)
    credentials = flow.credentials
    
    # Get user info from Google
    import requests as req
    user_info_response = req.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {credentials.token}"}
    )
    user_info = user_info_response.json()
    
    # Create or update user in database
    user = users_collection.find_one({"email": user_info["email"]})
    
    if not user:
        user_doc = {
            "_id": f"user_{datetime.now(timezone.utc).timestamp()}",
            "email": user_info["email"],
            "name": user_info.get("name", user_info["email"].split('@')[0]),
            "picture": user_info.get("picture"),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "query_balance": 0,
            "total_queries_used": 0,
            "total_queries_purchased": 0
        }
        users_collection.insert_one(user_doc)
        user = user_doc
    
    # Create session with expiry
    session_token, expires_at = create_user_session(user["_id"])
    users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": datetime.now(timezone.utc).isoformat()}}
    )
    
    # Redirect to frontend with user info
    redirect_response = RedirectResponse(url="/")
    redirect_response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=IS_PRODUCTION,
        samesite="strict",
        max_age=SESSION_EXPIRY_HOURS * 3600
    )
    logger.info(f"User {user['_id']} logged in successfully")
    return redirect_response


@app.get("/auth/user")
async def get_user_info(user: dict = Depends(get_current_user)):
    
    created_at = datetime.fromisoformat(user["created_at"])
    days_since_registration = (datetime.now(timezone.utc) - created_at).days
    days_remaining = max(0, TRIAL_DAYS - days_since_registration)
    is_trial_active = check_trial_status(user)
    csrf_token = generate_csrf_token(user["session_token"])
    
    return {
        "user_id": user["_id"],
        "email": user["email"],
        "name": user.get("name", user["email"].split('@')[0]),
        "picture": user.get("picture"),
        "trial_days_remaining": days_remaining if user["email"] not in EXCLUDED_EMAILS else None,
        "is_trial_active": is_trial_active,
        "query_balance": user.get("query_balance", 0),
        "total_queries_used": user.get("total_queries_used", 0),
        "csrf_token": csrf_token
    }


@app.post("/chats/{chat_id}/share")
async def share_chat(chat_id: str, user: dict = Depends(verify_csrf)):
    # Verify ownership
    chat = chats_collection.find_one({"_id": chat_id, "user_id": user["_id"]})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    share_id = secrets.token_urlsafe(16)
    shared_chat_doc = {
        "_id": share_id,
        "chat_id": chat_id,
        "user_id": user["_id"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "revoked": False
    }
    shared_chats_collection.insert_one(shared_chat_doc)
    logger.info(f"Chat {chat_id} shared by user {user['_id']} with share_id {share_id}")
    
    share_url = f"{BASE_URL}/shared/{share_id}"
    return {"share_url": share_url, "share_id": share_id}


@app.delete("/chats/{chat_id}/share/{share_id}")
async def revoke_shared_chat(chat_id: str, share_id: str, user: dict = Depends(verify_csrf)):
    # Verify ownership
    shared_chat = shared_chats_collection.find_one({"_id": share_id, "chat_id": chat_id, "user_id": user["_id"]})
    if not shared_chat:
        raise HTTPException(status_code=404, detail="Shared chat not found")
    
    shared_chats_collection.update_one(
        {"_id": share_id},
        {"$set": {"revoked": True, "revoked_at": datetime.now(timezone.utc).isoformat()}}
    )
    logger.info(f"Share {share_id} revoked by user {user['_id']}")
    return {"status": "revoked"}


@app.get("/chats/{chat_id}/shares")
async def list_shared_links(chat_id: str, user: dict = Depends(get_current_user)):
    # Verify ownership
    chat = chats_collection.find_one({"_id": chat_id, "user_id": user["_id"]})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    shares = list(shared_chats_collection.find({"chat_id": chat_id, "user_id": user["_id"]}))
    return [{
        "share_id": share["_id"],
        "share_url": f"{BASE_URL}/shared/{share['_id']}",
        "created_at": share["created_at"],
        "revoked": share.get("revoked", False),
        "revoked_at": share.get("revoked_at")
    } for share in shares]


@app.get("/shared/{share_id}")
async def get_shared_chat(share_id: str):
    shared_chat = shared_chats_collection.find_one({"_id": share_id})
    if not shared_chat:
        raise HTTPException(status_code=404, detail="Shared chat not found")
    
    if shared_chat.get("revoked", False):
        raise HTTPException(status_code=403, detail="This shared link has been revoked")
    
    chat = chats_collection.find_one({"_id": shared_chat["chat_id"]})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    messages = list(messages_collection.find({"chat_id": shared_chat["chat_id"]}).sort("timestamp", 1))
    for msg in messages:
        msg.pop("_id", None)
        msg.pop("chat_id", None)
    
    with open("static_ui/shared_chat.html", "r", encoding="utf-8") as f:
        html = f.read()
        return HTMLResponse(content=html)


@app.get("/api/shared/{share_id}/messages")
async def get_shared_chat_messages(share_id: str):
    shared_chat = shared_chats_collection.find_one({"_id": share_id})
    if not shared_chat:
        raise HTTPException(status_code=404, detail="Shared chat not found")
    
    if shared_chat.get("revoked", False):
        raise HTTPException(status_code=403, detail="This shared link has been revoked")
    
    chat = chats_collection.find_one({"_id": shared_chat["chat_id"]})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    messages = list(messages_collection.find({"chat_id": shared_chat["chat_id"]}).sort("timestamp", 1))
    for msg in messages:
        msg.pop("_id", None)
        msg.pop("chat_id", None)
    
    return {"chat_name": chat["name"], "messages": messages}


@app.post("/topup")
async def topup(request: TopUpRequest, user: dict = Depends(verify_csrf)):
    if request.amount not in QUERY_PRICING:
        raise HTTPException(status_code=400, detail="Invalid top-up amount")
    
    queries_to_add = QUERY_PRICING[request.amount]
    
    result = users_collection.update_one(
        {"_id": user["_id"]},
        {
            "$inc": {
                "query_balance": queries_to_add,
                "total_queries_purchased": queries_to_add
            },
            "$set": {
                "last_topup_amount": request.amount,
                "last_topup_date": datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    logger.info(f"User {user['_id']} topped up ₹{request.amount} for {queries_to_add} queries")
    
    return {
        "status": "success",
        "amount": request.amount,
        "queries_added": queries_to_add,
        "new_balance": user.get("query_balance", 0) + queries_to_add
    }


@app.get("/pricing")
async def get_pricing():
    return {
        "tiers": [
            {"amount": 99, "queries": 20, "bonus": 0},
            {"amount": 499, "queries": 105, "bonus": 5},
            {"amount": 999, "queries": 215, "bonus": 15},
            {"amount": 1999, "queries": 440, "bonus": 40},
            {"amount": 4999, "queries": 1100, "bonus": 100}
        ]
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


async def cleanup_expired_sessions():
    """Background task to clean up expired sessions"""
    while True:
        try:
            await asyncio.sleep(3600)  # Run every hour
            now = datetime.now(timezone.utc).isoformat()
            result = users_collection.update_many(
                {"session_expires_at": {"$lt": now}},
                {"$unset": {"session_token": "", "session_expires_at": ""}}
            )
            if result.modified_count > 0:
                logger.info(f"Cleaned up {result.modified_count} expired sessions")
        except Exception as e:
            logger.error(f"Error cleaning up sessions: {e}")


def open_browser():
    webbrowser.open("http://localhost:8001")


@app.on_event("startup")
async def startup_event():
    """Start background tasks on app startup"""
    asyncio.create_task(cleanup_expired_sessions())
    logger.info("Background session cleanup task started")


if __name__ == "__main__":
    # Open browser in a separate thread to avoid blocking
    threading.Timer(1.5, lambda: webbrowser.open("http://localhost:8000")).start()
    logger.info("Starting Legal RAG Assistant on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
