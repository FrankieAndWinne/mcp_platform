import streamlit as st
from app.components.auth import require_auth, logout

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# Require authentication
user = require_auth()

st.title("⚙️ Settings")
st.markdown("---")

# Logout button in sidebar
st.sidebar.button("Logout", on_click=logout, use_container_width=True)

# User info
st.subheader("Account Information")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Email:**")
    st.text(user.get("email", "N/A"))

with col2:
    st.markdown("**Name:**")
    st.text(user.get("name", "Not set"))

st.markdown("**User ID:**")
st.code(user.get("id", "N/A"), language=None)

st.markdown("---")

# Platform settings
st.subheader("Platform Settings")

st.markdown("**API Base URL:**")
st.code("http://localhost:8000", language=None)

st.markdown("**Frontend URL:**")
st.code("http://localhost:8501", language=None)

st.markdown("---")

# Documentation
st.subheader("📚 Documentation")

with st.expander("How to use your MCPs with Claude Desktop"):
    st.markdown("""
    ### Using Your MCPs with Claude Desktop
    
    1. **Locate your Claude Desktop configuration file:**
       - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
       - **Windows**: `%APPDATA%\\Claude\\claude_desktop_config.json`
    
    2. **Add your MCP endpoint:**
       ```json
       {
         "mcpServers": {
           "my-api": {
             "url": "http://localhost:8000/mcp/USER_ID/SLUG"
           }
         }
       }
       ```
    
    3. **Restart Claude Desktop**
    
    4. **Your MCP tools will be available** in Claude!
    
    You can find your specific endpoint URLs in the Dashboard or Manage MCPs page.
    """)

with st.expander("API Documentation"):
    st.markdown("""
    ### API Endpoints
    
    The platform provides the following API endpoints:
    
    - **Authentication:**
      - `POST /auth/register` - Register new user
      - `POST /auth/login` - Login user
      - `GET /auth/me` - Get current user info
    
    - **MCPs:**
      - `GET /mcps` - List all user MCPs
      - `POST /mcps` - Create new MCP
      - `GET /mcps/{id}` - Get specific MCP
      - `PUT /mcps/{id}` - Update MCP
      - `DELETE /mcps/{id}` - Delete MCP
    
    - **Credentials:**
      - `POST /mcps/{id}/credentials` - Add credential
      - `GET /mcps/{id}/credentials` - List credentials
      - `DELETE /mcps/{id}/credentials/{cred_id}` - Delete credential
    
    - **Generation:**
      - `POST /generate/mcp` - Generate MCP from description
    
    - **Templates:**
      - `GET /templates` - List available templates
      - `GET /templates/{id}` - Get specific template
    
    - **MCP Runtime:**
      - `POST /mcp/{user_id}/{slug}` - MCP protocol endpoint
      - `GET /mcp/{user_id}/{slug}/info` - Get MCP info
    
    Full API documentation is available at: http://localhost:8000/docs
    """)

st.markdown("---")

# About
st.subheader("About MCP Platform")
st.markdown("""
**Version:** 1.0.0

**MCP Platform** is a low-code solution for creating and hosting Model Context Protocol (MCP) servers.

- 🤖 AI-assisted MCP generation
- 📦 Pre-built templates for popular APIs
- 🛠️ Fully customizable tool definitions
- ☁️ Instant hosting and deployment
- 🔒 Secure credential management

Made with ❤️ using FastAPI and Streamlit
""")

st.markdown("---")

# Support
st.subheader("Need Help?")
st.markdown("""
- Check the [Documentation](https://docs.example.com) (coming soon)
- Report issues on [GitHub](https://github.com/example/mcp-platform) (coming soon)
- Join our [Discord Community](https://discord.gg/example) (coming soon)
""")
