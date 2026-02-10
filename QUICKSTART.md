# 🚀 Quick Start Guide

Get your MCP Platform running in 5 minutes!

## Step 1: Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

## Step 2: Configure (Optional)

If you want to use AI-assisted generation:
1. Get your API key from https://console.anthropic.com/
2. Create a `.env` file (copy from `.env.example`)
3. Add your key: `ANTHROPIC_API_KEY=your_key_here`

**Note:** The platform works without AI - you can still use templates or manual creation!

## Step 3: Start the Backend

```bash
cd backend
python main.py
```

You should see:
```
Database initialized
Platform running at: http://localhost:8000
INFO: Uvicorn running on http://0.0.0.0:8000
```

## Step 4: Start the Frontend (New Terminal)

```bash
streamlit run app/main.py
```

Your browser should open automatically to http://localhost:8501

## Step 5: Create Your First MCP

1. **Register an account** using the sidebar
2. **Create a new MCP:**
   - Try a template (easiest): Select "GitHub", "Slack", or "OpenWeather"
   - Or describe what you want in plain English
   - Or define everything manually
3. **Add credentials** (API keys) in the "Manage MCPs" section
4. **Activate** your MCP in the dashboard
5. **Copy the endpoint URL** - you can now use it with Claude Desktop!

## Using with Claude Desktop

Add your MCP endpoint to Claude's config file:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "my-api": {
      "url": "http://localhost:8000/mcp/YOUR_USER_ID/YOUR_SLUG"
    }
  }
}
```

Restart Claude Desktop and your MCP tools will be available!

## Troubleshooting

**Port already in use?**
- Backend: Edit `.env` and change `FASTAPI_PORT`
- Frontend: Run `streamlit run app/main.py --server.port 8502`

**Database issues?**
- Delete `data/mcp_platform.db` and restart the backend

**Need help?**
- Check `SETUP.md` for detailed instructions
- API docs: http://localhost:8000/docs

## What's Next?

- Explore pre-built templates (GitHub, Slack, OpenWeather)
- Try AI generation with your own API descriptions
- Create custom MCPs for any REST API
- Share your MCPs with the community!

Happy building! 🎉
