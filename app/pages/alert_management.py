"""
Alert Management Page

Professional alert management interface with search, filter, and detail views.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from app.utils.session import get_alert_manager, get_current_user, select_alert, get_selected_alert, clear_selected_alert
from app.utils.auth import Permission, has_permission
from app.utils.styling import render_page_header, render_severity_badge, render_status_badge
from src.alerts import AlertStatus, filter_alerts, search_alerts, sort_alerts


def render_alert_management():
    """Render alert management page"""
    
    alert_manager = get_alert_manager()
    user = get_current_user()
    
    # Check if viewing detail
    selected_alert_id = get_selected_alert()
    
    if selected_alert_id:
        render_alert_detail(alert_manager, selected_alert_id, user)
    else:
        # Page header
        render_page_header(
            "Alert Management",
            "Search, investigate, and manage security alerts"
        )
        
        # Check if we have alerts
        if alert_manager.get_alert_count() == 0:
            render_empty_alerts()
            return
        
        render_alert_list(alert_manager, user)


def render_alert_list(alert_manager, user):
    """Render alert list with search and filters"""
    
    # Search and filter card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">🔍 Search and Filter</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        search_term = st.text_input(
            "Search",
            placeholder="Search username, resource, description, rule, events...",
            key="alert_search"
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort By",
            options=["timestamp", "severity", "username", "rule_name", "status"],
            format_func=lambda x: x.replace('_', ' ').title(),
            key="alert_sort"
        )
    
    # Filters
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        filter_username = st.text_input("Username", key="filter_username")
    
    with col2:
        filter_resource = st.text_input("Resource", key="filter_resource")
    
    with col3:
        filter_severity = st.selectbox(
            "Severity",
            options=["All", "high", "medium", "low"],
            key="filter_severity"
        )
    
    with col4:
        filter_rule = st.selectbox(
            "Rule",
            options=["All", "unusual_hours", "bulk_access", "atypical_downloads", "policy_violation"],
            format_func=lambda x: x.replace('_', ' ').title() if x != "All" else x,
            key="filter_rule"
        )
    
    with col5:
        filter_status = st.selectbox(
            "Status",
            options=["All", "new", "under_review", "resolved"],
            format_func=lambda x: x.replace('_', ' ').title() if x != "All" else x,
            key="filter_status"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Get all alerts
    alerts = alert_manager.get_all_alerts()
    
    # Apply search
    if search_term:
        alerts = search_alerts(alerts, search_term)
    
    # Apply filters
    filter_params = {}
    if filter_username:
        filter_params['username'] = filter_username
    if filter_resource:
        filter_params['resource'] = filter_resource
    if filter_severity != "All":
        filter_params['severity'] = filter_severity
    if filter_rule != "All":
        filter_params['rule_name'] = filter_rule
    if filter_status != "All":
        filter_params['status'] = filter_status
    
    if filter_params:
        alerts = filter_alerts(alerts, **filter_params)
    
    # Apply sort
    alerts = sort_alerts(alerts, sort_by=sort_by, ascending=False)
    
    # Results header
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown(f'<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📋 Alerts ({len(alerts)} found)</h3>', unsafe_allow_html=True)
    
    if not alerts:
        st.info("No alerts match your search criteria")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Render alerts table
    render_alerts_table(alerts)
    st.markdown('</div>', unsafe_allow_html=True)


def render_alerts_table(alerts):
    """Render alerts as professional table"""
    
    # Create display DataFrame
    display_data = []
    for alert in alerts:
        ts = alert['timestamp']
        if isinstance(ts, str):
            ts = pd.to_datetime(ts)
        
        display_data.append({
            'ID': alert['alert_id'][:12],
            'Time': ts.strftime('%Y-%m-%d %H:%M'),
            'User': alert['username'],
            'Rule': alert['rule_name'].replace('_', ' ').title(),
            'Severity': render_severity_badge(alert['severity']),
            'Status': render_status_badge(alert['status']),
            'Events': len(alert['events']),
            'Description': alert['description'][:60] + '...' if len(alert['description']) > 60 else alert['description'],
            'Full_ID': alert['alert_id']  # Hidden, for selection
        })
    
    df = pd.DataFrame(display_data)
    
    # Render table with professional styling
    table_html = """
    <div style="overflow-x: auto;">
        <table class="data-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Time</th>
                    <th>User</th>
                    <th>Rule</th>
                    <th>Severity</th>
                    <th>Status</th>
                    <th>Events</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for _, row in df.iterrows():
        table_html += f"""
                <tr>
                    <td><code>{row['ID']}</code></td>
                    <td>{row['Time']}</td>
                    <td>{row['User']}</td>
                    <td>{row['Rule']}</td>
                    <td>{row['Severity']}</td>
                    <td>{row['Status']}</td>
                    <td style="text-align: center;">{row['Events']}</td>
                    <td>{row['Description']}</td>
                </tr>
        """
    
    table_html += """
            </tbody>
        </table>
    </div>
    """
    
    st.markdown(table_html, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Alert selection
    st.markdown("#### View Alert Details")
    alert_ids = {f"{row['ID']} - {row['User']} - {row['Rule']}": row['Full_ID'] 
                 for _, row in df.iterrows()}
    
    selected = st.selectbox(
        "Select an alert to view details",
        options=list(alert_ids.keys()),
        key="select_alert_detail"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("View Details", type="primary", use_container_width=True):
            full_id = alert_ids[selected]
            select_alert(full_id)
            st.rerun()


def render_alert_detail(alert_manager, alert_id, user):
    """Render detailed alert view"""
    
    alert = alert_manager.get_alert(alert_id)
    
    if not alert:
        st.error("Alert not found")
        clear_selected_alert()
        st.rerun()
        return
    
    # Back button
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("← Back to List", use_container_width=True):
            clear_selected_alert()
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Alert header card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"### 🚨 Alert Details")
        st.markdown(f"**Alert ID:** `{alert['alert_id']}`")
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(render_severity_badge(alert['severity']), unsafe_allow_html=True)
    
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(render_status_badge(alert['status']), unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Basic information card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📊 Basic Information</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"**Username:** {alert['username']}")
        st.markdown(f"**Detection Rule:** {alert['rule_name'].replace('_', ' ').title()}")
        st.markdown(f"**Severity:** {alert['severity'].upper()}")
        st.markdown(f"**Status:** {alert['status'].replace('_', ' ').title()}")
    
    with col2:
        st.markdown(f"**Alert Time:** {alert['timestamp']}")
        st.markdown(f"**Created:** {alert['created_at']}")
        st.markdown(f"**Updated:** {alert['updated_at']}")
        if alert['reviewed_by']:
            st.markdown(f"**Reviewed By:** {alert['reviewed_by']}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Description card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📝 Description</h3>', unsafe_allow_html=True)
    st.info(alert['description'])
    
    # Additional details
    details = alert.get('details', {})
    if details:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Additional Details:**")
        for key, value in details.items():
            st.markdown(f"• **{key.replace('_', ' ').title()}:** {value}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Supporting events card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown(f'<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📌 Supporting Events ({len(alert["events"])} total)</h3>', unsafe_allow_html=True)
    
    if alert['events']:
        events_df = pd.DataFrame(alert['events'])
        
        # Format for display
        if 'timestamp' in events_df.columns:
            events_df['timestamp'] = pd.to_datetime(events_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        st.dataframe(events_df, use_container_width=True, hide_index=True)
    else:
        st.info("No supporting events")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Status update section (if user has permission)
    if has_permission(user, Permission.UPDATE_ALERT_STATUS):
        render_status_update_section(alert_manager, alert, user)


def render_status_update_section(alert_manager, alert, user):
    """Render status update controls"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">✏️ Update Alert Status</h3>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        new_status = st.selectbox(
            "New Status",
            options=["new", "under_review", "resolved"],
            format_func=lambda x: x.replace('_', ' ').title(),
            index=["new", "under_review", "resolved"].index(alert['status']),
            key="update_status_select"
        )
    
    with col2:
        reviewer_note = st.text_input(
            "Reviewed By",
            value=alert['reviewed_by'] if alert['reviewed_by'] else user.username,
            key="update_reviewer"
        )
    
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("💾 Update Status", type="primary", use_container_width=True):
            # Map string to enum
            status_map = {
                'new': AlertStatus.NEW,
                'under_review': AlertStatus.UNDER_REVIEW,
                'resolved': AlertStatus.RESOLVED
            }
            
            success = alert_manager.update_alert_status(
                alert['alert_id'],
                status_map[new_status],
                reviewed_by=reviewer_note
            )
            
            if success:
                st.success("✅ Alert status updated successfully")
                st.rerun()
            else:
                st.error("❌ Failed to update alert status")
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_empty_alerts():
    """Render empty state when no alerts exist"""
    
    st.markdown("""
    <div class="empty-state">
        <div class="empty-state-icon">🔔</div>
        <h2>No Alerts Found</h2>
        <p>There are currently no security alerts in the system.</p>
        <p>Alerts will appear here when detection rules identify suspicious activities.</p>
    </div>
    """, unsafe_allow_html=True)
