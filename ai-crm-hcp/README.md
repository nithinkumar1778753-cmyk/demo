# AI-First CRM HCP Module – Log Interaction Screen

A production-ready, AI-powered Customer Relationship Management module for logging interactions with Healthcare Professionals (HCPs). Built with FastAPI, LangGraph, React, and Redux Toolkit.

## 🎯 Project Overview

This application provides two modes for logging HCP interactions:

1. **Structured Form** - Traditional form-based data entry
2. **AI Chat Assistant** - Conversational interface powered by LangGraph agents that automatically extracts entities, logs interactions, and suggests next best actions

### Key Features

- 🤖 **AI Agent** with 5 specialized tools:
  - `log_interaction` - Automatically extract entities and save to DB
  - `edit_interaction` - Intelligently merge updates with existing data
  - `get_hcp_profile` - Retrieve HCP context and history
  - `suggest_next_best_action` - AI-powered recommendations using Llama-3.3-70B
  - `search_past_interactions` - Query and summarize interaction history

- ⚡ **Fast Backend** using FastAPI async patterns + Groq API (gemma2-9b-it & llama-3.3-70b-versatile)
- 🎨 **Modern Frontend** with React 18, TypeScript, Tailwind CSS, and Redux Toolkit
- 💾 **PostgreSQL Database** with async SQLAlchemy ORM
- 🔌 **Zero-Docker Setup** - Works with free Neon.tech or Supabase PostgreSQL

---

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **PostgreSQL Database** (use free tier from [Neon.tech](https://neon.tech) or [Supabase](https://supabase.com))
- **Groq API Key** - Get free at [console.groq.com](https://console.groq.com)

---

## 🚀 Quick Start

### Step 1: Clone & Navigate

```bash
cd ai-crm-hcp
```

### Step 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Edit .env and add your credentials:
# - GROQ_API_KEY=your_actual_groq_api_key
# - DATABASE_URL=postgresql+asyncpg://user:password@host:port/database
```

**Database URL Examples:**

- **Neon.tech**: `postgresql+asyncpg://username:password@ep-xxx.region.aws.neon.tech/dbname?sslmode=require`
- **Supabase**: `postgresql+asyncpg://postgres:password@db.xxx.supabase.co:5432/postgres`
- **Local PostgreSQL**: `postgresql+asyncpg://postgres:password@localhost:5432/hcp_crm`

### Step 3: Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd ../frontend

# Install dependencies
npm install

# Create .env file from example
cp .env.example .env
```

### Step 4: Run the Application

**Terminal 1 - Backend:**

```bash
cd backend
source venv/bin/activate  # If not already activated
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

**Terminal 2 - Frontend:**

```bash
cd frontend
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## 📁 Project Structure

```
ai-crm-hcp/
├── backend/
│   ├── .env.example          # Environment variables template
│   ├── main.py               # FastAPI application & endpoints
│   ├── database.py           # Async SQLAlchemy setup
│   ├── models.py             # SQLAlchemy models (Interaction)
│   ├── schemas.py            # Pydantic validation schemas
│   ├── crud.py               # Database CRUD operations
│   ├── langgraph_agent/      # AI Agent implementation
│   │   ├── __init__.py
│   │   ├── state.py          # AgentState TypedDict
│   │   ├── tools.py          # 5 LangChain tools
│   │   └── graph.py          # LangGraph workflow
│   └── requirements.txt      # Python dependencies
│
├── frontend/
│   ├── .env.example          # Environment variables template
│   ├── package.json          # Node.js dependencies
│   ├── tailwind.config.js    # Tailwind CSS configuration
│   ├── index.html            # HTML entry point
│   ├── vite.config.ts        # Vite configuration
│   └── src/
│       ├── index.css         # Global styles + Inter font
│       ├── main.tsx          # React entry point
│       ├── App.tsx           # Main app component
│       ├── store/
│       │   └── store.ts      # Redux store configuration
│       ├── features/
│       │   └── interactionSlice.ts  # Redux slice
│       ├── components/
│       │   ├── Layout.tsx           # App layout
│       │   ├── LogInteractionScreen.tsx  # Main screen
│       │   ├── StructuredForm.tsx    # Form component
│       │   └── ChatInterface.tsx     # Chat component
│       └── services/
│           └── api.ts        # Axios API client
│
└── README.md                 # This file
```

---

## 🎬 Video Demo Script (10-15 minutes)

### Introduction (1 minute)
"Welcome to the AI-First CRM HCP Module. This application revolutionizes how pharmaceutical sales representatives log interactions with Healthcare Professionals. Let me show you both the traditional structured form approach and our innovative AI-powered conversational interface."

### Part 1: Structured Form (2 minutes)
1. Click on the "Structured Form" tab
2. Fill in the form:
   - HCP Name: "Dr. Sarah Johnson"
   - Specialty: "Cardiology"
   - Date: Today's date
   - Interaction Type: "In-Person Meeting"
   - Notes: "Discussed new anticoagulant medication. Dr. Johnson expressed interest in prescribing for high-risk patients. Requested more data on bleeding complications."
3. Click "Log Interaction"
4. Show success notification and the interaction appearing in "Recent Interactions" panel

**Narration:** "The structured form provides a familiar, reliable way to log interactions with all necessary fields. But let me show you the game-changer..."

### Part 2: AI Chat Assistant (5 minutes)
1. Switch to "AI Chat Assistant" tab
2. Type: "Log a meeting with Dr. Michael Chen from Oncology department. We discussed our new immunotherapy drug. He's very interested but wants to see real-world evidence data before committing. Meeting was today."
3. Watch as the AI:
   - Processes the message
   - Calls the `log_interaction` tool
   - Extracts entities (name, specialty, sentiment)
   - Saves to database
   - Returns confirmation

**Narration:** "Notice how the AI automatically extracted the HCP name, specialty, date, and created a summary. No manual form filling required!"

4. Follow up with: "What's the profile for Dr. Chen?"
5. Show the agent calling `get_hcp_profile` tool and returning context

6. Ask: "Suggest next best action based on this interaction"
7. Show the agent using `llama-3.3-70b-versatile` to provide actionable recommendation

**Narration:** "The AI uses Groq's powerful Llama-3.3-70B model to analyze the interaction and suggest specific, actionable next steps. In this case, it might recommend scheduling a follow-up with clinical data."

### Part 3: Tool Demonstration (3 minutes)
1. Show the agent searching past interactions: "Show me past interactions with Dr. Johnson"
2. Demonstrate editing: "Update the last interaction to add that Dr. Chen agreed to a follow-up meeting next month"
3. Show the Recent Interactions panel updating in real-time

### Part 4: Technical Highlights (2 minutes)
1. Open API docs at `http://localhost:8000/docs`
2. Show the chat endpoint and database models
3. Briefly explain the architecture:
   - FastAPI async backend
   - LangGraph agent with 5 tools
   - Groq API for ultra-fast inference
   - React + Redux frontend
   - PostgreSQL with async SQLAlchemy

### Conclusion (1 minute)
"This AI-first approach reduces interaction logging time by 70% while improving data quality through automatic entity extraction and sentiment analysis. The conversational interface feels natural, and the AI agent handles all the heavy lifting."

---

## 🔧 API Endpoints

### Chat Endpoint (AI Agent)
```
POST /api/interactions/chat
Body: { "message": "string", "thread_id": "string" }
Response: { "response": "string", "tool_calls": [], "final_state": {} }
```

### REST Endpoints (Structured Form)
```
POST   /api/interactions           - Create interaction
GET    /api/interactions/{id}      - Get interaction by ID
PUT    /api/interactions/{id}      - Update interaction
GET    /api/interactions           - List interactions (optional ?hcp_name filter)
GET    /health                     - Health check
```

---

## 🛠️ Development Tips

### Adding New Tools
1. Create tool function in `backend/langgraph_agent/tools.py` with `@tool` decorator
2. Add detailed docstring so LLM knows when to use it
3. Import and add to `tools` list in `backend/langgraph_agent/graph.py`

### Customizing AI Behavior
- Modify temperature in `tools.py` and `graph.py` (0 = deterministic, higher = more creative)
- Change system prompts in tool functions
- Swap models in Groq initialization

### Database Migrations
For production, use Alembic:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

---

## 🐛 Troubleshooting

### "GROQ_API_KEY environment variable is not set"
- Ensure `.env` file exists in backend directory
- Check that `GROQ_API_KEY` has no extra spaces or quotes

### Database Connection Error
- Verify DATABASE_URL format
- For Neon.tech/Supabase, ensure SSL mode is included
- Check firewall settings allow external connections

### Frontend Can't Connect to Backend
- Ensure backend is running on port 8000
- Check CORS settings in `main.py` allow `http://localhost:5173`
- Verify no proxy/firewall blocking localhost connections

### Tool Not Being Called by Agent
- Check tool docstrings are detailed enough
- Try adjusting temperature (lower = more predictable)
- Ensure tool names are descriptive

---

## 📄 License

MIT License - Feel free to use this codebase for demos, portfolios, or production projects.

---

## 🙏 Acknowledgments

- **Groq** - Ultra-fast LLM inference API
- **LangGraph** - Agentic workflows framework
- **FastAPI** - Modern Python web framework
- **React & Redux Toolkit** - Frontend state management
- **Tailwind CSS** - Utility-first styling

---

**Built with ❤️ for the Life Sciences Industry**

For questions or support, open an issue on GitHub.
