import streamlit as st
import requests
from app.components.auth import require_auth, get_auth_header, logout
import pandas as pd

st.set_page_config(page_title="Dashboard", page_icon="📋", layout="wide")

# Require authentication
user = require_auth()

API_BASE_URL = "http://localhost:8000"

st.title("📋 Dashboard")
st.markdown("---")

# Logout button in sidebar
st.sidebar.button("Logout", on_click=logout, use_container_width=True)

# Fetch user's MCPs
try:
    response = requests.get(
        f"{API_BASE_URL}/mcps",
        headers=get_auth_header(),
        params={"user_id": user["id"]}
    )
    response.raise_for_status()
    mcps = response.json()
    
    # Show stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total MCPs", len(mcps))
    
    with col2:
        active_count = sum(1 for mcp in mcps if mcp["status"] == "active")
        st.metric("Active MCPs", active_count)
    
    with col3:
        total_usage = sum(mcp.get("usage_count", 0) for mcp in mcps)
        st.metric("Total Usage", total_usage)
    
    st.markdown("---")
    
    if mcps:
        st.subheader("Your MCPs")
        
        # Create dataframe
        df_data = []
        for mcp in mcps:
            df_data.append({
                "Name": mcp["name"],
                "Status": mcp["status"],
                "Tools": len(mcp["definition"].get("tools", [])),
                "Usage": mcp.get("usage_count", 0),
                "Created": mcp["created_at"][:10],
                "ID": mcp["id"]
            })
        
        df = pd.DataFrame(df_data)
        
        # Display table
        st.dataframe(
            df[["Name", "Status", "Tools", "Usage", "Created"]],
            use_container_width=True,
            hide_index=True
        )
        
        # Show MCP details
        st.markdown("---")
        st.subheader("MCP Details")
        
        selected_mcp = st.selectbox(
            "Select an MCP to view details",
            options=[mcp["name"] for mcp in mcps],
            index=0
        )
        
        if selected_mcp:
            mcp = next(m for m in mcps if m["name"] == selected_mcp)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Name:**")
                st.text(mcp["name"])
                
                st.markdown("**Status:**")
                status_color = {
                    "active": "🟢",
                    "draft": "🟡",
                    "paused": "🔴"
                }
                st.text(f"{status_color.get(mcp['status'], '⚪')} {mcp['status']}")
                
                st.markdown("**Endpoint:**")
                if mcp["endpoint"]:
                    st.code(mcp["endpoint"], language=None)
                else:
                    st.text("No endpoint (draft)")
            
            with col2:
                st.markdown("**Description:**")
                st.text(mcp.get("description", "No description"))
                
                st.markdown("**Tools:**")
                for tool in mcp["definition"].get("tools", []):
                    st.text(f"• {tool['name']}")
                
                st.markdown("**Base URL:**")
                st.text(mcp["definition"].get("base_url", "N/A"))
            
            # Quick actions
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("✏️ Edit", key=f"edit_{mcp['id']}", use_container_width=True):
                    st.session_state.edit_mcp_id = mcp["id"]
                    st.switch_page("pages/3_manage_mcp.py")
            
            with col2:
                if mcp["status"] == "active":
                    if st.button("⏸️ Pause", key=f"pause_{mcp['id']}", use_container_width=True):
                        # Pause MCP
                        try:
                            res = requests.put(
                                f"{API_BASE_URL}/mcps/{mcp['id']}",
                                headers=get_auth_header(),
                                json={"status": "paused"},
                                params={"user_id": user["id"]}
                            )
                            res.raise_for_status()
                            st.success("MCP paused")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to pause: {e}")
                else:
                    if st.button("▶️ Activate", key=f"activate_{mcp['id']}", use_container_width=True):
                        # Activate MCP
                        try:
                            res = requests.put(
                                f"{API_BASE_URL}/mcps/{mcp['id']}",
                                headers=get_auth_header(),
                                json={"status": "active"},
                                params={"user_id": user["id"]}
                            )
                            res.raise_for_status()
                            st.success("MCP activated")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to activate: {e}")
            
            with col3:
                if st.button("🗑️ Delete", key=f"delete_{mcp['id']}", use_container_width=True, type="primary"):
                    if st.session_state.get(f"confirm_delete_{mcp['id']}", False):
                        # Delete MCP
                        try:
                            res = requests.delete(
                                f"{API_BASE_URL}/mcps/{mcp['id']}",
                                headers=get_auth_header(),
                                params={"user_id": user["id"]}
                            )
                            res.raise_for_status()
                            st.success("MCP deleted")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to delete: {e}")
                    else:
                        st.session_state[f"confirm_delete_{mcp['id']}"] = True
                        st.warning("Click again to confirm deletion")
    
    else:
        st.info("You don't have any MCPs yet. Create one to get started!")
        if st.button("Create Your First MCP", use_container_width=True):
            st.switch_page("pages/2_create_mcp.py")

except Exception as e:
    st.error(f"Failed to load MCPs: {e}")
    st.info("Make sure the backend server is running at http://localhost:8000")
