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
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">🔍 Advanced Search & Filtering</h3>', unsafe_allow_html=True)
    
    # First row: Text search fields
    col1, col2, col3 = st.columns(3)
    
    with col1:
        search_term = st.text_input(
            "Search (Username, Description, Event)",
            placeholder="Search across multiple fields...",
            help="Case-insensitive search in username, description, and event details",
            key="alert_search"
        )
    
    with col2:
        alert_id_filter = st.text_input(
            "Alert ID",
            placeholder="Search by alert ID...",
            help="Search for specific alert ID (partial match supported)",
            key="alert_id_filter"
        )
    
    with col3:
        filter_username = st.text_input(
            "Username / User ID",
            placeholder="Filter by username...",
            key="filter_username"
        )
    
    # Second row: Dropdown filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        filter_status = st.selectbox(
            "Alert Status",
            options=["All", "new", "under_review", "resolved"],
            format_func=lambda x: x.replace('_', ' ').title() if x != "All" else x,
            key="filter_status"
        )
    
    with col2:
        filter_severity = st.selectbox(
            "Severity Level",
            options=["All", "critical", "high", "medium", "low"],
            format_func=lambda x: x.capitalize() if x != "All" else x,
            key="filter_severity"
        )
    
    with col3:
        # Detection category with friendly names mapped to rule names
        category_map = {
            "All": "All",
            "Unusual Authorized-User Behavior": "unusual_hours",
            "Bulk Data Access": "bulk_access",
            "Atypical Downloads": "atypical_downloads",
            "Policy Violations": "policy_violation"
        }
        category_display = st.selectbox(
            "Detection Category",
            options=list(category_map.keys()),
            key="filter_category"
        )
        filter_rule = category_map[category_display]
    
    with col4:
        sort_by = st.selectbox(
            "Sort By",
            options=["timestamp", "severity", "username", "rule_name", "status"],
            format_func=lambda x: x.replace('_', ' ').title(),
            key="alert_sort"
        )
    
    # Third row: Date range and resource
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=None,
            help="Filter alerts from this date onwards",
            key="start_date_filter"
        )
    
    with col2:
        end_date = st.date_input(
            "End Date",
            value=None,
            help="Filter alerts up to this date",
            key="end_date_filter"
        )
    
    with col3:
        filter_resource = st.text_input(
            "Accessed Resource",
            placeholder="Filter by resource or file path...",
            help="Search for specific resources mentioned in alerts",
            key="filter_resource"
        )
    
    # Filter summary and reset button
    col1, col2 = st.columns([5, 1])
    
    with col1:
        # Count active filters
        active_filters = []
        if search_term:
            active_filters.append("Search")
        if alert_id_filter:
            active_filters.append("Alert ID")
        if filter_username:
            active_filters.append("Username")
        if filter_status != "All":
            active_filters.append("Status")
        if filter_severity != "All":
            active_filters.append("Severity")
        if filter_rule != "All":
            active_filters.append("Category")
        if start_date:
            active_filters.append("Start Date")
        if end_date:
            active_filters.append("End Date")
        if filter_resource:
            active_filters.append("Resource")
        
        if active_filters:
            st.markdown(f"**Active Filters:** {len(active_filters)} - {', '.join(active_filters)}")
        else:
            st.markdown("**Active Filters:** None")
    
    with col2:
        if st.button("🔄 Reset All", use_container_width=True, help="Clear all filters"):
            # Clear all filter session state
            for key in ["alert_search", "alert_id_filter", "filter_username", 
                       "filter_status", "filter_severity", "filter_category",
                       "start_date_filter", "end_date_filter", "filter_resource"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Get all alerts
    alerts = alert_manager.get_all_alerts()
    
    # Apply Alert ID filter (early filtering for exact/partial match)
    if alert_id_filter:
        alert_id_lower = alert_id_filter.lower().strip()
        alerts = [a for a in alerts if alert_id_lower in a['alert_id'].lower()]
    
    # Apply search
    if search_term:
        alerts = search_alerts(alerts, search_term)
    
    # Apply date range filters
    if start_date or end_date:
        filtered_by_date = []
        for alert in alerts:
            alert_time = alert['timestamp']
            if isinstance(alert_time, str):
                alert_time = pd.to_datetime(alert_time)
            alert_date = alert_time.date()
            
            # Check start date
            if start_date and alert_date < start_date:
                continue
            
            # Check end date
            if end_date and alert_date > end_date:
                continue
            
            filtered_by_date.append(alert)
        
        alerts = filtered_by_date
    
    # Apply other filters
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
    
    # Results header with export
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown(f'<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📋 Alerts ({len(alerts)} found)</h3>', unsafe_allow_html=True)
    
    with col2:
        if alerts:
            # Export filtered results button
            if st.button("📥 Export to CSV", use_container_width=True, help="Export filtered alerts with supporting events"):
                try:
                    import tempfile
                    import os
                    from src.alerts.exporter import export_alerts_to_csv
                    
                    # Create temporary file
                    temp_dir = tempfile.gettempdir()
                    output_file = os.path.join(temp_dir, f"auditguard_alerts_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv")
                    
                    # Export alerts with all supporting events
                    export_alerts_to_csv(alerts, output_file, include_events=True)
                    
                    # Read and provide download
                    with open(output_file, 'rb') as f:
                        st.download_button(
                            label="⬇️ Download CSV",
                            data=f.read(),
                            file_name=f"auditguard_alerts_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    st.success(f"✅ Exported {len(alerts)} alerts with supporting events")
                except Exception as e:
                    st.error(f"❌ Export failed: {str(e)}")
    
    if not alerts:
        st.info("No alerts match your search criteria")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Render alerts table
    render_alerts_table(alerts)
    st.markdown('</div>', unsafe_allow_html=True)


def render_alerts_table(alerts):
    """Render alerts as professional table"""
    
    # Create display DataFrame with text-only values
    display_data = []
    for alert in alerts:
        ts = alert['timestamp']
        if isinstance(ts, str):
            ts = pd.to_datetime(ts)
        
        # Map severity and status to display values with icons
        severity_icons = {
            'critical': '🔴',
            'high': '⚠️',
            'medium': '⚡',
            'low': 'ℹ️'
        }
        status_icons = {
            'new': '🆕',
            'under_review': '👁️',
            'resolved': '✅'
        }
        
        severity_lower = alert['severity'].lower()
        status_normalized = alert['status'].lower()
        
        display_data.append({
            'ID': alert['alert_id'][:12],
            'Time': ts.strftime('%Y-%m-%d %H:%M'),
            'User': alert['username'],
            'Rule': alert['rule_name'].replace('_', ' ').title(),
            'Severity': f"{severity_icons.get(severity_lower, '•')} {alert['severity'].upper()}",
            'Status': f"{status_icons.get(status_normalized, '•')} {alert['status'].replace('_', ' ').title()}",
            'Events': len(alert['events']),
            'Description': alert['description'][:60] + '...' if len(alert['description']) > 60 else alert['description'],
            'Full_ID': alert['alert_id']  # Hidden, for selection
        })
    
    df = pd.DataFrame(display_data)
    
    # Display using Streamlit's native dataframe with custom styling
    st.dataframe(
        df[['ID', 'Time', 'User', 'Rule', 'Severity', 'Status', 'Events', 'Description']],
        use_container_width=True,
        hide_index=True,
        column_config={
            'ID': st.column_config.TextColumn('Alert ID', width='small'),
            'Time': st.column_config.TextColumn('Timestamp', width='medium'),
            'User': st.column_config.TextColumn('Username', width='medium'),
            'Rule': st.column_config.TextColumn('Detection Rule', width='medium'),
            'Severity': st.column_config.TextColumn('Severity', width='small'),
            'Status': st.column_config.TextColumn('Status', width='small'),
            'Events': st.column_config.NumberColumn('Events', width='small'),
            'Description': st.column_config.TextColumn('Description', width='large')
        }
    )
    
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
    
    # Back button and export
    col1, col2, col3 = st.columns([1, 4, 1])
    with col1:
        if st.button("← Back to List", use_container_width=True):
            clear_selected_alert()
            st.rerun()
    
    with col3:
        if st.button("📥 Export Alert", use_container_width=True, help="Export this alert with full investigation details"):
            try:
                import tempfile
                import os
                from src.alerts.exporter import export_alerts_to_csv
                
                # Create temporary file
                temp_dir = tempfile.gettempdir()
                alert_filename = f"alert_{alert['alert_id'][:8]}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
                output_file = os.path.join(temp_dir, alert_filename)
                
                # Export single alert with all events
                export_alerts_to_csv([alert], output_file, include_events=True)
                
                # Read and provide download
                with open(output_file, 'rb') as f:
                    st.download_button(
                        label="⬇️ Download Alert CSV",
                        data=f.read(),
                        file_name=alert_filename,
                        mime="text/csv",
                        use_container_width=True
                    )
                
                st.success(f"✅ Exported alert investigation details with {len(alert['events'])} supporting events")
            except Exception as e:
                st.error(f"❌ Export failed: {str(e)}")
    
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
