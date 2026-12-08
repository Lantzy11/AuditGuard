"""
Sidebar Navigation Component

Professional navigation with role-based menu items and active state indication.
"""

import streamlit as st
from app.utils.session import get_current_user, logout, is_authenticated
from app.utils.auth import Permission, has_permission


def render_sidebar():
    """Render professional sidebar navigation"""
    
    user = get_current_user()
    if user is None:
        # Should not happen - main.py ensures we're authenticated
        st.sidebar.error("⚠️ User not found in session")
        return
    
    current_page = st.session_state.get('page', 'Dashboard')
    
    with st.sidebar:
        # Branding
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0 1rem 0; border-bottom: 2px solid rgba(255,255,255,0.15); margin-bottom: 1.25rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));">🛡️</div>
            <h2 style="color: white; font-size: 1.5rem; font-weight: 700; margin: 0; letter-spacing: -0.5px;">AuditGuard</h2>
            <p style="color: rgba(255,255,255,0.75); font-size: 0.875rem; margin-top: 0.375rem; font-weight: 500;">Enterprise Security Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # User info badge
        st.markdown(f"""
        <div class="user-badge" style="background: rgba(255, 255, 255, 0.12); padding: 0.875rem 1rem; border-radius: 10px; margin-bottom: 1.25rem; border: 1px solid rgba(255, 255, 255, 0.15);">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
                <div style="width: 36px; height: 36px; border-radius: 50%; background: linear-gradient(135deg, #3285D1, #2563EB); display: flex; align-items: center; justify-content: center; font-size: 1.125rem;">👤</div>
                <div style="flex: 1;">
                    <div class="user-name" style="font-size: 0.9375rem; font-weight: 600; color: white; margin-bottom: 0.125rem; line-height: 1.2;">{user.full_name}</div>
                    <div class="user-role" style="font-size: 0.6875rem; color: rgba(255,255,255,0.7); text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">{user.role.value}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu
        st.markdown("<p style='color: rgba(255,255,255,0.5); font-size: 0.6875rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700; margin-bottom: 0.75rem; padding-left: 0.25rem;'>MAIN MENU</p>", unsafe_allow_html=True)
        
        # Navigation helper function for consistent styling
        def nav_button(label, icon, page_name, permission):
            if has_permission(user, permission):
                is_active = (current_page == page_name)
                button_style = ""
                if is_active:
                    button_style = "background: linear-gradient(135deg, #3285D1 0%, #2563EB 100%) !important; border-color: #3285D1 !important; box-shadow: 0 2px 8px rgba(50, 133, 209, 0.4); transform: translateX(4px);"
                
                # Inject active state styling
                if is_active:
                    st.markdown(f"""
                    <style>
                    [data-testid="stSidebar"] button[kind="secondary"]:has-text("{icon} {label}") {{
                        {button_style}
                    }}
                    div[data-testid="stSidebar"] .stButton:has(button:hover) button {{
                        background: var(--accent-blue) !important;
                    }}
                    </style>
                    """, unsafe_allow_html=True)
                
                # Render button without extra wrapper divs
                if st.button(f"{icon} {label}", key=f"nav_{page_name.lower().replace(' ', '_')}", use_container_width=True):
                    st.session_state.page = page_name
                    st.rerun()
        
        # Dashboard - all users
        nav_button("Dashboard", "📊", "Dashboard", Permission.VIEW_DASHBOARD)
        
        # Alert Management - all users
        nav_button("Alert Management", "🚨", "Alert Management", Permission.VIEW_ALERTS)
        
        # Audit Log Explorer - admin and analyst
        nav_button("Audit Log Explorer", "📂", "Audit Log Explorer", Permission.UPLOAD_AUDIT_LOGS)
        
        # Detection Configuration - admin and viewer
        nav_button("Detection Configuration", "⚙️", "Detection Configuration", Permission.VIEW_CONFIG)
        
        # User Management - admin only
        nav_button("User Management", "👥", "User Management", Permission.MANAGE_USERS)
        
        # Reports & Export - all users
        nav_button("Reports & Export", "📄", "Reports & Export", Permission.VIEW_REPORTS)
        
        # Logout
        st.markdown("<div style='margin-top: 1.5rem; padding-top: 1.25rem; border-top: 2px solid rgba(255,255,255,0.15);'>", unsafe_allow_html=True)
        if st.button("🚪 Logout", key="nav_logout", use_container_width=True):
            logout()
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div style='margin-top: 1.5rem; padding-top: 1.25rem; color: rgba(255,255,255,0.4); font-size: 0.6875rem; text-align: center;'>
            <p style='margin-bottom: 0.375rem; font-weight: 600;'>AuditGuard Platform</p>
            <p style='margin-bottom: 0.25rem;'>Version 1.0.0</p>
            <p style='font-size: 0.625rem; color: rgba(255,255,255,0.3);'>© 2026 All Rights Reserved</p>
        </div>
        """, unsafe_allow_html=True)
