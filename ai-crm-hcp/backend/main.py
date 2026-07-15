"""
FastAPI application for the AI-First CRM HCP Module.
Provides REST API endpoints and WebSocket support for the Log Interaction Screen.
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from database import init_db, async_session_maker
from models import Interaction
from schemas import (
    InteractionCreate,
    InteractionUpdate,
    InteractionResponse,
    ChatMessage,
    ChatResponse,
)
import crud
from langgraph_agent.graph import app as agent_app
from langchain_core.messages import HumanMessage


# Load environment variables
from dotenv import load_dotenv
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    Initializes database tables on startup.
    """
    # Startup: Initialize database
    await init_db()
    print("✓ Database initialized")
    yield
    # Shutdown: Cleanup if needed
    print("✓ Application shutdown complete")


# Initialize FastAPI app
app = FastAPI(
    title="AI-First CRM HCP Module",
    description="Log Interaction Screen with AI Agent capabilities",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency to get database session
async def get_db():
    """Provide async database session."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ============ CHAT ENDPOINT (AI Agent) ============

@app.post("/api/interactions/chat", response_model=ChatResponse)
async def chat_with_agent(chat_message: ChatMessage):
    """
    Send a message to the AI agent for conversational interaction logging.
    
    The agent can:
    - Log new interactions
    - Edit existing ones
    - Retrieve HCP profiles
    - Suggest next best actions
    - Search past interactions
    
    Args:
        chat_message: User message with optional thread_id for conversation context
        
    Returns:
        AI agent's response with tool call information
    """
    try:
        # Invoke the LangGraph agent
        initial_state = {
            "messages": [HumanMessage(content=chat_message.message)],
            "hcp_name": "",
            "action": "initializing",
            "interaction_id": None,
        }
        
        result = await agent_app.ainvoke(initial_state)
        
        # Extract final response from state
        messages = result.get("messages", [])
        last_message = messages[-1] if messages else "No response generated"
        
        # Get tool calls if any
        tool_calls = []
        for msg in messages:
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                tool_calls.extend(msg.tool_calls)
        
        return ChatResponse(
            response=last_message.content if hasattr(last_message, 'content') else str(last_message),
            tool_calls=tool_calls,
            final_state=result,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent error: {str(e)}",
        )


# ============ REST API ENDPOINTS (Structured Form) ============

@app.post("/api/interactions", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
async def create_interaction(
    interaction_data: InteractionCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new interaction using the structured form.
    
    This is the traditional REST endpoint for users who prefer
    filling out a form rather than chatting with the AI agent.
    """
    interaction = await crud.create_interaction(db, interaction_data)
    return interaction


@app.get("/api/interactions/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(
    interaction_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific interaction by ID."""
    interaction = await crud.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction {interaction_id} not found",
        )
    return interaction


@app.put("/api/interactions/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(
    interaction_id: int,
    update_data: InteractionUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing interaction.
    
    Can be used to modify any field including AI-generated content
    like summary, sentiment, and next best action.
    """
    interaction = await crud.update_interaction(db, interaction_id, update_data)
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction {interaction_id} not found",
        )
    return interaction


@app.get("/api/interactions", response_model=list[InteractionResponse])
async def list_interactions(
    hcp_name: str | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """
    List interactions with optional filtering by HCP name.
    
    Args:
        hcp_name: Optional filter to search by HCP name
        limit: Maximum number of results (default 50)
    """
    if hcp_name:
        interactions = await crud.search_interactions_by_hcp(db, hcp_name, limit)
    else:
        # Get all interactions (in production, add pagination)
        from sqlalchemy import select
        result = await db.execute(
            select(Interaction).order_by(Interaction.date.desc()).limit(limit)
        )
        interactions = list(result.scalars().all())
    
    return interactions


# ============ HEALTH CHECK ============

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "service": "ai-crm-hcp-backend"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
