"""
User Management Page

Manage demo user accounts (prototype only).
"""

import streamlit as st
import pandas as pd
from app.utils.session import get_current_user
from app.utils.auth import (
    Permission, has_permission, Role,
    get_all_users, add_user, update_user_role, delete_user,
    deactivate_user, activate_user
)
from app.utils.styling import render_page_header


def render_user_management():
    """Render user management page"""
    
    render_page_header(
        "User Management",
        "Manage user accounts, roles, and permissions"
    )
    
    user = get_current_user()
    can_manage = has_permission(user, Permission.MANAGE_USERS)
    
    if not can_manage:
        st.warning("🔒 You do not have permission to manage users. This page is restricted to administrators.")
        return
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.warning("""
    **⚠️ PROTOTYPE USER MANAGEMENT**
    
    This is a demonstration-only user management system with the following limitations:
    - Users stored in memory only (not persisted)
    - Plain-text passwords (never use in production)
    - No password reset capability
    - No email verification
    - No audit logging
    
    **Production requirements:**
    - Database-backed user storage
    - Secure password hashing (bcrypt/argon2)
    - Email verification
    - Password reset workflow
    - Role-based access control with granular permissions
    - Audit logging of all user management actions
    - Integration with enterprise directory (LDAP/AD/SSO)
    """)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Tabs for different sections
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["👥 User List", "➕ Add User"])
    
    with tab1:
        render_user_list()
    
    with tab2:
        render_add_user()
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_user_list():
    """Render list of existing users"""
    
    st.markdown("### Current Users")
    
    users = get_all_users()
    
    # Create display DataFrame
    display_data = []
    for user in users:
        display_data.append({
            'Username': user.username,
            'Full Name': user.full_name,
            'Email': user.email,
            'Role': user.role.value,
            'Status': '✅ Active' if user.is_active else '❌ Inactive',
            'System Account': 'Yes' if user.username in ['admin', 'analyst', 'viewer'] else 'No'
        })
    
    df = pd.DataFrame(display_data)
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Edit user section
    st.markdown("### Modify User")
    
    col1, col2 = st.columns(2)
    
    with col1:
        usernames = [u.username for u in users]
        selected_username = st.selectbox(
            "Select User",
            options=usernames,
            key="edit_user_select"
        )
        
        # Get selected user
        selected_user = next((u for u in users if u.username == selected_username), None)
    
    with col2:
        new_role = st.selectbox(
            "New Role",
            options=[Role.ADMINISTRATOR, Role.ANALYST, Role.VIEWER],
            format_func=lambda r: r.value,
            key="edit_user_role"
        )
    
    col_a, col_b = st.columns([1, 3])
    
    with col_a:
        if st.button("Update Role", type="primary", use_container_width=True):
            if update_user_role(selected_username, new_role):
                st.success(f"✅ Updated {selected_username} role to {new_role.value}")
                st.rerun()
            else:
                st.error("Failed to update user role")
    
    st.markdown("---")
    
    # Deactivate/Activate user section
    st.markdown("### Account Status")
    
    if selected_user:
        if selected_user.is_active:
            st.info(f"**{selected_username}** is currently **active**.")
            col_d, col_e = st.columns([1, 3])
            with col_d:
                if st.button("🚫 Deactivate Account", use_container_width=True):
                    from app.utils.auth import deactivate_user
                    if deactivate_user(selected_username):
                        st.success(f"User {selected_username} deactivated")
                        st.rerun()
                    else:
                        st.error("Cannot deactivate the last active administrator")
        else:
            st.warning(f"**{selected_username}** is currently **inactive**.")
            col_d, col_e = st.columns([1, 3])
            with col_d:
                if st.button("✅ Activate Account", use_container_width=True, type="primary"):
                    from app.utils.auth import activate_user
                    if activate_user(selected_username):
                        st.success(f"User {selected_username} activated")
                        st.rerun()
                    else:
                        st.error("Failed to activate user")
    
    # Delete user section (non-system accounts only)
    if selected_username not in ['admin', 'analyst', 'viewer']:
        st.markdown("---")
        st.markdown("### Delete User")
        st.warning(f"⚠️ Permanently delete user **{selected_username}**?")
        
        col_x, col_y = st.columns([1, 3])
        with col_x:
            if st.button("🗑️ Delete User", use_container_width=True):
                if delete_user(selected_username):
                    st.success(f"User {selected_username} deleted")
                    st.rerun()
                else:
                    st.error("Cannot delete system account")


def render_add_user():
    """Render add user form"""
    
    st.markdown("### Add New User")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            new_username = st.text_input(
                "Username",
                key="new_username",
                help="Unique username (lowercase, no spaces)"
            )
            
            new_password = st.text_input(
                "Password",
                type="password",
                key="new_password",
                help="Demo password (plain text)"
            )
            
            new_role = st.selectbox(
                "Role",
                options=[Role.ADMINISTRATOR, Role.ANALYST, Role.VIEWER],
                format_func=lambda r: r.value,
                index=1,  # Default to Analyst
                key="new_role"
            )
        
        with col2:
            new_fullname = st.text_input(
                "Full Name",
                key="new_fullname"
            )
            
            new_email = st.text_input(
                "Email",
                key="new_email",
                help="Email address (not validated in demo)"
            )
        
        # Role description
        role_descriptions = {
            Role.ADMINISTRATOR: "Full system access including user management and configuration",
            Role.ANALYST: "Alert investigation, audit log upload, and report generation",
            Role.VIEWER: "Read-only access to dashboards, alerts, and reports"
        }
        
        st.info(f"**{new_role.value}:** {role_descriptions.get(new_role, '')}")
        
        submitted = st.form_submit_button("Add User", type="primary", use_container_width=True)
        
        if submitted:
            # Validation
            errors = []
            
            if not new_username:
                errors.append("Username is required")
            elif ' ' in new_username:
                errors.append("Username cannot contain spaces")
            elif not new_username.islower():
                errors.append("Username must be lowercase")
            
            if not new_password:
                errors.append("Password is required")
            elif len(new_password) < 6:
                errors.append("Password must be at least 6 characters")
            
            if not new_fullname:
                errors.append("Full name is required")
            
            if not new_email:
                errors.append("Email is required")
            elif '@' not in new_email:
                errors.append("Email must contain @")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                # Add user
                success = add_user(
                    username=new_username,
                    password=new_password,
                    role=new_role,
                    full_name=new_fullname,
                    email=new_email
                )
                
                if success:
                    st.success(f"✅ User '{new_username}' added successfully!")
                    st.info(f"""
                    **New User Credentials:**
                    - Username: `{new_username}`
                    - Password: `{new_password}`
                    - Role: {new_role.value}
                    """)
                    st.rerun()
                else:
                    st.error(f"Username '{new_username}' already exists")


def render_role_permissions_reference():
    """Render reference table of role permissions"""
    
    st.markdown("### Role Permissions Reference")
    
    permissions_data = {
        'Permission': [
            'View Dashboard',
            'View Alerts',
            'Update Alert Status',
            'View Audit Logs',
            'Upload Audit Logs',
            'Run Detection',
            'View Configuration',
            'Edit Configuration',
            'View Users',
            'Manage Users',
            'View Reports',
            'Export Reports'
        ],
        'Administrator': ['✅'] * 12,
        'Security Analyst': ['✅', '✅', '✅', '✅', '✅', '✅', '✅ (read-only)', '❌', '❌', '❌', '✅', '✅'],
        'Viewer': ['✅', '✅', '❌', '✅', '❌', '❌', '✅ (read-only)', '❌', '❌', '❌', '✅', '❌']
    }
    
    df = pd.DataFrame(permissions_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
