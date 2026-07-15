"""
Pydantic schemas for request/response validation.
Uses Pydantic V2 for improved performance and validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class InteractionType(str, Enum):
    """Types of interactions with HCPs."""
    MEETING = "meeting"
    CALL = "call"
    EMAIL = "email"
    CONFERENCE = "conference"
    OTHER = "other"


class Sentiment(str, Enum):
    """Sentiment analysis results."""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class InteractionBase(BaseModel):
    """Base schema for interaction data."""
    hcp_name: str = Field(..., description="Name of the Healthcare Professional")
    specialty: Optional[str] = Field(None, description="Medical specialty of the HCP")
    date: Optional[datetime] = Field(default_factory=datetime.utcnow, description="Date of interaction")
    interaction_type: InteractionType = Field(default=InteractionType.MEETING)
    notes: Optional[str] = Field(None, description="Raw notes from the interaction")


class InteractionCreate(InteractionBase):
    """Schema for creating a new interaction."""
    pass


class InteractionUpdate(BaseModel):
    """Schema for updating an existing interaction."""
    hcp_name: Optional[str] = None
    specialty: Optional[str] = None
    date: Optional[datetime] = None
    interaction_type: Optional[InteractionType] = None
    notes: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[Sentiment] = None
    next_best_action: Optional[str] = None


class InteractionResponse(InteractionBase):
    """Schema for interaction response including AI-generated fields."""
    id: int
    summary: Optional[str] = None
    sentiment: Sentiment
    next_best_action: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    """Schema for chat messages in the conversational interface."""
    message: str = Field(..., description="User message to the AI agent")
    thread_id: str = Field(default="default", description="Session/thread identifier")


class ChatResponse(BaseModel):
    """Schema for AI agent responses."""
    response: str = Field(..., description="AI agent's response text")
    tool_calls: Optional[List[dict]] = Field(None, description="List of tools called by the agent")
    final_state: dict = Field(..., description="Final state of the agent after processing")
