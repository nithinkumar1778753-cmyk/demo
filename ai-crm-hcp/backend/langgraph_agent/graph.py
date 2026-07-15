"""
LangGraph agent workflow definition.
Creates the state graph with tool-calling capabilities for the HCP CRM agent.
"""
import os
from typing import Literal
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from langgraph_agent.state import AgentState
from langgraph_agent.tools import (
    log_interaction,
    edit_interaction,
    get_hcp_profile,
    suggest_next_best_action,
    search_past_interactions,
)


# Initialize Groq LLM for agent
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is not set")

# Use gemma2-9b-it for fast, reliable tool-calling
agent_llm = ChatGroq(model="gemma2-9b-it", temperature=0, api_key=GROQ_API_KEY)

# Define the 5 tools
tools = [
    log_interaction,
    edit_interaction,
    get_hcp_profile,
    suggest_next_best_action,
    search_past_interactions,
]

# Bind tools to the LLM
llm_with_tools = agent_llm.bind_tools(tools)


def call_model(state: AgentState) -> AgentState:
    """
    Node that calls the LLM with the current conversation state.
    
    The LLM will either:
    1. Respond directly if no tool is needed
    2. Return a tool call if action is required
    
    Args:
        state: Current agent state including messages
        
    Returns:
        Updated state with new AI message
    """
    messages = state["messages"]
    
    # Invoke LLM with conversation history
    response = llm_with_tools.invoke(messages)
    
    # Update state with AI response
    return {
        "messages": [*messages, response],
        "action": "thinking" if response.tool_calls else "responding",
    }


def should_continue(state: AgentState) -> Literal["tools", END]:
    """
    Routing logic to determine next step after LLM call.
    
    Checks if the LLM requested any tool calls:
    - If yes: route to ToolNode to execute tools
    - If no: end the conversation and return response
    
    Args:
        state: Current agent state
        
    Returns:
        Either "tools" to execute tools or END to finish
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # Check if LLM requested tool calls
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    
    # No tools needed, end conversation
    return END


# Build the LangGraph workflow
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

# Set entry point
workflow.set_entry_point("agent")

# Add edges
workflow.add_conditional_edges(
    source="agent",
    condition=should_continue,
    mapping={
        "tools": "tools",
        END: END,
    },
)

# After tools execute, return to agent for final response
workflow.add_edge("tools", "agent")

# Compile the graph
app = workflow.compile()
