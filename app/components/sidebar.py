"""
Sidebar Navigation Component

Professional navigation with role-based menu items.
"""

import streamlit as st
from app.utils.session import get_current_user, logout, is_authenticated
from app.utils.auth import Permission, has_permission


def render_sidebar():
    """Render professional sidebar navigation"""
    
    if not is_authenticated():
        return
    
    user = get_current_user()
    
    with st.sidebar:
        # Branding
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0 1rem 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 1.5rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🛡️</div>
            <h2 style="color: white; font-size: 1.5rem; font-weight: 700; margin: 0;">AuditGuard</h2>
            <p style="color: rgba(255,255,255,0.7); font-size: 0.875rem; margin-top: 0.25rem;">Security Monitoring</p>
        </div>
        """, unsafe_allow_html=True)
        
        # User info badge
        st.markdown(f"""
        <div class="user-badge">
            <div class="user-name">👤 {user.full_name}</div>
            <div class="user-role">{user.role.value}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu
        st.markdown("<p style='color: rgba(255,255,255,0.6); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; margin-bottom: 0.75rem;'>Navigation</p>", unsafe_allow_html=True)
        
        # Dashboard - all users
        if has_permission(user, Permission.VIEW_DASHBOARD):
            if st.button("📊 Dashboard", key="nav_dashboard", use_container_width=True):
                st.session_state.page = 'Dashboard'
                st.rerun()
        
        # Alert Management - all users
        if has_permission(user, Permission.VIEW_ALERTS):
            if st.button("🚨 Alert Management", key="nav_alerts", use_container_width=True):
                st.session_state.page = 'Alert Management'
                st.rerun()
        
        # Audit Log Explorer - admin and analyst
        if has_permission(user, Permission.UPLOAD_AUDIT_LOGS):
            if st.button("📂 Audit Log Explorer", key="nav_audit", use_container_width=True):
                st.session_state.page = 'Audit Log Explorer'
                st.rerun()
        
        # Detection Configuration - admin and viewer
        if has_permission(user, Permission.VIEW_CONFIG):
            if st.button("⚙️ Detection Configuration", key="nav_config", use_container_width=True):
                st.session_state.page = 'Detection Configuration'
                st.rerun()
        
        # User Management - admin only
        if has_permission(user, Permission.MANAGE_USERS):
            if st.button("👥 User Management", key="nav_users", use_container_width=True):
                st.session_state.page = 'User Management'
                st.rerun()
        
        # Reports & Export - all users
        if has_permission(user, Permission.VIEW_REPORTS):
            if st.button("📄 Reports & Export", key="nav_reports", use_container_width=True):
                st.session_state.page = 'Reports & Export'
                st.rerun()
        
        # Logout
        st.markdown("<div style='margin-top: 2rem; padding-top: 1.5rem; border-top: 1px solid rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
        if st.button("🚪 Logout", key="nav_logout", use_container_width=True):
            logout()
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div style='margin-top: auto; padding-top: 2rem; color: rgba(255,255,255,0.4); font-size: 0.75rem; text-align: center;'>
            <p>Phase 4 Dashboard</p>
            <p>v1.0.0</p>
        </div>
        """, unsafe_allow_html=True)
