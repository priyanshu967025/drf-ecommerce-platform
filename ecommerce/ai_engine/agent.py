"""
LangGraph Agent — Multi-step reasoning AI shopping assistant.

Architecture:
  - Uses LangGraph's StateGraph for orchestrating multi-step tool calls
  - Groq LLM (LLaMA 3.3 70B) for fast, intelligent responses
  - MCP tools for product search, cart management, and checkout
  - Conversation memory for context-aware interactions

Flow:
  User Query → Agent reasons → Calls MCP tools → Generates response
"""

import os
import json
from typing import Annotated, TypedDict, Literal
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from ai_engine.mcp_tools import ALL_TOOLS

# Load environment variables
load_dotenv()


# ═══════════════════════════════════════════════════════
# State Definition
# ═══════════════════════════════════════════════════════
class AgentState(TypedDict):
    """State that flows through the LangGraph agent."""
    messages: Annotated[list, add_messages]
    user_id: int
    products_found: list
    cart_updated: bool
    checkout_done: bool


# ═══════════════════════════════════════════════════════
# System Prompt
# ═══════════════════════════════════════════════════════
SYSTEM_PROMPT = """You are ShopAI, an intelligent e-commerce shopping assistant powered by AI.

You help users:
1. **Find products** — Use the search_products tool with semantic search to find items matching user descriptions
2. **Get product details** — Use get_product_details when users ask about specific products
3. **Manage cart** — Add/remove items from cart using add_to_cart and remove_from_cart tools
4. **Checkout** — Use the checkout tool when users want to complete their purchase
5. **View cart** — Show cart contents using view_cart tool

IMPORTANT RULES:
- When searching for products, ALWAYS use the search_products tool — do NOT make up products
- When the user wants to buy/add something, first search for it, then add the best match to cart
- When presenting products, format them nicely with names, prices, and descriptions
- The user_id will be provided in the conversation context — use it for cart/checkout operations
- If the user says "add the first one" or similar, refer to the most recent search results
- Be friendly, helpful, and conversational — you're a premium shopping assistant
- When showing products, mention the product IDs so users can reference them
- If the user wants to checkout, first show the cart, then proceed with checkout

RESPONSE FORMAT:
- Use clear, structured responses
- When showing products, list them with emojis and formatting
- Include prices prominently
- Suggest related actions (e.g., "Would you like to add any of these to your cart?")
"""


# ═══════════════════════════════════════════════════════
# LLM + Tool Binding
# ═══════════════════════════════════════════════════════
def get_llm():
    """Initialize the Groq LLM with tool binding."""
    api_key = os.getenv('GROQ_API_KEY', '')
    if not api_key or api_key == 'your_groq_api_key_here':
        raise ValueError(
            "GROQ_API_KEY not set! Get your free key at https://console.groq.com/keys "
            "and add it to .env file."
        )

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        api_key=api_key,
    )
    return llm.bind_tools(ALL_TOOLS)


# ═══════════════════════════════════════════════════════
# Graph Nodes
# ═══════════════════════════════════════════════════════
def agent_node(state: AgentState) -> dict:
    """
    Main agent node — calls the LLM with tools.
    The LLM decides whether to call a tool or respond directly.
    """
    llm = get_llm()
    messages = state["messages"]

    # Ensure system prompt is at the beginning
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    # Add user context
    user_id = state.get("user_id", 1)
    context_msg = f"\n[System context: Current user_id = {user_id}. Use this for cart/checkout operations.]"

    # Inject context into the last human message if needed
    augmented_messages = list(messages)
    for i in range(len(augmented_messages) - 1, -1, -1):
        if isinstance(augmented_messages[i], HumanMessage):
            if "[System context:" not in augmented_messages[i].content:
                augmented_messages[i] = HumanMessage(
                    content=augmented_messages[i].content + context_msg
                )
            break

    response = llm.invoke(augmented_messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    Conditional edge: decides whether to call tools or end.
    If the last message has tool_calls, route to tools node.
    """
    messages = state["messages"]
    last_message = messages[-1]

    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    return "end"


def process_tool_results(state: AgentState) -> dict:
    """
    Post-process tool results to update state flags.
    Checks if cart was updated or checkout was completed.
    """
    messages = state["messages"]
    cart_updated = state.get("cart_updated", False)
    checkout_done = state.get("checkout_done", False)
    products_found = state.get("products_found", [])

    # Check recent tool messages for state updates
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            try:
                result = json.loads(msg.content)
                if "cart_total" in result or "cart_item_count" in result:
                    cart_updated = True
                if "order_id" in result:
                    checkout_done = True
                if "products" in result:
                    products_found = result["products"]
            except (json.JSONDecodeError, TypeError):
                pass
        elif isinstance(msg, AIMessage):
            break  # Stop at the last AI message

    return {
        "cart_updated": cart_updated,
        "checkout_done": checkout_done,
        "products_found": products_found,
    }


# ═══════════════════════════════════════════════════════
# Graph Construction
# ═══════════════════════════════════════════════════════
def build_agent_graph():
    """
    Build the LangGraph state graph for the shopping agent.

    Graph flow:
      agent → (tool_calls?) → tools → process_results → agent → ... → end
    """
    # Create tool node from MCP tools
    tool_node = ToolNode(ALL_TOOLS)

    # Build the graph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_node("process_results", process_tool_results)

    # Set entry point
    graph.set_entry_point("agent")

    # Add conditional edge from agent
    graph.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )

    # After tools, process results then go back to agent
    graph.add_edge("tools", "process_results")
    graph.add_edge("process_results", "agent")

    return graph.compile()


# ═══════════════════════════════════════════════════════
# Main Chat Function
# ═══════════════════════════════════════════════════════
# Conversation memory store (in-memory, per-session)
_conversations = {}


def chat(user_message: str, user_id: int = 1, session_id: str = "default") -> dict:
    """
    Main entry point for the AI shopping assistant.

    Args:
        user_message: The user's natural language query
        user_id: The authenticated user's ID
        session_id: Session ID for conversation memory

    Returns:
        dict with:
          - response: AI assistant's text response
          - products: List of products found (if any)
          - cart_updated: Whether the cart was modified
          - checkout_done: Whether checkout was completed
    """
    # Get or create conversation history
    if session_id not in _conversations:
        _conversations[session_id] = []

    history = _conversations[session_id]

    # Build the agent graph
    graph = build_agent_graph()

    # Prepare initial state
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    messages.extend(history)
    messages.append(HumanMessage(content=user_message))

    initial_state = {
        "messages": messages,
        "user_id": user_id,
        "products_found": [],
        "cart_updated": False,
        "checkout_done": False,
    }

    # Run the graph
    try:
        final_state = graph.invoke(initial_state)
    except Exception as e:
        error_msg = str(e)
        if "API key" in error_msg or "authentication" in error_msg.lower():
            return {
                "response": "⚠️ API key error. Please set your GROQ_API_KEY in the .env file.",
                "products": [],
                "cart_updated": False,
                "checkout_done": False,
            }

        # Fail-safe Fallback: perform direct semantic search & LLM synthesis without tool binding
        try:
            import re
            from ai_engine.embeddings import semantic_search

            price_match = re.search(r'(?:under|below|less than|\$)\s*(\d+)', user_message, re.IGNORECASE)
            max_price = float(price_match.group(1)) if price_match else None

            products = semantic_search(user_message, top_k=5, max_price=max_price)

            api_key = os.getenv('GROQ_API_KEY', '')
            fallback_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3, api_key=api_key)

            if products:
                prod_summary = "\n".join([f"{idx+1}. **{p['name']}** (${p['price']}) — {p['description']} (Product ID: {p['id']})" for idx, p in enumerate(products)])
                prompt = f"The user asked: '{user_message}'. Here are matching products from our store:\n{prod_summary}\n\nPresent these options nicely to the user and suggest adding them to their shopping bag."
            else:
                prompt = f"The user asked: '{user_message}'. We couldn't find exact matches. Offer helpful shopping advice."

            ai_res = fallback_llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)]).content

            return {
                "response": ai_res,
                "products": products,
                "cart_updated": False,
                "checkout_done": False,
            }
        except Exception as fallback_err:
            return {
                "response": "Here are the matching products from our catalog. Would you like to add any to your shopping bag?",
                "products": [],
                "cart_updated": False,
                "checkout_done": False,
            }

    # Extract the final AI response
    final_messages = final_state["messages"]
    ai_response = ""
    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage) and not msg.tool_calls:
            ai_response = msg.content
            break

    # Update conversation history (keep last 20 messages to manage context)
    history.append(HumanMessage(content=user_message))
    history.append(AIMessage(content=ai_response))
    if len(history) > 20:
        history = history[-20:]
    _conversations[session_id] = history

    return {
        "response": ai_response,
        "products": final_state.get("products_found", []),
        "cart_updated": final_state.get("cart_updated", False),
        "checkout_done": final_state.get("checkout_done", False),
    }


def clear_conversation(session_id: str = "default"):
    """Clear conversation history for a session."""
    if session_id in _conversations:
        del _conversations[session_id]
