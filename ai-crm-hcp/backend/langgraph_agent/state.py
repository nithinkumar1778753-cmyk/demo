"""
LangGraph agent state definition.
Defines the TypedDict structure for agent state management.
"""
from typing import TypedDict, List, Optional
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """
    State structure for the HCP CRM AI agent.
    
    This state is passed through each node in the LangGraph workflow,
    maintaining context about the conversation, current HCP, and actions.
    
    Attributes:
        messages: List of all messages in the conversation (user + AI)
        hcp_name: Name of the Healthcare Professional being discussed
        action: Current action being performed by the agent
        interaction_id: ID of the interaction being created/updated (if applicable)
    """
    messages: List[BaseMessage]
    hcp_name: str
    action: str
    interaction_id: Optional[int]
