"""
SQLAlchemy models for the HCP CRM system.
Defines the Interaction model for storing healthcare professional interactions.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum
import enum

from database import Base


class InteractionType(str, enum.Enum):
    """Types of interactions with HCPs."""
    MEETING = "meeting"
    CALL = "call"
    EMAIL = "email"
    CONFERENCE = "conference"
    OTHER = "other"


class Sentiment(str, enum.Enum):
    """Sentiment analysis results."""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class Interaction(Base):
    """
    Model representing an interaction with a Healthcare Professional (HCP).
    Stores all relevant data including summary, sentiment, and next best actions.
    """
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    
    # HCP Information
    hcp_name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(100), nullable=True)
    
    # Interaction Details
    date = Column(DateTime, default=datetime.utcnow, nullable=False)
    interaction_type = Column(SQLEnum(InteractionType), default=InteractionType.MEETING)
    
    # AI-Generated Content
    summary = Column(Text, nullable=True)
    sentiment = Column(SQLEnum(Sentiment), default=Sentiment.NEUTRAL)
    next_best_action = Column(Text, nullable=True)
    
    # Raw notes from user
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Interaction(id={self.id}, hcp_name='{self.hcp_name}', type='{self.interaction_type}')>"
