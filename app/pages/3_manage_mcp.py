import streamlit as st
import requests
from app.components.auth import require_auth, get_auth_header, logout
import json

st.set_page_config(page_title="Manage MCP", page_icon="✏️", layout="wide")

# Require authentication
user = require_auth()

API_BASE_URL = "http://localhost:8000"

st.title("✏️ Manage MCPs")
st.markdown("---")

# Logout button in sidebar
st.sidebar.button("Logout", on_click=logout, use_container_width=True)

# Get MCPs
try:
    response = requests.get(
        f"{API_BASE_URL}/mcps",
        headers=get_auth_header(),
        params={"user_id": user["id"]}
    )
    response.raise_for_status()
    mcps = response.json()
    
    if not mcps:
        st.info("You don't have any MCPs yet.")
        if st.button("Create Your First MCP"):
            st.switch_page("pages/2_create_mcp.py")
        st.stop()
    
    # Select MCP to manage
    selected_mcp_name = st.selectbox(
        "Select an MCP to manage",
        options=[mcp["name"] for mcp in mcps]
    )
    
    selected_mcp = next(m for m in mcps if m["name"] == selected_mcp_name)
    
    st.markdown("---")
    
    # Tabs for different management options
    tab1, tab2, tab3 = st.tabs(["📝 Edit Definition", "🔑 Credentials", "📊 Usage & Settings"])
    
    with tab1:
        st.subheader("Edit MCP Definition")
        
        mcp_def = selected_mcp["definition"]
        
        # Basic info
        col1, col2 = st.columns(2)
        
        with col1:
            new_name = st.text_input("MCP Name", value=selected_mcp["name"])
            base_url = st.text_input("Base URL", value=mcp_def.get("base_url", ""))
        
        with col2:
            new_description = st.text_input("Description", value=selected_mcp.get("description", ""))
            auth_type = st.selectbox(
                "Authentication Type",
                ["none", "api_key", "bearer", "oauth2"],
                index=["none", "api_key", "bearer", "oauth2"].index(mcp_def.get("authentication", {}).get("type", "none"))
            )
        
        # Status
        st.markdown("---")
        status = st.select_slider(
            "Status",
            options=["draft", "active", "paused"],
            value=selected_mcp["status"]
        )
        
        # Tools
        st.markdown("---")
        st.markdown("### Tools")
        
        tools = mcp_def.get("tools", [])
        
        for i, tool in enumerate(tools):
            with st.expander(f"🔧 {tool.get('name', 'Tool')}", expanded=False):
                st.text(f"Endpoint: {tool.get('method', 'GET')} {tool.get('endpoint', '')}")
                st.text(f"Description: {tool.get('description', '')}")
                st.text(f"Parameters: {len(tool.get('parameters', []))}")
        
        # Save changes
        if st.button("💾 Save Changes", use_container_width=True, type="primary"):
            try:
                # Update definition
                mcp_def["name"] = new_name
                mcp_def["description"] = new_description
                mcp_def["base_url"] = base_url
                mcp_def["authentication"]["type"] = auth_type
                
                response = requests.put(
                    f"{API_BASE_URL}/mcps/{selected_mcp['id']}",
                    headers=get_auth_header(),
                    json={
                        "name": new_name,
                        "description": new_description,
                        "definition": mcp_def,
                        "status": status
                    },
                    params={"user_id": user["id"]}
                )
                response.raise_for_status()
                st.success("Changes saved successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to save changes: {e}")
    
    with tab2:
        st.subheader("API Credentials")
        
        # List existing credentials
        try:
            response = requests.get(
                f"{API_BASE_URL}/mcps/{selected_mcp['id']}/credentials",
                headers=get_auth_header(),
                params={"user_id": user["id"]}
            )
            response.raise_for_status()
            credentials = response.json()
            
            if credentials:
                st.markdown("**Existing Credentials:**")
                for cred in credentials:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.text(f"🔑 {cred['name']}")
                    with col2:
                        if st.button("Delete", key=f"delete_cred_{cred['id']}", type="primary"):
                            try:
                                res = requests.delete(
                                    f"{API_BASE_URL}/mcps/{selected_mcp['id']}/credentials/{cred['id']}",
                                    headers=get_auth_header(),
                                    params={"user_id": user["id"]}
                                )
                                res.raise_for_status()
                                st.success("Credential deleted")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to delete: {e}")
            else:
                st.info("No credentials configured")
            
            # Add new credential
            st.markdown("---")
            st.markdown("**Add New Credential:**")
            
            with st.form("add_credential_form"):
                cred_name = st.text_input(
                    "Credential Name",
                    placeholder="api_key, token, etc."
                )
                cred_value = st.text_input(
                    "Credential Value",
                    type="password",
                    placeholder="Your API key or token"
                )
                
                if st.form_submit_button("Add Credential", use_container_width=True):
                    if not cred_name or not cred_value:
                        st.error("Please fill in all fields")
                    else:
                        try:
                            response = requests.post(
                                f"{API_BASE_URL}/mcps/{selected_mcp['id']}/credentials",
                                headers=get_auth_header(),
                                json={
                                    "name": cred_name,
                                    "value": cred_value
                                },
                                params={"user_id": user["id"]}
                            )
                            response.raise_for_status()
                            st.success("Credential added successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to add credential: {e}")
        
        except Exception as e:
            st.error(f"Failed to load credentials: {e}")
    
    with tab3:
        st.subheader("Usage Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Calls", selected_mcp.get("usage_count", 0))
        
        with col2:
            st.metric("Status", selected_mcp["status"].upper())
        
        with col3:
            st.metric("Tools", len(selected_mcp["definition"].get("tools", [])))
        
        st.markdown("---")
        st.subheader("MCP Endpoint")
        
        if selected_mcp["endpoint"]:
            st.code(selected_mcp["endpoint"], language=None)
            
            st.markdown("**Connection Instructions:**")
            st.markdown("""
            To use this MCP with Claude Desktop, add the following to your MCP configuration:
            
            ```json
            {
              "mcpServers": {
                "%s": {
                  "url": "%s"
                }
              }
            }
            ```
            """ % (selected_mcp["slug"], selected_mcp["endpoint"]))
        else:
            st.info("No endpoint available. Activate the MCP to get an endpoint.")
        
        st.markdown("---")
        st.subheader("Danger Zone")
        
        if st.button("🗑️ Delete This MCP", type="primary", use_container_width=True):
            if st.session_state.get("confirm_delete_manage", False):
                try:
                    response = requests.delete(
                        f"{API_BASE_URL}/mcps/{selected_mcp['id']}",
                        headers=get_auth_header(),
                        params={"user_id": user["id"]}
                    )
                    response.raise_for_status()
                    st.success("MCP deleted successfully!")
                    st.session_state.confirm_delete_manage = False
                    st.switch_page("pages/1_dashboard.py")
                except Exception as e:
                    st.error(f"Failed to delete MCP: {e}")
            else:
                st.session_state.confirm_delete_manage = True
                st.warning("⚠️ Click again to confirm deletion. This action cannot be undone!")

except Exception as e:
    st.error(f"Failed to load MCPs: {e}")
