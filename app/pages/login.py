"""
Login Page

Professional authentication interface for AuditGuard Enterprise Security Platform.
"""

import streamlit as st
from app.utils.session import login, init_session_state
from app.utils.auth import authenticate


def render_login_page():
    """Render redesigned professional login page"""
    
    # Login-specific styling - full viewport centering
    st.markdown("""
        <style>
        /* Full-width layout - no sidebar space */
        .main .block-container {
            padding: 0 !important;
            max-width: 100% !important;
            margin-left: 0 !important;
        }
        
        /* Center content in full viewport */
        .stApp {
            background: linear-gradient(135deg, #EFF6FF 0%, #F9FAFB 100%);
        }
        
        /* Remove any left margin from main content */
        section[data-testid="stAppViewContainer"] > div:first-child {
            padding-left: 0 !important;
        }
        
        /* Login form styling */
        .stTextInput > div > div > input {
            border-radius: 10px;
            border: 1.5px solid #E2E8F0;
            padding: 0.875rem 1rem;
            font-size: 0.9375rem;
            transition: all 0.2s ease;
            background: white;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #3285D1;
            box-shadow: 0 0 0 3px rgba(50, 133, 209, 0.1);
        }
        
        .stTextInput > label {
            font-size: 0.875rem;
            font-weight: 600;
            color: #1A202C;
            margin-bottom: 0.5rem;
        }
        
        /* Sign In button styling */
        .stButton > button,
        button[kind="formSubmit"] {
            background: linear-gradient(135deg, #142B49 0%, #203F65 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.9375rem 2rem !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            width: 100% !important;
            height: 48px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 12px rgba(20, 43, 73, 0.3) !important;
            margin-top: 1.5rem !important;
        }
        
        .stButton > button:hover,
        button[kind="formSubmit"]:hover {
            background: linear-gradient(135deg, #203F65 0%, #3285D1 100%) !important;
            box-shadow: 0 6px 20px rgba(50, 133, 209, 0.4) !important;
            transform: translateY(-2px) !important;
        }
        
        .stButton > button:active,
        button[kind="formSubmit"]:active {
            transform: translateY(0) !important;
        }
        
        /* Expander styling */
        .streamlit-expanderHeader {
            background: white;
            border-radius: 10px;
            border: 1px solid #E2E8F0;
            padding: 0.875rem 1rem;
            font-weight: 600;
            color: #1A202C;
        }
        
        .streamlit-expanderHeader:hover {
            background: #F7FAFC;
            border-color: #CBD5E0;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Add top spacing
    st.markdown('<div style="padding-top: 3rem;"></div>', unsafe_allow_html=True)
    
    # Create centered column using more balanced proportions
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        # Branding section
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2.5rem;">
            <div style="
                display: inline-block;
                background: linear-gradient(135deg, #3285D1 0%, #2563EB 100%);
                padding: 1.5rem;
                border-radius: 20px;
                box-shadow: 0 10px 40px rgba(50, 133, 209, 0.3);
                margin-bottom: 1.5rem;
            ">
                <div style="font-size: 3.5rem; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">🛡️</div>
            </div>
            <h1 style="
                font-size: 2.5rem;
                font-weight: 700;
                color: #142B49;
                margin: 0 0 0.5rem 0;
                letter-spacing: -0.5px;
            ">AuditGuard</h1>
            <p style="
                font-size: 1.125rem;
                color: #4A5568;
                margin: 0;
                font-weight: 500;
            ">Enterprise Security Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Login card container with all content
        st.markdown("""
        <div style="
            background: white;
            border-radius: 20px;
            padding: 2.5rem 2rem;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.08);
            border: 1px solid #E2E8F0;
            margin-bottom: 1.5rem;
        ">
            <div style="text-align: center; margin-bottom: 2rem;">
                <h2 style="
                    font-size: 1.75rem;
                    font-weight: 600;
                    color: #1A202C;
                    margin: 0 0 0.5rem 0;
                ">Welcome Back</h2>
                <p style="
                    font-size: 0.9375rem;
                    color: #718096;
                    margin: 0;
                ">Sign in to access your security dashboard</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Login form (outside the HTML card, Streamlit will render it in a container)
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input(
                "Username",
                placeholder="Enter your username",
                key="login_username"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )
            
            # Sign In button
            login_button = st.form_submit_button(
                "Sign In",
                use_container_width=True
            )
            
            if login_button:
                if username and password:
                    # Strip whitespace from credentials
                    username = username.strip()
                    password = password.strip()
                    
                    user = authenticate(username, password)
                    if user:
                        login(user)
                        st.success("✅ Authentication successful! Redirecting...")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        # Demo accounts section - Using native Streamlit components
        st.markdown("<div style='margin-top: 1.5rem;'>", unsafe_allow_html=True)
        
        with st.expander("📋 Demo Accounts", expanded=False):
            st.markdown("**Available test credentials:**")
            st.markdown("")
            
            # Administrator
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
                padding: 1rem;
                border-radius: 10px;
                margin-bottom: 0.75rem;
                border-left: 4px solid #3285D1;
            '>
                <div style='display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;'>
                    <span style='font-size: 1.5rem;'>👨‍💼</span>
                    <strong style='color: #142B49; font-size: 1rem;'>Administrator</strong>
                </div>
                <code style='
                    background: white;
                    padding: 0.5rem 0.75rem;
                    border-radius: 6px;
                    display: block;
                    font-size: 0.875rem;
                    color: #1A202C;
                    border: 1px solid #CBD5E0;
                '>admin / admin123</code>
            </div>
            """, unsafe_allow_html=True)
            
            # Security Analyst  
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
                padding: 1rem;
                border-radius: 10px;
                margin-bottom: 0.75rem;
                border-left: 4px solid #10B981;
            '>
                <div style='display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;'>
                    <span style='font-size: 1.5rem;'>🔍</span>
                    <strong style='color: #142B49; font-size: 1rem;'>Security Analyst</strong>
                </div>
                <code style='
                    background: white;
                    padding: 0.5rem 0.75rem;
                    border-radius: 6px;
                    display: block;
                    font-size: 0.875rem;
                    color: #1A202C;
                    border: 1px solid #CBD5E0;
                '>analyst / analyst123</code>
            </div>
            """, unsafe_allow_html=True)
            
            # Viewer
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #F3F4F6 0%, #E5E7EB 100%);
                padding: 1rem;
                border-radius: 10px;
                border-left: 4px solid #6B7280;
            '>
                <div style='display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;'>
                    <span style='font-size: 1.5rem;'>👁️</span>
                    <strong style='color: #142B49; font-size: 1rem;'>Viewer</strong>
                </div>
                <code style='
                    background: white;
                    padding: 0.5rem 0.75rem;
                    border-radius: 6px;
                    display: block;
                    font-size: 0.875rem;
                    color: #1A202C;
                    border: 1px solid #CBD5E0;
                '>viewer / viewer123</code>
            </div>
            """, unsafe_allow_html=True)
        
        # Security warning
        st.markdown("""
        <div style='
            margin-top: 1.5rem;
            padding: 1rem 1.25rem;
            background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%);
            border-radius: 10px;
            border-left: 4px solid #EF4444;
        '>
            <div style='display: flex; align-items: start; gap: 0.75rem;'>
                <span style='font-size: 1.25rem; margin-top: 0.125rem;'>⚠️</span>
                <div>
                    <p style='
                        font-size: 0.875rem;
                        color: #991B1B;
                        margin: 0 0 0.25rem 0;
                        font-weight: 600;
                    '>Prototype Authentication</p>
                    <p style='
                        font-size: 0.8125rem;
                        color: #B91C1C;
                        margin: 0;
                    '>Demo environment only. Not for production use.</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div style='
            text-align: center;
            margin-top: 2rem;
            padding-top: 1.5rem;
            border-top: 1px solid #E2E8F0;
        '>
            <p style='
                font-size: 0.875rem;
                color: #718096;
                margin: 0;
            '>
                © 2026 AuditGuard. Enterprise Security Monitoring Platform.
            </p>
        </div>
        """, unsafe_allow_html=True)
