import os
import uvicorn
import webbrowser
import threading
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from rag_agent.agent import root_agent

app = FastAPI()

# Initialize ADK runner
session_service = InMemorySessionService()
runner = Runner(
    app_name="legal_rag_app",
    agent=root_agent,
    session_service=session_service
)

USER_ID = "default_user"

# Mount static files for UI
app.mount("/static", StaticFiles(directory="static_ui"), name="static")

# Pydantic model for request
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Get or create session
        try:
            session = await session_service.get_session(
                session_id=request.session_id,
                user_id=USER_ID
            )
        except:
            session = await session_service.create_session(
                state={},
                app_name="legal_rag_app",
                user_id=USER_ID,
                session_id=request.session_id
            )
        
        # Create message content
        content = types.Content(
            role='user',
            parts=[types.Part(text=request.message)]
        )
        
        # Run agent and collect response
        final_response = ""
        async for event in runner.run_async(
            session_id=session.id,
            user_id=USER_ID,
            new_message=content
        ):
            # Get the final non-partial response
            if not event.partial and event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        final_response = part.text
        
        return {"response": final_response, "session_id": request.session_id}
    
    except Exception as e:
        print(f"Error in /chat: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/", response_class=HTMLResponse)
async def get_chat_ui():
    with open("static_ui/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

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
