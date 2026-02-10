import streamlit as st
import requests
from typing import Optional


API_BASE_URL = "http://localhost:8000"


def init_session_state():
    """Initialize session state variables"""
    if "user" not in st.session_state:
        st.session_state.user = None
    if "token" not in st.session_state:
        st.session_state.token = None


def login(email: str, password: str) -> Optional[dict]:
    """Login user"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            json={"email": email, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        return data
    except Exception as e:
        st.error(f"Login failed: {str(e)}")
        return None


def register(email: str, password: str, name: str = None) -> Optional[dict]:
    """Register new user"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/register",
            json={"email": email, "password": password, "name": name}
        )
        response.raise_for_status()
        data = response.json()
        return data
    except Exception as e:
        st.error(f"Registration failed: {str(e)}")
        return None


def logout():
    """Logout user"""
    st.session_state.user = None
    st.session_state.token = None
    st.rerun()


def require_auth():
    """Require authentication - redirect to login if not authenticated"""
    init_session_state()
    
    if not st.session_state.user:
        st.warning("Please login to continue")
        show_login_form()
        st.stop()
    
    return st.session_state.user


def show_login_form():
    """Show login/register form"""
    st.title("🔐 Welcome to MCP Platform")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login")
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields")
                else:
                    result = login(email, password)
                    if result:
                        st.session_state.token = result["access_token"]
                        st.session_state.user = result["user"]
                        st.success("Login successful!")
                        st.rerun()
    
    with tab2:
        st.subheader("Create Account")
        with st.form("register_form"):
            name = st.text_input("Name (optional)")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            password_confirm = st.text_input("Confirm Password", type="password")
            submitted = st.form_submit_button("Register")
            
            if submitted:
                if not email or not password:
                    st.error("Please fill in all required fields")
                elif password != password_confirm:
                    st.error("Passwords do not match")
                else:
                    result = register(email, password, name)
                    if result:
                        st.session_state.token = result["access_token"]
                        st.session_state.user = result["user"]
                        st.success("Registration successful!")
                        st.rerun()


def get_auth_header() -> dict:
    """Get authorization header"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}
