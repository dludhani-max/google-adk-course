
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import load_memory


# ============================================================
# 1. WRITE MEMORY
# ============================================================

async def save_to_memory(
    callback_context: CallbackContext
) -> None:

    await callback_context.add_session_to_memory()

    print("[MEMORY] Session saved to memory.")


# ============================================================
# 2. ROOT AGENT
# ============================================================

root_agent = Agent(

    name="memory_agent",

    model="gemini-3.5-flash",

    description=(
        "A cafe assistant that retrieves customer "
        "preferences from previous conversations."
    ),

    instruction=(
        "You are the order assistant at LearnGoogleADK Cafe. "

        "Use what you know from past conversations "
        "with the customer. "

        "If the customer mentions an earlier visit, "
        "their usual order, previous preferences or "
        "previously mentioned allergies, call load_memory. "

        "Search with short keywords such as coffee, "
        "sugar, butter or peanuts. "

        "If the customer provides new preferences, "
        "acknowledge them directly. "

        "If no relevant memory is found, continue "
        "the conversation normally. "

        "After retrieving memory, always provide "
        "a user-facing text response. "

        "Do not invent past customer preferences. "

        "Keep replies short and friendly."
    ),

    # READ: Agent decides when to retrieve memory
    tools=[load_memory],

    # WRITE: Save the session after agent execution
    after_agent_callback=save_to_memory,
)
