import streamlit as st
from app.components.auth import init_session_state, require_auth, logout

# Page config
st.set_page_config(
    page_title="MCP Platform",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
init_session_state()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-box {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Main page
st.markdown('<h1 class="main-header">🔧 MCP Platform</h1>', unsafe_allow_html=True)
st.markdown("### Low-Code Platform for Building MCP Servers")

# Check if user is logged in
if st.session_state.user:
    st.success(f"Welcome back, {st.session_state.user.get('name') or st.session_state.user.get('email')}!")
    
    # Show quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("#### 📋 Dashboard")
        st.markdown("View and manage your MCPs")
        if st.button("Go to Dashboard", use_container_width=True):
            st.switch_page("pages/1_dashboard.py")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("#### ➕ Create MCP")
        st.markdown("Build a new MCP server")
        if st.button("Create New MCP", use_container_width=True):
            st.switch_page("pages/2_create_mcp.py")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("#### ⚙️ Settings")
        st.markdown("Manage your account")
        if st.button("Go to Settings", use_container_width=True):
            st.switch_page("pages/4_settings.py")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Logout button
    st.sidebar.button("Logout", on_click=logout, use_container_width=True)

else:
    # Show features for non-authenticated users
    st.markdown("""
    ## What is MCP Platform?
    
    MCP Platform is a low-code solution for creating and hosting Model Context Protocol (MCP) servers.
    Connect your AI assistants to any REST API with ease!
    
    ### ✨ Features
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🤖 AI-Assisted Generation**
        - Describe what you need in plain English
        - AI generates the MCP configuration
        - Refine with an easy-to-use editor
        
        **📦 Pre-built Templates**
        - GitHub, Slack, OpenWeather, and more
        - Just add your API credentials
        - Deploy in seconds
        """)
    
    with col2:
        st.markdown("""
        **🛠️ Fully Customizable**
        - Define any REST API manually
        - Complete control over tools and parameters
        - Support for multiple auth methods
        
        **☁️ Instant Hosting**
        - Get a unique endpoint for each MCP
        - Use with Claude Desktop or any MCP client
        - Track usage and analytics
        """)
    
    st.markdown("---")
    st.info("👈 Please login or register using the sidebar to get started!")

# Sidebar
with st.sidebar:
    st.markdown("## Navigation")
    st.markdown("---")
    
    if st.session_state.user:
        st.markdown(f"**Logged in as:**")
        st.markdown(f"`{st.session_state.user.get('email')}`")
        st.markdown("---")
        st.page_link("pages/1_dashboard.py", label="📋 Dashboard")
        st.page_link("pages/2_create_mcp.py", label="➕ Create MCP")
        st.page_link("pages/3_manage_mcp.py", label="✏️ Manage MCPs")
        st.page_link("pages/4_settings.py", label="⚙️ Settings")
    else:
        from app.components.auth import show_login_form
        show_login_form()
