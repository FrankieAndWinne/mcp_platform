# MCP Platform Setup Guide

## Prerequisites

- Python 3.9 or higher
- pip (Python package installer)

## Installation Steps

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

1. Copy `.env.example` to `.env` (already done)
2. Edit `.env` and add your `ANTHROPIC_API_KEY` if you want to use AI generation
   - Get your key from: https://console.anthropic.com/

```env
ANTHROPIC_API_KEY=your_key_here
```

### 5. Run the Platform

**Option 1: Using the startup scripts (Windows)**

Open two terminals:

Terminal 1 - Backend:
```bash
start_backend.bat
```

Terminal 2 - Frontend:
```bash
start_frontend.bat
```

**Option 2: Using the startup scripts (macOS/Linux)**

First, make scripts executable:
```bash
chmod +x start_backend.sh start_frontend.sh
```

Then open two terminals:

Terminal 1 - Backend:
```bash
./start_backend.sh
```

Terminal 2 - Frontend:
```bash
./start_frontend.sh
```

**Option 3: Manual**

Terminal 1 - Backend:
```bash
cd backend
python main.py
```

Terminal 2 - Frontend:
```bash
streamlit run app/main.py
```

### 6. Access the Platform

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## First Steps

1. **Register an Account**
   - Open http://localhost:8501
   - Click "Register" tab
   - Create your account

2. **Create Your First MCP**
   - Choose one of three methods:
     - 🤖 AI-Assisted: Describe what you want in natural language
     - 📦 Template: Use pre-built templates (GitHub, Slack, etc.)
     - 🛠️ Custom: Define everything manually

3. **Add Credentials**
   - Go to "Manage MCPs"
   - Select your MCP
   - Go to "Credentials" tab
   - Add your API keys or tokens

4. **Activate Your MCP**
   - In the dashboard, change status to "Active"
   - Copy your MCP endpoint URL

5. **Use with Claude Desktop**
   - Add the endpoint to your Claude Desktop config
   - See the Settings page for detailed instructions

## Troubleshooting

### Backend won't start
- Make sure port 8000 is not in use
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify your Python version: `python --version` (should be 3.9+)

### Frontend won't start
- Make sure port 8501 is not in use
- Try: `streamlit run app/main.py --server.port 8502` to use a different port

### Database errors
- Delete `data/mcp_platform.db` and restart the backend to recreate the database

### AI generation not working
- Make sure you've added your `ANTHROPIC_API_KEY` to `.env`
- Restart the backend after changing `.env`

## Development

### Project Structure

```
mcp_platform/
├── app/                    # Streamlit frontend
│   ├── main.py            # Main entry point
│   ├── pages/             # Multi-page app pages
│   └── components/        # Reusable components
├── backend/               # FastAPI backend
│   ├── main.py           # API entry point
│   ├── api/              # API routes
│   ├── models/           # Pydantic models
│   ├── db/               # Database layer
│   ├── services/         # Business logic
│   └── core/             # Core utilities
├── templates/            # Pre-built API templates
├── data/                 # SQLite database
└── requirements.txt      # Python dependencies
```

### Adding New Templates

Edit `templates/__init__.py` and add your template function following the pattern of existing templates.

### Extending the API

Add new routes in `backend/api/` and include them in `backend/main.py`.

## Production Deployment

For production deployment:

1. Change `SECRET_KEY` and `ENCRYPTION_KEY` in `.env` to secure random values
2. Use PostgreSQL instead of SQLite (update `DATABASE_URL`)
3. Set specific CORS origins in `backend/main.py`
4. Use a production WSGI server (gunicorn) instead of uvicorn
5. Set up HTTPS/SSL certificates
6. Configure proper logging and monitoring
7. Set up backups for the database

## Support

For issues, questions, or contributions, please refer to the README.md or contact the development team.
