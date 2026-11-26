"""
Minimal Streamlit test to verify login functionality
"""

import streamlit as st
from app.utils.auth import authenticate

st.title("Login Test")

with st.form("test_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    submit = st.form_submit_button("Test Login")
    
    if submit:
        st.write(f"Form submitted!")
        st.write(f"Username received: '{username}' (length: {len(username)})")
        st.write(f"Password received: '{password}' (length: {len(password)})")
        
        # Test authentication
        user = authenticate(username, password)
        
        if user:
            st.success(f"✅ Authentication SUCCESS!")
            st.write(f"User: {user.username}")
            st.write(f"Role: {user.role.value}")
            st.write(f"Active: {user.is_active}")
        else:
            st.error(f"❌ Authentication FAILED")
            
            # Show what we tried
            from app.utils.auth import _hash_password, DEMO_USERS
            if username in DEMO_USERS:
                stored_user = DEMO_USERS[username]
                computed_hash = _hash_password(password)
                st.write(f"User exists: {username}")
                st.write(f"User active: {stored_user.is_active}")
                st.write(f"Computed hash: {computed_hash}")
                st.write(f"Stored hash: {stored_user.password_hash}")
                st.write(f"Hash match: {computed_hash == stored_user.password_hash}")
            else:
                st.write(f"User '{username}' not found in DEMO_USERS")

st.markdown("---")
st.write("Test with: admin / admin123")
