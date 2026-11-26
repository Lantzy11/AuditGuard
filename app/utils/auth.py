"""
Authentication and Authorization Module

PROTOTYPE AUTHENTICATION - NOT FOR PRODUCTION USE

This module provides basic authentication for demonstration purposes only.
In a production environment, this should be replaced with:
- Proper password hashing (bcrypt, argon2)
- Session management with secure tokens
- Integration with enterprise SSO/LDAP/Active Directory
- Audit logging of authentication events
- Account lockout and rate limiting
- Multi-factor authentication
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import hashlib


class Role(Enum):
    """User roles with hierarchical permissions"""
    ADMINISTRATOR = "Administrator"
    ANALYST = "Security Analyst"
    VIEWER = "Viewer"


@dataclass
class User:
    """User account representation"""
    username: str
    password_hash: str  # SHA-256 hash for demo (use bcrypt/argon2 in production)
    role: Role
    full_name: str
    email: str
    is_active: bool = True  # Account active status


class Permission(Enum):
    """System permissions"""
    # Dashboard
    VIEW_DASHBOARD = "view_dashboard"
    
    # Alerts
    VIEW_ALERTS = "view_alerts"
    UPDATE_ALERT_STATUS = "update_alert_status"
    
    # Audit Logs
    VIEW_AUDIT_LOGS = "view_audit_logs"
    UPLOAD_AUDIT_LOGS = "upload_audit_logs"
    RUN_DETECTION = "run_detection"
    
    # Configuration
    VIEW_CONFIG = "view_config"
    EDIT_CONFIG = "edit_config"
    
    # User Management
    VIEW_USERS = "view_users"
    MANAGE_USERS = "manage_users"
    
    # Reports
    VIEW_REPORTS = "view_reports"
    EXPORT_REPORTS = "export_reports"


# Role-based permission matrix
ROLE_PERMISSIONS = {
    Role.ADMINISTRATOR: [
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ALERTS,
        Permission.UPDATE_ALERT_STATUS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.UPLOAD_AUDIT_LOGS,
        Permission.RUN_DETECTION,
        Permission.VIEW_CONFIG,
        Permission.EDIT_CONFIG,
        Permission.VIEW_USERS,
        Permission.MANAGE_USERS,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
    ],
    Role.ANALYST: [
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ALERTS,
        Permission.UPDATE_ALERT_STATUS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.UPLOAD_AUDIT_LOGS,
        Permission.RUN_DETECTION,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
    ],
    Role.VIEWER: [
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ALERTS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.VIEW_CONFIG,
        Permission.VIEW_REPORTS,
    ],
}


def _hash_password(password: str) -> str:
    """
    Hash password using SHA-256 for demo purposes.
    
    PROTOTYPE ONLY - Use bcrypt or argon2 in production!
    
    Args:
        password: Plain text password
        
    Returns:
        SHA-256 hash of password
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


# Demo user accounts - PROTOTYPE ONLY
# Passwords are hashed with SHA-256 (use bcrypt/argon2 in production)
DEMO_USERS = {
    "admin": User(
        username="admin",
        password_hash=_hash_password("admin123"),
        role=Role.ADMINISTRATOR,
        full_name="System Administrator",
        email="admin@auditguard.local"
    ),
    "analyst": User(
        username="analyst",
        password_hash=_hash_password("analyst123"),
        role=Role.ANALYST,
        full_name="Security Analyst",
        email="analyst@auditguard.local"
    ),
    "viewer": User(
        username="viewer",
        password_hash=_hash_password("viewer123"),
        role=Role.VIEWER,
        full_name="Dashboard Viewer",
        email="viewer@auditguard.local"
    ),
}


def authenticate(username: str, password: str) -> Optional[User]:
    """
    Authenticate user credentials.
    
    PROTOTYPE - Uses SHA-256 hash comparison (use bcrypt/argon2 in production).
    
    Args:
        username: Username
        password: Password (plain text)
        
    Returns:
        User object if authenticated and active, None otherwise
    """
    user = DEMO_USERS.get(username)
    if user and user.is_active and user.password_hash == _hash_password(password):
        return user
    return None


def has_permission(user: User, permission: Permission) -> bool:
    """
    Check if user has specific permission.
    
    Args:
        user: User object
        permission: Permission to check
        
    Returns:
        True if user has permission, False otherwise
    """
    if user is None:
        return False
    
    role_permissions = ROLE_PERMISSIONS.get(user.role, [])
    return permission in role_permissions


def get_all_users() -> List[User]:
    """Get all demo users (for user management interface)"""
    return list(DEMO_USERS.values())


def add_user(username: str, password: str, role: Role, full_name: str, email: str) -> bool:
    """
    Add a new demo user.
    
    Args:
        username: Unique username
        password: Password (plain text - will be hashed)
        role: User role
        full_name: Full name
        email: Email address
        
    Returns:
        True if user added, False if username exists
    """
    if username in DEMO_USERS:
        return False
    
    DEMO_USERS[username] = User(
        username=username,
        password_hash=_hash_password(password),
        role=role,
        full_name=full_name,
        email=email
    )
    return True


def update_user_role(username: str, new_role: Role) -> bool:
    """
    Update user's role.
    
    Args:
        username: Username to update
        new_role: New role to assign
        
    Returns:
        True if updated, False if user not found
    """
    if username not in DEMO_USERS:
        return False
    
    DEMO_USERS[username].role = new_role
    return True


def delete_user(username: str) -> bool:
    """
    Delete a demo user.
    
    Args:
        username: Username to delete
        
    Returns:
        True if deleted, False if user not found or is system account
    """
    # Prevent deletion of default system accounts
    if username in ["admin", "analyst", "viewer"]:
        return False
    
    if username not in DEMO_USERS:
        return False
    
    del DEMO_USERS[username]
    return True


def deactivate_user(username: str) -> bool:
    """
    Deactivate a user account.
    
    Args:
        username: Username to deactivate
        
    Returns:
        True if deactivated, False if user not found or is last active admin
    """
    if username not in DEMO_USERS:
        return False
    
    user = DEMO_USERS[username]
    
    # Prevent deactivation of the last active Administrator
    if user.role == Role.ADMINISTRATOR:
        active_admins = [u for u in DEMO_USERS.values() 
                        if u.role == Role.ADMINISTRATOR and u.is_active]
        if len(active_admins) <= 1:
            return False
    
    user.is_active = False
    return True


def activate_user(username: str) -> bool:
    """
    Activate a user account.
    
    Args:
        username: Username to activate
        
    Returns:
        True if activated, False if user not found
    """
    if username not in DEMO_USERS:
        return False
    
    DEMO_USERS[username].is_active = True
    return True


def get_active_users() -> List[User]:
    """Get all active demo users"""
    return [u for u in DEMO_USERS.values() if u.is_active]


def get_user_by_username(username: str) -> Optional[User]:
    """Get user by username"""
    return DEMO_USERS.get(username)
