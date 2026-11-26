"""
Session State Management

Manages Streamlit session state for user authentication,
alert data, and application state.
"""

import streamlit as st
from typing import Optional
import pandas as pd
from app.utils.auth import User
from src.alerts import AlertManager
from src.detection.config import get_config


def init_session_state():
    """Initialize session state variables"""
    
    # Authentication
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if 'user' not in st.session_state:
        st.session_state.user = None
    
    # Alert Management
    if 'alert_manager' not in st.session_state:
        st.session_state.alert_manager = AlertManager()
    
    # Audit Log Data
    if 'audit_data' not in st.session_state:
        st.session_state.audit_data = None  # Valid audit records DataFrame
    
    if 'audit_validation_result' not in st.session_state:
        st.session_state.audit_validation_result = None  # Full validation result
    
    # Detection Configuration
    if 'detection_config' not in st.session_state:
        st.session_state.detection_config = get_config()
    
    # UI State
    if 'selected_alert' not in st.session_state:
        st.session_state.selected_alert = None
    
    if 'page' not in st.session_state:
        st.session_state.page = 'Dashboard'


def get_current_user() -> Optional[User]:
    """Get currently authenticated user"""
    return st.session_state.get('user')


def is_authenticated() -> bool:
    """Check if user is authenticated"""
    return st.session_state.get('authenticated', False)


def login(user: User):
    """Log in user"""
    st.session_state.authenticated = True
    st.session_state.user = user


def logout():
    """Log out user and clear sensitive session state"""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.selected_alert = None


def get_alert_manager() -> AlertManager:
    """Get AlertManager instance"""
    return st.session_state.alert_manager


def set_audit_data(df: pd.DataFrame, validation_result: dict):
    """
    Store validated audit data in session.
    
    Args:
        df: Valid audit records DataFrame
        validation_result: Full validation result from loader
    """
    st.session_state.audit_data = df
    st.session_state.audit_validation_result = validation_result


def get_audit_data() -> Optional[pd.DataFrame]:
    """Get current audit data"""
    return st.session_state.audit_data


def has_audit_data() -> bool:
    """Check if audit data is loaded"""
    data = st.session_state.audit_data
    return data is not None and not data.empty


def get_detection_config() -> dict:
    """Get current detection configuration"""
    return st.session_state.detection_config


def update_detection_config(config: dict):
    """Update detection configuration"""
    st.session_state.detection_config = config


def select_alert(alert_id: str):
    """Select an alert for detailed view"""
    st.session_state.selected_alert = alert_id


def get_selected_alert() -> Optional[str]:
    """Get currently selected alert ID"""
    return st.session_state.selected_alert


def clear_selected_alert():
    """Clear alert selection"""
    st.session_state.selected_alert = None
