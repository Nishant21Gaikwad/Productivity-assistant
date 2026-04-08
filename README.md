# Multi-Agent Productivity Assistant

A multi-agent AI system built with **Google Agent Development Kit (ADK)** that helps users manage tasks, schedules, and notes by coordinating specialized sub-agents through MCP (Model Context Protocol).

## 🏗️ Architecture

```
User ↔ Streamlit UI ↔ FastAPI (SSE) ↔ Coordinator Agent
                                          ├── TaskManager → MCP task_server → SQLite
                                          ├── ScheduleManager → MCP schedule_server → SQLite  
                                          └── NotesManager → MCP notes_server → SQLite
```

## ✨ Features

- **Multi-Agent Coordination**: A root Coordinator agent delegates to 3 specialist sub-agents
- **Real-time SSE Streaming**: Watch agent delegation, tool calls, and results in real-time
- **MCP Tool Integration**: Each sub-agent connects to its own stdio MCP server
- **Task Management**: Create, list, update, prioritize, and complete tasks
- **Calendar Scheduling**: Schedule events with conflict detection
- **Notes & Knowledge**: Capture and search markdown notes with tags
- **Multi-step Workflows**: Handle compound requests across multiple domains

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Google Gemini API key

### Local Development

```bash
# 1. Clone and install
pip install -r requirements.txt

# 2. Set your API key
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# 3. Start the backend
python run.py

# 4. In a new terminal, start the frontend
streamlit run frontend/app.py
```

### Docker

```bash
# Build and run
docker compose up --build

# Open http://localhost:8080
```

### Cloud Run Deployment

```bash
# Build and push
gcloud builds submit --tag gcr.io/<PROJECT_ID>/productivity-assistant

# Deploy
gcloud run deploy productivity-assistant \
  --image gcr.io/<PROJECT_ID>/productivity-assistant \
  --port 8080 \
  --set-env-vars GOOGLE_API_KEY=<your-key> \
  --allow-unauthenticated \
  --region us-central1 \
  --memory 1Gi
```

## 📁 Project Structure

```
├── agents/              # ADK Agent definitions
│   ├── coordinator.py   # Root agent with sub_agents
│   ├── task_agent.py    # Task management sub-agent
│   ├── schedule_agent.py # Calendar sub-agent
│   └── notes_agent.py   # Notes sub-agent
├── mcp_servers/         # Local stdio MCP servers
│   ├── task_server.py
│   ├── schedule_server.py
│   └── notes_server.py
├── api/                 # FastAPI backend
│   ├── main.py          # SSE streaming + REST endpoints
│   └── schemas.py       # Pydantic models
├── db/                  # Database layer
│   ├── models.py        # SQLite schema
│   └── init_db.py       # Table initialization
├── frontend/            # Streamlit UI
│   └── app.py
├── Dockerfile           # Cloud Run deployment
├── supervisord.conf     # Multi-process management
└── docker-compose.yml   # Local Docker setup
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Agent Framework | Google ADK (Python) |
| LLM | Gemini 2.0 Flash |
| Tool Protocol | MCP (stdio transport) |
| Backend API | FastAPI + Uvicorn |
| Frontend | Streamlit |
| Database | SQLite (WAL mode) |
| Deployment | Docker + Google Cloud Run |

## 📝 License

MIT
