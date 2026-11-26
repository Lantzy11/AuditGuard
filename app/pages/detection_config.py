"""
Detection Configuration Page

Configure detection rules and parameters.
"""

import streamlit as st
from app.utils.session import get_current_user, get_detection_config, update_detection_config
from app.utils.auth import Permission, has_permission
from app.utils.styling import render_page_header
import copy


def render_detection_config():
    """Render detection configuration page"""
    
    render_page_header(
        "Detection Configuration",
        "Configure detection rules, thresholds, and severity levels"
    )
    
    user = get_current_user()
    
    # Permission check - must have VIEW_CONFIG to see page
    if not has_permission(user, Permission.VIEW_CONFIG):
        st.error("🔒 You do not have permission to view detection configuration.")
        st.info("This page is restricted to administrators only.")
        return
    
    # Can only edit if have EDIT_CONFIG permission (Administrator only)
    can_edit = has_permission(user, Permission.EDIT_CONFIG)
    
    if not can_edit:
        st.warning("🔒 You have read-only access to detection configuration. Only administrators can modify settings.")
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.info("""
    **Configuration applies to subsequent detection runs.**
    Changes will not affect existing alerts.
    Re-run detection on audit logs to apply new settings.
    """)
    st.markdown('</div>', unsafe_allow_html=True)
    
    config = get_detection_config()
    
    # Create tabs for each rule
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "🕐 Unusual Hours",
        "📊 Bulk Access",
        "⬇️ Atypical Downloads",
        "🚫 Policy Violations"
    ])
    
    with tab1:
        config = render_unusual_hours_config(config, can_edit)
    
    with tab2:
        config = render_bulk_access_config(config, can_edit)
    
    with tab3:
        config = render_atypical_downloads_config(config, can_edit)
    
    with tab4:
        config = render_policy_violations_config(config, can_edit)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Save button (only if can edit)
    if can_edit:
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button("💾 Save Configuration", type="primary", use_container_width=True):
                try:
                    # Validate configuration
                    validation_errors = validate_config(config)
                    if validation_errors:
                        st.error("Configuration validation failed:")
                        for error in validation_errors:
                            st.error(f"- {error}")
                    else:
                        update_detection_config(config)
                        st.success("✅ Configuration saved successfully!")
                        st.info("Run detection on audit logs to apply changes.")
                except Exception as e:
                    st.error(f"Error saving configuration: {str(e)}")
        
        with col2:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                from src.detection.config import get_config
                default_config = get_config()
                update_detection_config(default_config)
                st.success("Configuration reset to defaults")
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)


def render_unusual_hours_config(config, can_edit):
    """Render unusual hours rule configuration"""
    
    rule_config = config['unusual_hours']
    
    st.markdown("### Unusual Hours Detection")
    st.markdown("Detects activity outside normal business hours.")
    
    # Enabled
    enabled = st.checkbox(
        "Enable Rule",
        value=rule_config['enabled'],
        disabled=not can_edit,
        key="unusual_hours_enabled"
    )
    rule_config['enabled'] = enabled
    
    if enabled:
        col1, col2 = st.columns(2)
        
        with col1:
            start_hour = st.slider(
                "Unusual Hours Start (24h format)",
                min_value=0,
                max_value=23,
                value=rule_config['start_hour'],
                disabled=not can_edit,
                key="unusual_hours_start"
            )
            rule_config['start_hour'] = start_hour
        
        with col2:
            end_hour = st.slider(
                "Unusual Hours End (24h format)",
                min_value=0,
                max_value=23,
                value=rule_config['end_hour'],
                disabled=not can_edit,
                key="unusual_hours_end"
            )
            rule_config['end_hour'] = end_hour
        
        # Severity
        severity = st.selectbox(
            "Severity Level",
            options=["low", "medium", "high"],
            index=["low", "medium", "high"].index(rule_config['severity']),
            disabled=not can_edit,
            key="unusual_hours_severity"
        )
        rule_config['severity'] = severity
        
        # Preview
        if start_hour > end_hour:
            st.info(f"Unusual hours: **{start_hour:02d}:00** - **{end_hour:02d}:00** (wraps around midnight)")
        else:
            st.info(f"Unusual hours: **{start_hour:02d}:00** - **{end_hour:02d}:00** (same day)")
    
    return config


def render_bulk_access_config(config, can_edit):
    """Render bulk access rule configuration"""
    
    rule_config = config['bulk_access']
    
    st.markdown("### Bulk Access Detection")
    st.markdown("Detects unusually high volume of file access operations.")
    
    # Enabled
    enabled = st.checkbox(
        "Enable Rule",
        value=rule_config['enabled'],
        disabled=not can_edit,
        key="bulk_access_enabled"
    )
    rule_config['enabled'] = enabled
    
    if enabled:
        col1, col2 = st.columns(2)
        
        with col1:
            threshold = st.number_input(
                "Access Threshold",
                min_value=5,
                max_value=500,
                value=rule_config['threshold'],
                step=5,
                disabled=not can_edit,
                key="bulk_access_threshold",
                help="Number of file accesses to trigger alert"
            )
            rule_config['threshold'] = threshold
        
        with col2:
            window = st.number_input(
                "Time Window (minutes)",
                min_value=1,
                max_value=240,
                value=rule_config['window_minutes'],
                step=5,
                disabled=not can_edit,
                key="bulk_access_window",
                help="Rolling time window for counting accesses"
            )
            rule_config['window_minutes'] = window
        
        # Severity
        severity = st.selectbox(
            "Severity Level",
            options=["low", "medium", "high"],
            index=["low", "medium", "high"].index(rule_config['severity']),
            disabled=not can_edit,
            key="bulk_access_severity"
        )
        rule_config['severity'] = severity
        
        # Preview
        st.info(f"Alert triggers when: **>{threshold} accesses** in **{window} minutes**")
    
    return config


def render_atypical_downloads_config(config, can_edit):
    """Render atypical downloads rule configuration"""
    
    rule_config = config['atypical_downloads']
    
    st.markdown("### Atypical Downloads Detection")
    st.markdown("Detects unusually high volume of download operations.")
    
    # Enabled
    enabled = st.checkbox(
        "Enable Rule",
        value=rule_config['enabled'],
        disabled=not can_edit,
        key="atypical_downloads_enabled"
    )
    rule_config['enabled'] = enabled
    
    if enabled:
        col1, col2 = st.columns(2)
        
        with col1:
            threshold = st.number_input(
                "Download Threshold",
                min_value=5,
                max_value=500,
                value=rule_config['threshold'],
                step=5,
                disabled=not can_edit,
                key="atypical_downloads_threshold",
                help="Number of downloads to trigger alert"
            )
            rule_config['threshold'] = threshold
        
        with col2:
            window = st.number_input(
                "Time Window (minutes)",
                min_value=1,
                max_value=240,
                value=rule_config['window_minutes'],
                step=5,
                disabled=not can_edit,
                key="atypical_downloads_window",
                help="Rolling time window for counting downloads"
            )
            rule_config['window_minutes'] = window
        
        # Severity
        severity = st.selectbox(
            "Severity Level",
            options=["low", "medium", "high"],
            index=["low", "medium", "high"].index(rule_config['severity']),
            disabled=not can_edit,
            key="atypical_downloads_severity"
        )
        rule_config['severity'] = severity
        
        # Preview
        st.info(f"Alert triggers when: **>{threshold} downloads** in **{window} minutes**")
    
    return config


def render_policy_violations_config(config, can_edit):
    """Render policy violations rule configuration"""
    
    rule_config = config['policy_violations']
    
    st.markdown("### Policy Violations Detection")
    st.markdown("Detects access to restricted resources or prohibited actions.")
    
    # Enabled
    enabled = st.checkbox(
        "Enable Rule",
        value=rule_config['enabled'],
        disabled=not can_edit,
        key="policy_violations_enabled"
    )
    rule_config['enabled'] = enabled
    
    if enabled:
        # Severity
        severity = st.selectbox(
            "Severity Level",
            options=["low", "medium", "high"],
            index=["low", "medium", "high"].index(rule_config['severity']),
            disabled=not can_edit,
            key="policy_violations_severity"
        )
        rule_config['severity'] = severity
        
        st.markdown("#### Restricted Resources")
        st.markdown("Resources that should trigger alerts when accessed (supports wildcards with `/*`)")
        
        # Restricted resources
        current_resources = "\n".join(rule_config['restricted_resources'])
        
        resources_text = st.text_area(
            "Restricted Resources (one per line)",
            value=current_resources,
            height=150,
            disabled=not can_edit,
            key="policy_violations_resources",
            help="Enter one resource path per line. Use /* for wildcard matching."
        )
        
        if can_edit:
            # Parse resources
            resources = [r.strip() for r in resources_text.split('\n') if r.strip()]
            rule_config['restricted_resources'] = resources
        
        st.markdown("#### Prohibited Actions")
        st.markdown("Actions that should trigger alerts when performed")
        
        # Prohibited actions
        current_actions = "\n".join(rule_config['prohibited_actions'])
        
        actions_text = st.text_area(
            "Prohibited Actions (one per line)",
            value=current_actions,
            height=100,
            disabled=not can_edit,
            key="policy_violations_actions",
            help="Enter one action per line (e.g., file_delete, account_disable)"
        )
        
        if can_edit:
            # Parse actions
            actions = [a.strip() for a in actions_text.split('\n') if a.strip()]
            rule_config['prohibited_actions'] = actions
        
        # Preview
        st.info(f"""
        **Current Policy:**
        - {len(rule_config['restricted_resources'])} restricted resource(s)
        - {len(rule_config['prohibited_actions'])} prohibited action(s)
        """)
    
    return config


def validate_config(config):
    """
    Validate configuration before saving.
    
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    # Validate unusual_hours
    uh = config['unusual_hours']
    if uh['enabled']:
        if uh['start_hour'] < 0 or uh['start_hour'] > 23:
            errors.append("Unusual hours start must be between 0 and 23")
        if uh['end_hour'] < 0 or uh['end_hour'] > 23:
            errors.append("Unusual hours end must be between 0 and 23")
    
    # Validate bulk_access
    ba = config['bulk_access']
    if ba['enabled']:
        if ba['threshold'] < 1:
            errors.append("Bulk access threshold must be at least 1")
        if ba['window_minutes'] < 1:
            errors.append("Bulk access window must be at least 1 minute")
    
    # Validate atypical_downloads
    ad = config['atypical_downloads']
    if ad['enabled']:
        if ad['threshold'] < 1:
            errors.append("Atypical downloads threshold must be at least 1")
        if ad['window_minutes'] < 1:
            errors.append("Atypical downloads window must be at least 1 minute")
    
    # Validate policy_violations
    pv = config['policy_violations']
    if pv['enabled']:
        if not pv.get('restricted_resources', []) and not pv.get('prohibited_actions', []):
            errors.append("Policy violations rule requires at least one restricted resource or prohibited action")
    
    return errors
