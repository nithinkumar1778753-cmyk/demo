"""
CRUD operations for Interaction model.
Provides async database operations for creating, reading, updating, and searching interactions.
"""
from typing import Optional, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from models import Interaction, InteractionType, Sentiment
from schemas import InteractionCreate, InteractionUpdate


async def create_interaction(db: AsyncSession, interaction_data: InteractionCreate) -> Interaction:
    """
    Create a new interaction in the database.
    
    Args:
        db: Async database session
        interaction_data: Pydantic model with interaction data
        
    Returns:
        Created Interaction object
    """
    db_interaction = Interaction(
        hcp_name=interaction_data.hcp_name,
        specialty=interaction_data.specialty,
        date=interaction_data.date or datetime.utcnow(),
        interaction_type=interaction_data.interaction_type,
        notes=interaction_data.notes,
    )
    db.add(db_interaction)
    await db.flush()
    await db.refresh(db_interaction)
    return db_interaction


async def get_interaction(db: AsyncSession, interaction_id: int) -> Optional[Interaction]:
    """
    Get a single interaction by ID.
    
    Args:
        db: Async database session
        interaction_id: Primary key of the interaction
        
    Returns:
        Interaction object or None if not found
    """
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    return result.scalar_one_or_none()


async def update_interaction(
    db: AsyncSession, 
    interaction_id: int, 
    update_data: InteractionUpdate
) -> Optional[Interaction]:
    """
    Update an existing interaction.
    
    Args:
        db: Async database session
        interaction_id: Primary key of the interaction to update
        update_data: Pydantic model with fields to update
        
    Returns:
        Updated Interaction object or None if not found
    """
    db_interaction = await get_interaction(db, interaction_id)
    if not db_interaction:
        return None
    
    # Update only provided fields
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    for field, value in update_dict.items():
        setattr(db_interaction, field, value)
    
    await db.flush()
    await db.refresh(db_interaction)
    return db_interaction


async def search_interactions_by_hcp(
    db: AsyncSession, 
    hcp_name: str, 
    limit: int = 10
) -> List[Interaction]:
    """
    Search for interactions by HCP name (case-insensitive partial match).
    
    Args:
        db: Async database session
        hcp_name: Name or partial name of the HCP
        limit: Maximum number of results to return
        
    Returns:
        List of matching Interaction objects
    """
    # Case-insensitive partial match using ILIKE
    result = await db.execute(
        select(Interaction)
        .where(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
        .order_by(Interaction.date.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_interactions_count_by_hcp(db: AsyncSession, hcp_name: str) -> int:
    """
    Get total count of interactions for a specific HCP.
    
    Args:
        db: Async database session
        hcp_name: Name of the HCP
        
    Returns:
        Total count of interactions
    """
    result = await db.execute(
        select(func.count()).where(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
    )
    return result.scalar() or 0


async def delete_interaction(db: AsyncSession, interaction_id: int) -> bool:
    """
    Delete an interaction by ID.
    
    Args:
        db: Async database session
        interaction_id: Primary key of the interaction to delete
        
    Returns:
        True if deleted, False if not found
    """
    db_interaction = await get_interaction(db, interaction_id)
    if not db_interaction:
        return False
    
    await db.delete(db_interaction)
    await db.flush()
    return True
