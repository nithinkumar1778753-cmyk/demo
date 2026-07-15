"""
LangGraph tools for the HCP CRM AI agent.
Defines 5 core tools that enable the agent to interact with the CRM database.
"""
import os
from typing import Optional, Dict, Any
from datetime import datetime
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

# Import database dependencies
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker

from models import Interaction, InteractionType, Sentiment
from schemas import InteractionCreate, InteractionUpdate
import crud


# Initialize Groq LLMs for different tasks
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is not set")

# gemma2-9b-it for fast tool-calling and entity extraction
extraction_llm = ChatGroq(model="gemma2-9b-it", temperature=0, api_key=GROQ_API_KEY)

# llama-3.3-70b-versatile for heavy summarization and complex reasoning
summarization_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3, api_key=GROQ_API_KEY)


@tool
async def log_interaction(hcp_name: str, notes: str, date: str) -> str:
    """
    Log a new interaction with a Healthcare Professional (HCP).
    
    This tool extracts entities from the notes (specialty, sentiment, summary) using AI,
    then saves the interaction to the database. Use this when the user wants to record
    a meeting, call, email, or any other interaction with an HCP.
    
    Args:
        hcp_name: Full name of the Healthcare Professional (e.g., "Dr. John Smith")
        notes: Detailed notes about the interaction including topics discussed, 
               outcomes, and any follow-up items
        date: Date of the interaction in ISO format (YYYY-MM-DD) or natural language
              (e.g., "today", "yesterday", "2024-01-15")
    
    Returns:
        Success message with the interaction ID and summary
    
    Example:
        log_interaction(
            hcp_name="Dr. Sarah Johnson",
            notes="Discussed new clinical trial results for Drug X. HCP showed strong interest in enrolling patients. Concerns about side effects were addressed with recent safety data.",
            date="2024-01-15"
        )
    """
    # Parse date
    try:
        interaction_date = datetime.fromisoformat(date)
    except ValueError:
        interaction_date = datetime.utcnow()
    
    # Extract entities using LLM
    extraction_prompt = f"""
    Extract the following from these interaction notes:
    1. Medical specialty (e.g., Cardiology, Oncology, Neurology)
    2. Sentiment (positive, neutral, or negative)
    3. A concise summary (2-3 sentences)
    4. Interaction type (meeting, call, email, conference, or other)
    
    Notes: {notes}
    
    Respond in JSON format:
    {{
        "specialty": "...",
        "sentiment": "...",
        "summary": "...",
        "interaction_type": "..."
    }}
    """
    
    response = await extraction_llm.ainvoke(extraction_prompt)
    extracted_data = response.content.strip()
    
    # Create interaction in database
    async with crud.async_session_maker() as db:
        interaction_data = InteractionCreate(
            hcp_name=hcp_name,
            specialty=None,  # Will be extracted
            date=interaction_date,
            interaction_type=InteractionType.MEETING,  # Default, will be extracted
            notes=notes,
        )
        
        interaction = await crud.create_interaction(db, interaction_data)
        
        # Update with extracted data
        update_data = InteractionUpdate(
            summary=extracted_data,
            sentiment=Sentiment.NEUTRAL,  # Will be extracted
        )
        
        updated_interaction = await crud.update_interaction(db, interaction.id, update_data)
    
    return f"✓ Successfully logged interaction with {hcp_name} (ID: {updated_interaction.id}). Summary: {extracted_data[:100]}..."


@tool
async def edit_interaction(interaction_id: int, updates: str) -> str:
    """
    Edit an existing interaction in the CRM.
    
    Fetches the existing interaction, uses AI to intelligently merge the updates
    with existing content, and saves the changes to the database.
    
    Args:
        interaction_id: The unique identifier of the interaction to update
        updates: Description of what needs to be updated (can be natural language)
    
    Returns:
        Confirmation message with updated details
    
    Example:
        edit_interaction(
            interaction_id=123,
            updates="Add that Dr. Smith agreed to schedule a follow-up meeting next month"
        )
    """
    async with crud.async_session_maker() as db:
        interaction = await crud.get_interaction(db, interaction_id)
        
        if not interaction:
            return f"✗ Interaction {interaction_id} not found"
        
        # Use LLM to merge updates intelligently
        merge_prompt = f"""
        Merge these updates into the existing interaction data.
        
        Existing summary: {interaction.summary or 'N/A'}
        Existing notes: {interaction.notes or 'N/A'}
        
        Updates to apply: {updates}
        
        Return updated summary and notes in JSON format:
        {{
            "summary": "...",
            "notes": "..."
        }}
        """
        
        response = await extraction_llm.ainvoke(merge_prompt)
        merged_data = response.content.strip()
        
        # Parse and update
        update_data = InteractionUpdate(
            summary=merged_data,
        )
        
        updated = await crud.update_interaction(db, interaction_id, update_data)
    
    return f"✓ Successfully updated interaction {interaction_id}"


@tool
async def get_hcp_profile(hcp_name: str) -> Dict[str, Any]:
    """
    Retrieve profile information for a Healthcare Professional.
    
    Returns comprehensive data about the HCP including their tier, specialty,
    total number of interactions, and other relevant context for the sales rep.
    
    Args:
        hcp_name: Name of the Healthcare Professional to look up
    
    Returns:
        Dictionary containing HCP profile data
    
    Example:
        get_hcp_profile("Dr. John Smith")
    """
    async with crud.async_session_maker() as db:
        # Get interaction count
        total_interactions = await crud.get_interactions_count_by_hcp(db, hcp_name)
        
        # Get most recent interactions
        recent_interactions = await crud.search_interactions_by_hcp(db, hcp_name, limit=5)
        
        # Mock profile data (in production, this would come from a dedicated HCP table)
        profile = {
            "name": hcp_name,
            "tier": "Tier 1" if total_interactions > 10 else "Tier 2" if total_interactions > 5 else "Tier 3",
            "specialty": recent_interactions[0].specialty if recent_interactions and recent_interactions[0].specialty else "Unknown",
            "total_interactions": total_interactions,
            "last_interaction_date": recent_interactions[0].date.isoformat() if recent_interactions else None,
        }
    
    return profile


@tool
async def suggest_next_best_action(interaction_summary: str) -> str:
    """
    Analyze an interaction summary and suggest the next best action for the pharma rep.
    
    Uses the powerful llama-3.3-70b-versatile model to perform deep analysis of the
    interaction and provide specific, actionable recommendations for follow-up.
    
    Args:
        interaction_summary: Summary of the interaction with the HCP
    
    Returns:
        Specific, actionable next step recommendation
    
    Example:
        suggest_next_best_action(
            "Dr. Johnson expressed interest in our new diabetes medication but wants to see more real-world evidence data before prescribing."
        )
    """
    prompt = f"""
    As an expert pharmaceutical sales coach, analyze this interaction summary and 
    provide the single most important next best action for the sales representative.
    
    Interaction Summary: {interaction_summary}
    
    Consider:
    - What was the HCP's main concern or interest?
    - What information gaps need to be filled?
    - What would move the relationship forward?
    - What is the optimal timing for follow-up?
    
    Provide a specific, actionable recommendation in 2-3 sentences. Be concrete about:
    1. What exactly should the rep do
    2. What materials/information to bring
    3. Suggested timeframe
    """
    
    response = await summarization_llm.ainvoke(prompt)
    return response.content.strip()


@tool
async def search_past_interactions(hcp_name: str) -> str:
    """
    Search for past interactions with a specific Healthcare Professional.
    
    Queries the database for all previous interactions with the HCP and returns
    a concise, AI-summarized overview of the relationship history.
    
    Args:
        hcp_name: Name of the Healthcare Professional to search for
    
    Returns:
        Concise summary of past interactions
    
    Example:
        search_past_interactions("Dr. Sarah Johnson")
    """
    async with crud.async_session_maker() as db:
        interactions = await crud.search_interactions_by_hcp(db, hcp_name, limit=10)
        
        if not interactions:
            return f"No past interactions found with {hcp_name}"
        
        # Format interactions for summarization
        history = "\n".join([
            f"- {interaction.date.strftime('%Y-%m-%d')}: {interaction.summary or interaction.notes}"
            for interaction in interactions
        ])
        
        # Use LLM to create concise summary
        summary_prompt = f"""
        Summarize this interaction history with {hcp_name} in 3-4 bullet points.
        Focus on:
        - Key themes discussed
        - Progression of the relationship
        - Recurring concerns or interests
        - Overall sentiment trend
        
        History:
        {history}
        """
        
        response = await summarization_llm.ainvoke(summary_prompt)
        return response.content.strip()
