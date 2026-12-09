# Learning Google ADK — Agents, Tools, MCP, Sessions, State & Memory

Hands-on notes and mini-projects from learning **Google's Agent Development Kit (ADK)**.
Each folder is a small, runnable agent that demonstrates one concept. Read this file
top to bottom: concepts are in the order they build on each other.

> Built with `google-adk` 2.14 and Gemini models (`gemini-3.5-flash`), plus one OpenAI model via LiteLLM.

---

## Table of Contents

1. [What is Google ADK?](#1-what-is-google-adk)
2. [What are agents and multi-agent systems?](#2-what-are-agents-and-multi-agent-systems)
3. [Why do we need libraries (frameworks)?](#3-why-do-we-need-libraries-frameworks)
4. [Setting up Google ADK](#4-setting-up-google-adk)
5. [Tools and the types of tools in ADK](#5-tools-and-the-types-of-tools-in-adk)
6. [What is MCP?](#6-what-is-mcp)
7. [Building agents using MCP](#7-building-agents-using-mcp)
8. [Structured outputs](#8-structured-outputs)
9. [Sessions, events, session services and runners](#9-sessions-events-session-services-and-runners)
10. [State](#10-state)
11. [Memory](#11-memory)
12. [Project index](#12-project-index)

---

## 1. What is Google ADK?

**ADK (Agent Development Kit)** is Google's open-source Python framework for building,
running, and deploying AI agents. It gives you:

- An `Agent` class: a model + instructions + tools.
- A **runtime** (`Runner`) that runs the agent loop: call the model, run tools, feed
  results back, repeat until there's a final answer.
- **Sessions, state, and memory** services so conversations persist.
- A dev UI (`adk web`), a CLI (`adk run`), and an API server (`adk api_server`).
- Model-agnostic: Gemini natively, and other models (OpenAI, Anthropic, …) through `LiteLlm`.

The smallest agent in this repo ([`adklearn_bot/agent.py`](adklearn_bot/agent.py)):

```python
from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    model=LiteLlm(model="openai/gpt-4o"),   # or simply "gemini-3.5-flash"
    name="root_agent",
    description="A helpful assistant for user questions.",
    instruction="Answer user questions to the best of your knowledge",
)
```

`adk web` looks for a variable named **`root_agent`** in each agent package.

---

## 2. What are agents and multi-agent systems?

An **LLM** only produces text. An **agent** wraps an LLM in a loop so it can *act*:

```
User ─▶ Agent ─▶ LLM decides ─┬─▶ final answer ─▶ User
                              └─▶ call a tool ─▶ tool result ─▶ back to LLM (loop)
```

An agent = **model** (the brain) + **instructions** (the job) + **tools** (the hands) +
**context** (session, state, memory).

A **multi-agent system** splits a big job across several specialised agents instead of
one agent with a huge prompt and 30 tools:

| Pattern | ADK building block | Example |
|---|---|---|
| Coordinator / router | `Agent(sub_agents=[...])` — the LLM delegates | A help-desk agent routing to *refund* or *tech* agents |
| Pipeline | `SequentialAgent` | Extract → validate → summarise |
| Fan-out | `ParallelAgent` | Search three sources at once |
| Retry / refine | `LoopAgent` | Write → critique → rewrite until good |
| Agent as a tool | `AgentTool(agent)` | A "search agent" used as a tool by the main agent |

Why bother: smaller prompts per agent, easier testing, better tool choice, and you can
mix models (a cheap model for routing, a strong one for reasoning).

---

## 3. Why do we need libraries (frameworks)?

You *can* call the Gemini API directly. But then you hand-write everything an agent needs:

- Turning Python functions into JSON tool schemas.
- The tool-calling loop (parse the call → run it → send the result back → repeat).
- Storing conversation history per user and per conversation.
- Retries, streaming, callbacks, logging, a debugging UI, deployment.

ADK gives you all of that, so your code is just **what the agent knows and can do**.
Compare: the full world-clock agent is one function and one `Agent(...)` call.

---

## 4. Setting up Google ADK

```bash
# 1. Create a virtual environment (Python 3.10+)
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install ADK and everything the projects use (pinned in requirements.txt)
pip install -r requirements.txt

# 3. Scaffold a new agent
adk create my_agent
```

Every agent folder needs:

```
my_agent/
├── __init__.py      # from . import agent
├── agent.py         # defines root_agent
└── .env             # API keys (never commit this!)
```

`.env` for a Gemini API key (get one from [Google AI Studio](https://aistudio.google.com/apikey)):

```env
GOOGLE_GENAI_USE_ENTERPRISE=0
GOOGLE_API_KEY=your-key-here
```

Run it **from the parent folder** (the one that contains the agent folders):

```bash
adk web      # browser dev UI at http://localhost:8000 — pick an agent from the dropdown
adk run google_agent   # chat in the terminal
```

> `.env` files are git-ignored in this repo. Each agent folder has a `.env.example`
> listing exactly the keys it needs — copy it and fill it in:
>
> ```bash
> for f in $(find . -name .env.example -not -path './.venv/*'); do cp -n "$f" "${f%.example}"; done
> ```
>
> Extra keys used here: `TAVILY_API_KEY`, `OPENAI_API_KEY`, `GITHUB_TOKEN`, and for
> Memory Bank `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `MEMORY_BANK_ID`.

[`basic.ipynb`](basic.ipynb) walks through checking your key and listing Gemini models.

---

## 5. Tools and the types of tools in ADK

A **tool** is something the agent can *do* beyond generating text: look up data, call an
API, run code. The LLM reads each tool's name, docstring, and parameters, then decides
when to call it.

### 5.1 Function tools — your own Python functions

Write a normal function with type hints and a clear docstring; ADK builds the schema.
Return a `dict` with a `status` so the model can handle errors.
([`world_clock_agent`](world_clock_agent/agent.py))

```python
def get_current_time(timezone: str) -> dict:
    """Get the current date and time in a given time zone.
    Args:
        timezone: An IANA time zone name, e.g. "Asia/Kolkata".
    """
    ...
    return {"status": "success", "time": now.strftime("%H:%M")}

root_agent = Agent(model="gemini-3.5-flash", name="clock_agent",
                   instruction="...call get_current_time...", tools=[get_current_time])
```

Real business example: [`course_customer_agent`](course_customer_agent/) — six function
tools over a SQLite DB for a refund workflow (identify student → list enrollments →
check eligibility → request refund with confirmation).

### 5.2 Built-in tools — provided by Google

| Tool | Example | Note |
|---|---|---|
| `google_search` | [`google_agent`](google_agent/agent.py) | Grounded web search |
| `BuiltInCodeExecutor` | [`code_execution_agent`](code_execution_agent/agent.py) | Gemini writes **and runs** Python. Goes in `code_executor=`, **not** `tools=` |

### 5.3 Third-party tools — wrap another framework's tools

ADK can reuse LangChain (and CrewAI) tools. [`tavily_search_agent`](tavily_search_agent/agent.py):

```python
from google.adk.tools.langchain_tool import LangchainTool
from langchain_tavily import TavilySearch

tavily_tool = LangchainTool(tool=TavilySearch(max_results=5))
root_agent = Agent(..., tools=[tavily_tool])
```

### 5.4 MCP tools — tools served by an MCP server

See [section 6](#6-what-is-mcp).

### 5.5 Combining tools

[`combined_tool_agent`](combined_tool_agent/agent.py) uses built-in search + Tavily +
a function tool + code execution in one agent. The instruction tells the model *when*
to use which tool — that's the key to good tool selection.

Other tool kinds worth knowing: **agent-as-a-tool** (`AgentTool`), **OpenAPI tools**
(generated from a spec), and **long-running / confirmation tools** (human approval
before an action — used by `request_refund` and the coding agent's shell).

---

## 6. What is MCP?

**MCP (Model Context Protocol)** is an open standard for connecting AI apps to tools and
data. Think *"USB-C for AI tools"*: write a tool server once, and any MCP client
(ADK, Claude, Cursor, VS Code…) can use it.

```
ADK Agent (MCP client) ──▶ MCP server ──▶ filesystem / GitHub / database / your API
```

- An **MCP server** exposes tools (plus resources and prompts).
- The **client** discovers those tools at startup — you don't write schemas yourself.
- **Transports:** `stdio` (local process launched by the agent) or
  **Streamable HTTP** (remote server, usually with an auth header).

Without MCP, every framework needs its own integration for every service (N × M).
With MCP it's N + M.

---

## 7. Building agents using MCP

In ADK an MCP server becomes a `McpToolset` you put in `tools=[...]`.

**[`mcp_agent`](mcp_agent/agent.py)** — local filesystem (stdio) + GitHub (remote HTTP):

```python
filesystem_tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-filesystem", str(folder)],
        )
    )
)

github_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={"Authorization": f"Bearer {github_token}"},
    )
)

root_agent = Agent(name="github_publisher", model="gemini-3.5-flash",
                   instruction="...", tools=[filesystem_tools, github_tools])
```

**[`coding_agent`](coding_agent/)** — a full coding agent with three MCP servers,
including **our own** MCP server ([`servers/shell_server.py`](coding_agent/servers/shell_server.py))
that only runs allow-listed commands (`python`, `pytest`, `pip`, `git`). It shows two
safety ideas:

- `tool_filter=[...]` — expose only the tools the agent needs.
- `require_confirmation=shell_needs_confirmation` — human approval for risky commands,
  auto-approve safe ones like `pytest` and `git status`.

See [`coding_agent/README.md`](coding_agent/README.md) for setup.

---

## 8. Structured outputs

### What

Force the agent's reply to be **JSON matching a Pydantic schema** instead of free text.

```python
class Ticket(BaseModel):
    category: Literal["refund", "technical", "course_query", "payment", "other"]
    urgency: Literal["low", "medium", "high"]
    needs_human: bool

root_agent = Agent(name="ticket_classifier", model="gemini-3.5-flash",
                   instruction="Classify the support message.",
                   output_schema=Ticket,      # reply must match this
                   output_key="ticket")       # also saved to state["ticket"]
```

Input: *"I paid twice and I'm furious!"* → `{"category": "payment", "urgency": "high", "needs_human": true}`

### Why we need it

- **Code consumes it, not humans.** You can't reliably `if` on a paragraph; you can on
  `ticket.needs_human`.
- **Validation**: `Literal` limits the choices, `Field(ge=0, le=500000)` bounds numbers,
  `str | None` means "leave empty if not mentioned — don't guess".
- **Pipelines**: one agent's structured output (via `output_key` → state) becomes the
  next agent's input.

Examples: [`ticket_classifier_agent`](ticket_classifier_agent/agent.py) (classification) and
[`structured_output_agent`](structured_output_agent/agent.py) (extracting name, email,
courses, and budget from a messy enquiry — e.g. converts "15k" → `15000`).

> Note: an agent with `output_schema` is meant to answer in that shape, so keep it
> focused on extraction/classification rather than multi-step tool use.

---

## 9. Sessions, events, session services and runners

`adk web` hides all of this. To build your **own app** (a script, an API, a Streamlit
UI) you wire these pieces yourself.

| Concept | What it is |
|---|---|
| **Session** | One conversation thread. Has `id`, `app_name`, `user_id`, `events`, `state`. |
| **Event** | One thing that happened in a session: a user message, a model reply, a tool call, a tool result. The session's history is its list of events. |
| **SessionService** | Where sessions are stored. `InMemorySessionService` (lost on exit), `DatabaseSessionService` (SQLite/Postgres), `VertexAiSessionService` (managed). |
| **Runner** | The engine. Takes a user message, loads the session, runs the agent loop, **yields events**, and appends them to the session. |

```
Your app ─▶ Runner.run(user_id, session_id, message)
              │  loads session from SessionService
              │  runs Agent (LLM ⇄ tools)
              └─▶ yields Events ─▶ your app prints the final one
                       └─▶ saved back to the session
```

### Mini-project 1 — [`session_runner_demo`](session_runner_demo/run_agent.py)

Proves that memory of the chat lives **in the session**:

```python
session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

chat_1 = create_session()
ask(chat_1.id, "Hi, my name is Deepak")
ask(chat_1.id, "What is my name?")   # same session → knows "Deepak"

chat_2 = create_session()
ask(chat_2.id, "What is my name?")   # new session → doesn't know
```

Reading events from the runner:

```python
for event in runner.run(user_id=USER_ID, session_id=session_id, new_message=message):
    if event.is_final_response():
        print(event.content.parts[0].text)
```

Run: `cd session_runner_demo && python run_agent.py`

### Mini-project 2 — [`runner_chatbot_demo`](runner_chatbot_demo/)

A ChatGPT-style Streamlit app: sidebar of past chats, new-chat button, history that
**survives restarts** because it uses `DatabaseSessionService` with SQLite.
`chat_service.py` holds the ADK logic; `app.py` is only UI.

Run: `cd runner_chatbot_demo && streamlit run app.py`

---

## 10. State

### What is state?

`session.state` is a **key-value scratchpad** attached to a session. Events are the
full transcript; state is the handful of **facts the agent needs right now**
(selected course, current order, user's name).

### Why we need it

- Tools can **share data** without passing it through the LLM
  (`save_course_choice` writes, `get_fee` reads).
- Instructions can **read state directly** with templating: `{student_name?}`
  (the `?` means "empty if missing").
- Your app can **inject context** (user name, plan, settings) without it being a chat message.

### Ways to read/write state

```python
# 1. In a tool
def save_course_choice(course: str, tool_context: ToolContext) -> dict:
    tool_context.state["selected_course"] = course.lower()

# 2. In the instruction
instruction = "The student's name is {student_name?}. Explanation level: {mode?}"

# 3. From the app: initial state, or a per-message state_delta
session_service.create_session(app_name=..., user_id=..., state={"student_name": "deepak"})
runner.run(..., new_message=msg, state_delta={"mode": "beginner"})

# 4. Automatically: output_key saves the agent's final reply
Agent(..., output_key="final_reply")
```

### State scopes (prefixes)

| Prefix | Shared across | Example from [`cafe_agent`](cafe_agent/agent.py) |
|---|---|---|
| *(none)* | this session only | `order` — the current order |
| `user:` | all sessions of the same user | `user:name`, `user:diet` |
| `app:` | every user of the app | `app:todays_special` |
| `temp:` | this invocation only, never saved | intermediate values |

> `user:` and `app:` scopes persist across sessions only with a persistent session service.

Examples: [`state_demo`](state_demo/) (state from tools, instructions and `state_delta`)
and [`cafe_agent`](cafe_agent/agent.py) (all three scopes in one agent).

---

## 11. Memory

### What is memory?

**Memory** is long-term knowledge **searched across past conversations**. A new session
starts empty; memory lets the agent recall *"you're allergic to peanuts"* from last week.

### State vs memory

| | State | Memory |
|---|---|---|
| Lives in | One session (or user/app scope) | A separate **MemoryService** |
| Shape | Exact key-value pairs you define | Conversations / extracted facts |
| Access | Direct lookup: `state["order"]` | **Search** by keyword or meaning |
| Written by | Tools, `output_key`, `state_delta` | Explicitly: `add_session_to_memory(...)` |
| Good for | "What's in the current order?" | "What did this customer tell us before?" |

### Key properties of memory

- **Explicit write** — chatting does *not* save anything. Your app (or a callback)
  must call `add_session_to_memory` / `add_events_to_memory`.
- **Scoped by `app_name` + `user_id`** — one user can't see another's memories.
- **Searched, not loaded wholesale** — only relevant snippets come back.
- **Pluggable** — swap the service without changing the agent.

### Memory services

| Service | How it searches | Persistence |
|---|---|---|
| `InMemoryMemoryService` | Keyword match on raw events | Lost on exit — for learning |
| `VertexAiMemoryBankService` | An LLM **extracts facts** ("allergic to peanuts") and searches by **meaning** | Managed in Google Cloud |

### Reading memory: `load_memory` vs `preload_memory`

| Tool | Who decides | Behavior |
|---|---|---|
| `load_memory` | The **agent** | Agent calls it when it thinks past info helps (e.g. "my usual") |
| `preload_memory` | **Automatic** | Searches memory every turn and adds results to the prompt |

`load_memory` saves tokens and latency; `preload_memory` never forgets to look.

### Writing memory: from the app or a callback

[`memory_demo/memory_agent/agent.py`](memory_demo/memory_agent/agent.py) saves
automatically after every turn with a callback:

```python
async def save_to_memory(callback_context: CallbackContext) -> None:
    await callback_context.add_session_to_memory()

root_agent = Agent(name="memory_agent", model="gemini-3.5-flash",
                   instruction="...call load_memory for past preferences...",
                   tools=[load_memory],                 # READ
                   after_agent_callback=save_to_memory) # WRITE
```

The Runner must be given the memory service:

```python
runner = Runner(agent=root_agent, app_name=APP_NAME,
                session_service=session_service, memory_service=memory_service)
```

### Vertex AI Memory Bank

1. Set `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` in `memory_agent/.env`
   and authenticate: `gcloud auth application-default login`.
2. `python create_memory_bank.py` once → add the printed `MEMORY_BANK_ID` to `.env`.
3. `python run_agent_memory_bank.py`:
   - Session 1: *"One cold coffee, less sweet. I'm allergic to peanuts."*
   - App saves the session → Memory Bank extracts facts.
   - Session 2 (new!): *"Do I have any food restrictions?"* → agent calls `load_memory`
     → *"Yes, you're allergic to peanuts."*
4. `view_memories.py` / `delete_memories.py` inspect and clean up the bank
   (they read the same `.env` values).

Local version without Google Cloud: `python run_agent.py` (uses `InMemoryMemoryService`).

---

## 12. Project index

| Folder | Concept | Run |
|---|---|---|
| [`adklearn_bot`](adklearn_bot/) | First agent; non-Gemini model via LiteLLM; `GenerateContentConfig` | `adk web` |
| [`world_clock_agent`](world_clock_agent/) | Function tool | `adk web` |
| [`google_agent`](google_agent/) | Built-in `google_search` | `adk web` |
| [`code_execution_agent`](code_execution_agent/) | Built-in code executor | `adk web` |
| [`tavily_search_agent`](tavily_search_agent/) | Third-party (LangChain) tool | `adk web` |
| [`combined_tool_agent`](combined_tool_agent/) | Many tool types in one agent | `adk web` |
| [`course_customer_agent`](course_customer_agent/) | Real workflow over SQLite + confirmation | `python course_customer_agent/setup_database.py`, then `adk web` |
| [`mcp_agent`](mcp_agent/) | MCP: filesystem (stdio) + GitHub (HTTP) | `adk web` |
| [`coding_agent`](coding_agent/) | MCP: custom server, tool filters, approvals | see its README |
| [`structured_output_agent`](structured_output_agent/) | Structured extraction | `adk web` |
| [`ticket_classifier_agent`](ticket_classifier_agent/) | Structured classification | `adk web` |
| [`session_runner_demo`](session_runner_demo/) | Sessions, events, Runner in a script | `python run_agent.py` |
| [`runner_chatbot_demo`](runner_chatbot_demo/) | Persistent sessions + Streamlit UI | `streamlit run app.py` |
| [`state_demo`](state_demo/) | State from tools, instructions, `state_delta` | `python run_agent.py` |
| [`cafe_agent`](cafe_agent/) | State scopes: session / `user:` / `app:` | `adk web` |
| [`memory_demo`](memory_demo/) | Memory: in-memory + Vertex AI Memory Bank | `python run_agent.py` |

---

## Security notes

- Never commit `.env` files — they are git-ignored here.
- Local databases (`*.db`, `.adk/`) are git-ignored; `learngoogleadk.db` is regenerated by `setup_database.py`.
- MCP tools can act on real systems: use `tool_filter`, a scoped folder, and confirmations.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
