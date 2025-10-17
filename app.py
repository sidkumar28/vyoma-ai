import os
import uvicorn
import webbrowser
import threading
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from google.adk.runners import Runner
from google.adk.sessions import BaseSessionService, Session
from google.genai import types
from typing import List
from rag_agent.agent import root_agent

app = FastAPI()

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client["vyoma_ai"]
chats_collection = db["chats"]
messages_collection = db["messages"]
sessions_collection = db["sessions"]

# MongoDB-backed session service
class MongoSessionService(BaseSessionService):
    def get_session(self, app_name: str, session_id: str, user_id: str):
        session_doc = sessions_collection.find_one({"session_id": session_id, "app_name": app_name, "user_id": user_id})
        if session_doc:
            return Session(id=session_doc["session_id"], app_name=app_name, user_id=user_id, state=session_doc.get("state", {}))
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
        sessions_collection.delete_one({"session_id": session_id, "app_name": app_name, "user_id": user_id})
    
    def list_sessions(self, app_name: str, user_id: str):
        session_docs = sessions_collection.find({"app_name": app_name, "user_id": user_id})
        return [Session(id=doc["session_id"], app_name=app_name, user_id=user_id, state=doc.get("state", {})) for doc in session_docs]
    
    def list_events(self, app_name: str, session_id: str, user_id: str):
        return []

# Initialize ADK runner with MongoDB session service
session_service = MongoSessionService()
runner = Runner(
    app_name="legal_rag_app",
    agent=root_agent,
    session_service=session_service
)

USER_ID = "default_user"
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

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Try to get existing session
        session = session_service.get_session(
            app_name=APP_NAME,
            session_id=request.session_id,
            user_id=USER_ID
        )
        
        # If session doesn't exist (returns None), create it
        if session is None:
            print(f"Session not found, creating new one with ID: {request.session_id}")
            session = session_service.create_session(
                app_name=APP_NAME,
                user_id=USER_ID,
                session_id=request.session_id,
                state={}
            )
            print(f"Session created: {session}")
        else:
            print(f"Using existing session: {session.id}")
        
        # Double-check session was created
        if session is None:
            print("ERROR: create_session returned None")
            raise HTTPException(status_code=500, detail="Failed to create session")
        
        print(f"Session object: {session}")
        print(f"Session ID: {session.id}")
        
        # Load conversation history from MongoDB and build context
        history_text = ""
        if request.chat_id:
            msgs = list(messages_collection.find({"chat_id": request.chat_id}).sort("timestamp", 1))
            if msgs:
                history_text = "Previous conversation:\n"
                for msg in msgs:
                    role = "User" if msg["role"] == "user" else "Assistant"
                    history_text += f"{role}: {msg['content']}\n"
                history_text += "\nCurrent question:\n"
                print(f"Loaded {len(msgs)} messages from history")
        
        # Create message content with history context
        message_text = history_text + request.message if history_text else request.message
        content = types.Content(
            role='user',
            parts=[types.Part(text=message_text)]
        )
        
        # Run agent and collect response
        final_response = ""
        print(f"Starting agent run with session ID: {session.id}")
        
        async for event in runner.run_async(
            session_id=session.id,
            user_id=USER_ID,
            new_message=content
        ):
            print(f"Event received: partial={event.partial}")
            # Get the final non-partial response
            if not event.partial and event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        final_response = part.text
                        print(f"Got response: {final_response[:100]}...")
        
        if not final_response:
            final_response = "I received your message but couldn't generate a response."
        
        # Save messages to MongoDB if chat_id provided
        if request.chat_id:
            timestamp = datetime.now(timezone.utc).isoformat()
            result = messages_collection.insert_many([
                {"chat_id": request.chat_id, "role": "user", "content": request.message, "timestamp": timestamp},
                {"chat_id": request.chat_id, "role": "assistant", "content": final_response, "timestamp": timestamp}
            ])
            print(f"Messages saved to MongoDB for chat {request.chat_id}: {len(result.inserted_ids)} messages")
            chats_collection.update_one(
                {"_id": request.chat_id},
                {"$set": {"last_activity": timestamp}}
            )
            print(f"Chat {request.chat_id} last_activity updated")
        
        return {"response": final_response, "session_id": request.session_id}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in /chat: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/", response_class=HTMLResponse)
async def get_chat_ui():
    with open("static_ui/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/chats")
async def create_chat(chat: Chat):
    chat_doc = {
        "_id": f"chat_{datetime.now(timezone.utc).timestamp()}",
        "name": chat.name,
        "session_id": chat.session_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_activity": datetime.now(timezone.utc).isoformat()
    }
    result = chats_collection.insert_one(chat_doc)
    print(f"Chat created in MongoDB: {chat_doc['_id']}")
    return {"chat_id": chat_doc["_id"], "name": chat_doc["name"], "session_id": chat_doc["session_id"]}

@app.get("/chats")
async def get_chats():
    chats = list(chats_collection.find().sort("last_activity", -1))
    for chat in chats:
        chat["id"] = chat.pop("_id")
    return chats

@app.get("/chats/{chat_id}/messages")
async def get_chat_messages(chat_id: str):
    messages = list(messages_collection.find({"chat_id": chat_id}).sort("timestamp", 1))
    for msg in messages:
        msg.pop("_id", None)
        msg.pop("chat_id", None)
    return messages

@app.delete("/chats/{chat_id}")
async def delete_chat(chat_id: str):
    chats_collection.delete_one({"_id": chat_id})
    messages_collection.delete_many({"chat_id": chat_id})
    return {"status": "deleted"}

@app.put("/chats/{chat_id}")
async def update_chat(chat_id: str, name: str):
    chats_collection.update_one({"_id": chat_id}, {"$set": {"name": name}})
    return {"status": "updated"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

def open_browser():
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    # Open browser in a separate thread to avoid blocking
    threading.Timer(1.5, open_browser).start()
    print("Starting Legal RAG Assistant on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
