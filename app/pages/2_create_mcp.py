import streamlit as st
import requests
from app.components.auth import require_auth, get_auth_header, logout
import json

st.set_page_config(page_title="Create MCP", page_icon="➕", layout="wide")

# Require authentication
user = require_auth()

API_BASE_URL = "http://localhost:8000"

st.title("➕ Create New MCP")
st.markdown("---")

# Logout button in sidebar
st.sidebar.button("Logout", on_click=logout, use_container_width=True)

# Initialize session state
if "mcp_definition" not in st.session_state:
    st.session_state.mcp_definition = None
if "creation_method" not in st.session_state:
    st.session_state.creation_method = None

# Step 1: Choose creation method
st.subheader("Step 1: Choose Creation Method")

method = st.radio(
    "How would you like to create your MCP?",
    ["🤖 AI-Assisted (Natural Language)", "📦 Use a Template", "🛠️ Custom (Manual)"],
    index=0 if not st.session_state.creation_method else ["ai", "template", "custom"].index(st.session_state.creation_method)
)

st.markdown("---")

# AI-Assisted Generation
if "AI-Assisted" in method:
    st.session_state.creation_method = "ai"
    st.subheader("Step 2: Describe Your MCP")
    
    with st.form("ai_generation_form"):
        description = st.text_area(
            "Describe what you want to connect to:",
            placeholder="Example: I want to connect to the GitHub API to list repositories, create issues, and get pull request details",
            height=150
        )
        
        api_docs_url = st.text_input(
            "API Documentation URL (optional)",
            placeholder="https://docs.example.com/api"
        )
        
        generate_button = st.form_submit_button("🪄 Generate MCP", use_container_width=True)
        
        if generate_button:
            if not description:
                st.error("Please provide a description")
            else:
                with st.spinner("Generating MCP definition..."):
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/generate/mcp",
                            json={
                                "description": description,
                                "api_docs_url": api_docs_url if api_docs_url else None
                            }
                        )
                        response.raise_for_status()
                        st.session_state.mcp_definition = response.json()
                        st.success("MCP definition generated! Review and edit below.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to generate MCP: {e}")

# Template-based Creation
elif "Template" in method:
    st.session_state.creation_method = "template"
    st.subheader("Step 2: Select a Template")
    
    try:
        response = requests.get(f"{API_BASE_URL}/templates")
        response.raise_for_status()
        templates = response.json()["templates"]
        
        if templates:
            selected_template = st.selectbox(
                "Choose a template:",
                options=[t["name"] for t in templates],
                format_func=lambda x: f"{x} - {next(t['description'] for t in templates if t['name'] == x)}"
            )
            
            if selected_template:
                template_id = next(t["id"] for t in templates if t["name"] == selected_template)
                
                if st.button("Load Template", use_container_width=True):
                    try:
                        response = requests.get(f"{API_BASE_URL}/templates/{template_id}")
                        response.raise_for_status()
                        st.session_state.mcp_definition = response.json()
                        st.success("Template loaded! Review and edit below.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to load template: {e}")
        else:
            st.info("No templates available")
    
    except Exception as e:
        st.error(f"Failed to load templates: {e}")

# Custom Creation
else:
    st.session_state.creation_method = "custom"
    st.subheader("Step 2: Define Your MCP")
    
    if st.button("Start with Blank Template", use_container_width=True):
        st.session_state.mcp_definition = {
            "id": "",
            "name": "My Custom API",
            "description": "",
            "version": "1.0.0",
            "base_url": "https://api.example.com",
            "authentication": {
                "type": "api_key",
                "config": {}
            },
            "tools": [],
            "resources": []
        }
        st.rerun()

# Step 3: Edit MCP Definition
if st.session_state.mcp_definition:
    st.markdown("---")
    st.subheader("Step 3: Review and Edit")
    
    mcp_def = st.session_state.mcp_definition
    
    # Basic info
    col1, col2 = st.columns(2)
    
    with col1:
        mcp_name = st.text_input("MCP Name", value=mcp_def.get("name", ""))
        base_url = st.text_input("Base URL", value=mcp_def.get("base_url", ""))
    
    with col2:
        mcp_description = st.text_input("Description", value=mcp_def.get("description", ""))
        auth_type = st.selectbox(
            "Authentication Type",
            ["none", "api_key", "bearer", "oauth2"],
            index=["none", "api_key", "bearer", "oauth2"].index(mcp_def.get("authentication", {}).get("type", "none"))
        )
    
    # Tools editor
    st.markdown("---")
    st.markdown("### Tools")
    
    tools = mcp_def.get("tools", [])
    
    for i, tool in enumerate(tools):
        with st.expander(f"🔧 {tool.get('name', 'Tool')} - {tool.get('method', 'GET')} {tool.get('endpoint', '')}", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                tool["name"] = st.text_input("Tool Name", value=tool.get("name", ""), key=f"tool_name_{i}")
                tool["endpoint"] = st.text_input("Endpoint", value=tool.get("endpoint", ""), key=f"tool_endpoint_{i}")
            
            with col2:
                tool["description"] = st.text_input("Description", value=tool.get("description", ""), key=f"tool_desc_{i}")
                tool["method"] = st.selectbox(
                    "Method",
                    ["GET", "POST", "PUT", "DELETE", "PATCH"],
                    index=["GET", "POST", "PUT", "DELETE", "PATCH"].index(tool.get("method", "GET")),
                    key=f"tool_method_{i}"
                )
            
            st.markdown("**Parameters:**")
            params = tool.get("parameters", [])
            for j, param in enumerate(params):
                st.text(f"• {param['name']} ({param['type']}) - {param.get('description', '')}")
            
            if st.button(f"Remove Tool", key=f"remove_tool_{i}"):
                tools.pop(i)
                st.rerun()
    
    if st.button("➕ Add New Tool"):
        tools.append({
            "name": "new_tool",
            "description": "Tool description",
            "endpoint": "/api/endpoint",
            "method": "GET",
            "parameters": []
        })
        st.rerun()
    
    # JSON preview
    st.markdown("---")
    with st.expander("📄 View JSON Definition"):
        st.json(mcp_def)
    
    # Step 4: Save MCP
    st.markdown("---")
    st.subheader("Step 4: Save MCP")
    
    with st.form("save_mcp_form"):
        mcp_slug = st.text_input("Slug (URL-friendly identifier)", placeholder="my-api")
        
        col1, col2 = st.columns(2)
        
        with col1:
            save_draft = st.form_submit_button("💾 Save as Draft", use_container_width=True)
        
        with col2:
            save_active = st.form_submit_button("🚀 Save and Activate", use_container_width=True)
        
        if save_draft or save_active:
            # Update definition with form values
            mcp_def["name"] = mcp_name
            mcp_def["description"] = mcp_description
            mcp_def["base_url"] = base_url
            mcp_def["authentication"]["type"] = auth_type
            mcp_def["tools"] = tools
            
            try:
                response = requests.post(
                    f"{API_BASE_URL}/mcps",
                    headers=get_auth_header(),
                    json={
                        "name": mcp_name,
                        "description": mcp_description,
                        "slug": mcp_slug if mcp_slug else None,
                        "definition": mcp_def
                    },
                    params={"user_id": user["id"]}
                )
                response.raise_for_status()
                mcp_data = response.json()
                
                # Activate if requested
                if save_active:
                    response = requests.put(
                        f"{API_BASE_URL}/mcps/{mcp_data['id']}",
                        headers=get_auth_header(),
                        json={"status": "active"},
                        params={"user_id": user["id"]}
                    )
                    response.raise_for_status()
                
                st.success(f"MCP saved! {'Activated and ready to use.' if save_active else 'Saved as draft.'}")
                st.info(f"Endpoint: {mcp_data['endpoint']}")
                
                # Clear session state
                st.session_state.mcp_definition = None
                st.session_state.creation_method = None
                
                if st.button("Go to Dashboard"):
                    st.switch_page("pages/1_dashboard.py")
            
            except Exception as e:
                st.error(f"Failed to save MCP: {e}")
