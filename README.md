# MCP Platform - Low-Code MCP Builder

A central platform that allows users to create, configure, and host Model Context Protocol (MCP) servers through a hybrid low-code interface.

## Features

- **Hybrid MCP Creation**: Natural language + form-based + templates
- **Pre-built Templates**: GitHub, Slack, OpenWeather, and more
- **AI-Assisted Generation**: Describe what you need, AI generates the MCP
- **Fully Custom Tools**: Define any REST API manually
- **Dynamic Hosting**: Each MCP gets a unique endpoint
- **Secure**: Encrypted credentials, user authentication

## Quick Start

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run the Backend

```bash
cd backend
python main.py
```

### 4. Run the Frontend (in another terminal)

```bash
streamlit run app/main.py
```

### 5. Access the Platform

- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Project Structure

```
mcp_platform/
├── app/                    # Streamlit frontend
├── backend/                # FastAPI backend
├── templates/              # Pre-built API templates
├── data/                   # SQLite database
└── requirements.txt
```

## Usage

1. Sign up / Login
2. Create a new MCP using templates, AI, or manual definition
3. Configure authentication for your target API
4. Deploy and get your MCP endpoint
5. Add the endpoint to Claude Desktop's MCP config
6. Start using your custom MCP with Claude!

## License

MIT
