"""
Reports and Export Page

Generate and export various reports.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
from app.utils.session import get_alert_manager, get_audit_data, get_current_user
from app.utils.auth import Permission, has_permission
from app.utils.styling import render_page_header
from src.alerts.exporter import export_alerts_to_csv, export_alert_summary


def render_reports():
    """Render reports and export page"""
    
    render_page_header(
        "Reports & Export",
        "Generate and export alerts, audit logs, and summary reports"
    )
    
    user = get_current_user()
    can_export = has_permission(user, Permission.EXPORT_REPORTS)
    
    if not can_export:
        st.warning("🔒 You do not have permission to export reports.")
        return
    
    alert_manager = get_alert_manager()
    audit_data = get_audit_data()
    
    # Check if we have data
    if alert_manager.get_alert_count() == 0:
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        st.info("No alerts available to export. Upload audit logs and run detection first.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Tabs for different report types
    tab1, tab2, tab3 = st.tabs([
        "📊 Alert Reports",
        "📂 Audit Log Reports",
        "📈 Summary Reports"
    ])
    
    with tab1:
        render_alert_reports(alert_manager)
    
    with tab2:
        render_audit_reports(audit_data)
    
    with tab3:
        render_summary_reports(alert_manager)


def render_alert_reports(alert_manager):
    """Render alert export section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📊 Alert Export</h3>', unsafe_allow_html=True)
    
    st.markdown("""
    Export alerts to CSV format with optional filtering and event limits.
    """)
    
    alerts = alert_manager.get_all_alerts()
    
    # Export options
    with st.expander("⚙️ Export Options", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            include_events = st.checkbox(
                "Include Supporting Events",
                value=True,
                key="export_include_events",
                help="Include detailed event data in export"
            )
            
            if include_events:
                limit_events = st.checkbox(
                    "Limit Events Per Alert",
                    value=False,
                    key="export_limit_events"
                )
                
                if limit_events:
                    max_events = st.number_input(
                        "Max Events Per Alert",
                        min_value=1,
                        max_value=1000,
                        value=50,
                        key="export_max_events"
                    )
                else:
                    max_events = None
            else:
                max_events = None
        
        with col2:
            # Filter options
            st.markdown("**Filter Alerts**")
            
            filter_severity = st.multiselect(
                "Severity",
                options=["high", "medium", "low"],
                default=["high", "medium", "low"],
                key="export_filter_severity"
            )
            
            filter_status = st.multiselect(
                "Status",
                options=["new", "under_review", "resolved"],
                format_func=lambda x: x.replace('_', ' ').title(),
                default=["new", "under_review", "resolved"],
                key="export_filter_status"
            )
    
    # Apply filters
    filtered_alerts = [
        a for a in alerts
        if a['severity'] in filter_severity and a['status'] in filter_status
    ]
    
    st.markdown(f"**Exporting {len(filtered_alerts)} alert(s)**")
    
    # Export button
    if st.button("📥 Export Alerts to CSV", type="primary", use_container_width=True):
        try:
            # Create output directory
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'alerts_export_{timestamp}.csv'
            filepath = output_dir / filename
            
            # Export
            export_alerts_to_csv(
                filtered_alerts,
                str(filepath),
                include_events=include_events,
                max_events_per_alert=max_events if include_events else None
            )
            
            st.success(f"✅ Exported to: `{filepath}`")
            
            # Show preview
            with st.expander("📋 Preview Export"):
                df = pd.read_csv(filepath)
                st.dataframe(df.head(10), use_container_width=True)
                st.info(f"Full export contains {len(df)} rows")
        
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_audit_reports(audit_data):
    """Render audit log export section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📂 Audit Log Export</h3>', unsafe_allow_html=True)
    
    if audit_data is None or audit_data.empty:
        st.info("No audit data loaded")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    st.markdown(f"""
    Export the current audit log data ({len(audit_data)} records).
    """)
    
    # Date range filter
    with st.expander("⚙️ Export Options", expanded=True):
        st.markdown("**Filter by Date Range**")
        
        # Get min/max dates
        min_date = audit_data['timestamp'].min().date()
        max_date = audit_data['timestamp'].max().date()
        
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date,
                key="audit_export_start"
            )
        
        with col2:
            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date,
                key="audit_export_end"
            )
    
    # Apply date filter
    filtered_data = audit_data[
        (audit_data['timestamp'].dt.date >= start_date) &
        (audit_data['timestamp'].dt.date <= end_date)
    ]
    
    st.markdown(f"**Exporting {len(filtered_data)} record(s)**")
    
    # Export button
    if st.button("📥 Export Audit Log to CSV", type="primary", use_container_width=True):
        try:
            # Create output directory
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'audit_log_export_{timestamp}.csv'
            filepath = output_dir / filename
            
            # Export
            export_data = filtered_data.copy()
            if 'timestamp' in export_data.columns:
                export_data['timestamp'] = pd.to_datetime(export_data['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
            
            export_data.to_csv(filepath, index=False)
            
            st.success(f"✅ Exported to: `{filepath}`")
            
            # Show preview
            with st.expander("📋 Preview Export"):
                st.dataframe(export_data.head(10), use_container_width=True)
                st.info(f"Full export contains {len(export_data)} rows")
        
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_summary_reports(alert_manager):
    """Render summary report section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📈 Summary Report</h3>', unsafe_allow_html=True)
    
    st.markdown("""
    Export summary statistics and metrics.
    """)
    
    alerts = alert_manager.get_all_alerts()
    summary = alert_manager.get_alert_summary()
    
    # Display current summary
    with st.expander("📊 Current Summary", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Alerts", summary['total'])
        
        with col2:
            st.metric("High Severity", summary['by_severity'].get('high', 0))
        
        with col3:
            st.metric("Medium Severity", summary['by_severity'].get('medium', 0))
        
        with col4:
            st.metric("Affected Users", len(summary['affected_users']))
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**By Status**")
            for status, count in summary['by_status'].items():
                st.markdown(f"- {status.replace('_', ' ').title()}: {count}")
        
        with col2:
            st.markdown("**By Rule**")
            for rule, count in summary['by_rule'].items():
                st.markdown(f"- {rule.replace('_', ' ').title()}: {count}")
    
    # Export button
    if st.button("📥 Export Summary to CSV", type="primary", use_container_width=True):
        try:
            # Create output directory
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'alert_summary_{timestamp}.csv'
            filepath = output_dir / filename
            
            # Export
            export_alert_summary(alerts, str(filepath))
            
            st.success(f"✅ Exported to: `{filepath}`")
            
            # Show preview
            with st.expander("📋 Preview Export"):
                df = pd.read_csv(filepath)
                st.dataframe(df, use_container_width=True, hide_index=True)
        
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detailed metrics card
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📊 Detailed Metrics</h3>', unsafe_allow_html=True)
    
    if st.button("📥 Export Detailed Metrics", use_container_width=True):
        try:
            # Create detailed metrics DataFrame
            metrics_data = {
                'Metric': [],
                'Value': []
            }
            
            # Add all metrics
            metrics_data['Metric'].append('Total Alerts')
            metrics_data['Value'].append(summary['total'])
            
            # Severity breakdown
            for sev, count in summary['by_severity'].items():
                metrics_data['Metric'].append(f'Severity: {sev.capitalize()}')
                metrics_data['Value'].append(count)
            
            # Status breakdown
            for status, count in summary['by_status'].items():
                metrics_data['Metric'].append(f'Status: {status.replace("_", " ").title()}')
                metrics_data['Value'].append(count)
            
            # Rule breakdown
            for rule, count in summary['by_rule'].items():
                metrics_data['Metric'].append(f'Rule: {rule.replace("_", " ").title()}')
                metrics_data['Value'].append(count)
            
            # Users
            metrics_data['Metric'].append('Unique Affected Users')
            metrics_data['Value'].append(len(summary['affected_users']))
            
            df = pd.DataFrame(metrics_data)
            
            # Export
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'detailed_metrics_{timestamp}.csv'
            filepath = output_dir / filename
            
            df.to_csv(filepath, index=False)
            
            st.success(f"✅ Exported to: `{filepath}`")
            st.dataframe(df, use_container_width=True, hide_index=True)
        
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

