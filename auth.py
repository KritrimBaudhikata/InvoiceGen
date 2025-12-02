import streamlit as st
import hashlib
import json
import os
from pathlib import Path

class AuthManager:
    def __init__(self, auth_file=".auth.json"):
        self.auth_file = Path(auth_file)
        self._ensure_auth_file()
    
    def _ensure_auth_file(self):
        """Create auth file with default credentials if it doesn't exist"""
        if not self.auth_file.exists():
            default_credentials = {
                "username": "admin",
                "password_hash": self._hash_password("admin123")  # Default password
            }
            with open(self.auth_file, 'w') as f:
                json.dump(default_credentials, f)
    
    def _hash_password(self, password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _load_credentials(self):
        """Load credentials from file"""
        try:
            with open(self.auth_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None
    
    def _save_credentials(self, username, password_hash):
        """Save credentials to file"""
        credentials = {
            "username": username,
            "password_hash": password_hash
        }
        with open(self.auth_file, 'w') as f:
            json.dump(credentials, f)
    
    def verify_credentials(self, username, password):
        """Verify user credentials"""
        credentials = self._load_credentials()
        if not credentials:
            return False
        
        if credentials.get("username") == username:
            password_hash = self._hash_password(password)
            return credentials.get("password_hash") == password_hash
        
        return False
    
    def change_password(self, old_password, new_password):
        """Change user password"""
        credentials = self._load_credentials()
        if not credentials:
            return False, "No credentials found"
        
        # Verify old password
        old_password_hash = self._hash_password(old_password)
        if credentials.get("password_hash") != old_password_hash:
            return False, "Old password is incorrect"
        
        # Update password
        new_password_hash = self._hash_password(new_password)
        self._save_credentials(credentials["username"], new_password_hash)
        return True, "Password changed successfully"

def authenticate_user():
    """Display login form and handle authentication"""
    st.title("🔐 Login")
    
    auth_manager = AuthManager()
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            if auth_manager.verify_credentials(username, password):
                st.session_state.authenticated = True
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")
    
    # Password change option (for first-time setup)
    with st.expander("Change Default Password"):
        st.info("Default credentials: username='admin', password='admin123'")
        with st.form("change_password_form"):
            old_pass = st.text_input("Old Password", type="password")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")
            change_submit = st.form_submit_button("Change Password")
            
            if change_submit:
                if new_pass != confirm_pass:
                    st.error("New passwords do not match")
                elif len(new_pass) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    success, message = auth_manager.change_password(old_pass, new_pass)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

