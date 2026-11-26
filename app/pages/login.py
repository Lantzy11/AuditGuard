"""
Login Page

Professional authentication interface for AuditGuard.
"""

import streamlit as st
from app.utils.session import login, init_session_state
from app.utils.auth import authenticate


def render_login_page():
    """Render professional login page with no sidebar"""
    
    # Hide sidebar on login page
    st.markdown("""
        <style>
        [data-testid="stSidebar"] {
            display: none;
        }
        .main .block-container {
            padding-top: 0 !important;
            max-width: 100% !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Center login card
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        # Logo and branding
        st.markdown("""
        <div style="text-align: center; margin-top: 4rem; margin-bottom: 2rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🛡️</div>
            <h1 style="font-size: 2.5rem; font-weight: 700; color: #142B49; margin-bottom: 0.5rem;">AuditGuard</h1>
            <p style="font-size: 1.125rem; color: #4A5568; margin-bottom: 0;">Insider Threat Detection & Monitoring</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Login form card
        st.markdown("""
        <div style="background: white; border-radius: 16px; padding: 2.5rem; box-shadow: 0 10px 40px rgba(0,0,0,0.1); border: 1px solid #E2E8F0;">
        """, unsafe_allow_html=True)
        
        st.markdown("<h2 style='text-align: center; color: #1A202C; font-weight: 600; margin-bottom: 1.5rem;'>Sign In</h2>", unsafe_allow_html=True)
        
        # Login form
        with st.form("login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )
            
            # Login button
            login_button = st.form_submit_button(
                "Sign In",
                use_container_width=True,
                type="primary"
            )
            
            if login_button:
                if username and password:
                    # Strip whitespace from credentials
                    username = username.strip()
                    password = password.strip()
                    
                    user = authenticate(username, password)
                    if user:
                        login(user)
                        st.success("✅ Authentication successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Demo accounts - collapsible
        st.markdown("<div style='margin-top: 1.5rem;'>", unsafe_allow_html=True)
        with st.expander("📋 Demo Accounts", expanded=False):
            st.markdown("""
            <div style='font-size: 0.9375rem;'>
            <p style='color: #4A5568; margin-bottom: 1rem;'><strong>Available for testing:</strong></p>
            
            <div style='background: #F7FAFC; padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem; border-left: 3px solid #3285D1;'>
                <strong style='color: #142B49;'>Administrator</strong><br/>
                <code style='background: #E2E8F0; padding: 0.25rem 0.5rem; border-radius: 4px; margin-top: 0.25rem; display: inline-block;'>admin / admin123</code>
            </div>
            
            <div style='background: #F7FAFC; padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem; border-left: 3px solid #10B981;'>
                <strong style='color: #142B49;'>Security Analyst</strong><br/>
                <code style='background: #E2E8F0; padding: 0.25rem 0.5rem; border-radius: 4px; margin-top: 0.25rem; display: inline-block;'>analyst / analyst123</code>
            </div>
            
            <div style='background: #F7FAFC; padding: 1rem; border-radius: 8px; border-left: 3px solid #718096;'>
                <strong style='color: #142B49;'>Viewer</strong><br/>
                <code style='background: #E2E8F0; padding: 0.25rem 0.5rem; border-radius: 4px; margin-top: 0.25rem; display: inline-block;'>viewer / viewer123</code>
            </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Security warning - compact
        st.markdown("""
        <div style='margin-top: 1.5rem; padding: 1rem; background: #FEF2F2; border-radius: 8px; border-left: 3px solid #EF4444;'>
            <p style='font-size: 0.875rem; color: #991B1B; margin: 0;'>
                <strong>⚠️ Prototype Authentication</strong><br/>
                Demo-only security. Not for production use.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div style='text-align: center; margin-top: 2rem; padding-top: 1.5rem; border-top: 1px solid #E2E8F0;'>
            <p style='font-size: 0.875rem; color: #718096;'>
                Enterprise Security Monitoring Platform
            </p>
        </div>
        """, unsafe_allow_html=True)
