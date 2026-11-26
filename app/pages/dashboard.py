"""
Dashboard Page

Professional overview dashboard with metrics and visualizations.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from app.utils.session import get_alert_manager, has_audit_data
from app.utils.styling import render_page_header, render_severity_badge, render_status_badge


def render_dashboard():
    """Render professional dashboard with real metrics"""
    
    # Page header
    render_page_header(
        "Dashboard",
        "Security monitoring overview and threat intelligence"
    )
    
    alert_manager = get_alert_manager()
    
    # Check if we have data
    if alert_manager.get_alert_count() == 0:
        render_empty_dashboard()
        return
    
    # Get all alerts and calculate metrics
    alerts = alert_manager.get_all_alerts()
    summary = alert_manager.get_alert_summary()
    
    # Top metrics row
    render_metrics_overview(alerts, summary)
    
    st.markdown("<div style='margin-top: 2rem;'>", unsafe_allow_html=True)
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        render_severity_distribution(summary)
    
    with col2:
        render_status_distribution(summary)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Second charts row
    col3, col4 = st.columns(2)
    
    with col3:
        render_rule_distribution(summary)
    
    with col4:
        render_timeline_chart(alerts)
    
    # Recent alerts table
    st.markdown("<div style='margin-top: 2rem;'>", unsafe_allow_html=True)
    render_recent_alerts(alerts)
    st.markdown("</div>", unsafe_allow_html=True)


def render_metrics_overview(alerts, summary):
    """Render top-level metrics"""
    
    # Calculate metrics
    total_alerts = len(alerts)
    high_severity = summary['by_severity'].get('high', 0)
    new_alerts = summary['by_status'].get('new', 0)
    under_review = summary['by_status'].get('under_review', 0)
    resolved = summary['by_status'].get('resolved', 0)
    
    # Unique users affected
    unique_users = len(set(alert['username'] for alert in alerts))
    
    # Create metric cards
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Alerts</div>
            <div class="metric-value">{total_alerts}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 3px solid #EF4444;">
            <div class="metric-label">High Severity</div>
            <div class="metric-value" style="color: #EF4444;">{high_severity}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 3px solid #3B82F6;">
            <div class="metric-label">New</div>
            <div class="metric-value" style="color: #3B82F6;">{new_alerts}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 3px solid #F59E0B;">
            <div class="metric-label">Under Review</div>
            <div class="metric-value" style="color: #F59E0B;">{under_review}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 3px solid #10B981;">
            <div class="metric-label">Resolved</div>
            <div class="metric-value" style="color: #10B981;">{resolved}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Affected Users</div>
            <div class="metric-value">{unique_users}</div>
        </div>
        """, unsafe_allow_html=True)


def render_severity_distribution(summary):
    """Render severity distribution chart"""
    
    st.markdown("""
    <div class="content-card">
        <h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">
            Alert Severity Distribution
        </h3>
    """, unsafe_allow_html=True)
    
    severity_data = summary['by_severity']
    
    if severity_data:
        df = pd.DataFrame([
            {'Severity': 'High', 'Count': severity_data.get('high', 0), 'Color': '#EF4444'},
            {'Severity': 'Medium', 'Count': severity_data.get('medium', 0), 'Color': '#F59E0B'},
            {'Severity': 'Low', 'Count': severity_data.get('low', 0), 'Color': '#10B981'}
        ])
        
        fig = go.Figure(data=[go.Pie(
            labels=df['Severity'],
            values=df['Count'],
            hole=0.5,
            marker=dict(colors=df['Color']),
            textinfo='label+percent',
            textfont=dict(size=14, family='Arial, sans-serif'),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            showlegend=True,
            height=300,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Arial, sans-serif', size=12, color='#4A5568')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="severity_chart")
    else:
        st.info("No severity data available")
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_status_distribution(summary):
    """Render status distribution chart"""
    
    st.markdown("""
    <div class="content-card">
        <h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">
            Alert Status Distribution
        </h3>
    """, unsafe_allow_html=True)
    
    status_data = summary['by_status']
    
    if status_data:
        df = pd.DataFrame([
            {'Status': 'New', 'Count': status_data.get('new', 0), 'Color': '#3B82F6'},
            {'Status': 'Under Review', 'Count': status_data.get('under_review', 0), 'Color': '#F59E0B'},
            {'Status': 'Resolved', 'Count': status_data.get('resolved', 0), 'Color': '#10B981'}
        ])
        
        fig = px.bar(
            df,
            x='Status',
            y='Count',
            color='Status',
            color_discrete_map={'New': '#3B82F6', 'Under Review': '#F59E0B', 'Resolved': '#10B981'}
        )
        
        fig.update_layout(
            showlegend=False,
            height=300,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(title='', tickfont=dict(size=12, color='#4A5568')),
            yaxis=dict(title='Count', titlefont=dict(size=12, color='#4A5568'), tickfont=dict(size=12, color='#4A5568')),
            font=dict(family='Arial, sans-serif')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="status_chart")
    else:
        st.info("No status data available")
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_rule_distribution(summary):
    """Render detection rule distribution"""
    
    st.markdown("""
    <div class="content-card">
        <h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">
            Detection Rule Distribution
        </h3>
    """, unsafe_allow_html=True)
    
    rule_data = summary['by_rule']
    
    if rule_data:
        df = pd.DataFrame([
            {'Rule': rule.replace('_', ' ').title(), 'Count': count}
            for rule, count in rule_data.items()
        ]).sort_values('Count', ascending=True)
        
        fig = px.bar(
            df,
            x='Count',
            y='Rule',
            orientation='h',
            color='Count',
            color_continuous_scale='Blues'
        )
        
        fig.update_layout(
            showlegend=False,
            height=300,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(title='Count', titlefont=dict(size=12, color='#4A5568'), tickfont=dict(size=12, color='#4A5568')),
            yaxis=dict(title='', tickfont=dict(size=12, color='#4A5568')),
            font=dict(family='Arial, sans-serif'),
            coloraxis_showscale=False
        )
        
        st.plotly_chart(fig, use_container_width=True, key="rule_chart")
    else:
        st.info("No rule data available")
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_timeline_chart(alerts):
    """Render alert timeline"""
    
    st.markdown("""
    <div class="content-card">
        <h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">
            Alert Timeline
        </h3>
    """, unsafe_allow_html=True)
    
    if alerts:
        # Convert to DataFrame
        df = pd.DataFrame(alerts)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        # Count by date
        daily_counts = df.groupby('date').size().reset_index(name='count')
        daily_counts['date'] = pd.to_datetime(daily_counts['date'])
        
        fig = px.line(
            daily_counts,
            x='date',
            y='count',
            markers=True
        )
        
        fig.update_traces(
            line=dict(color='#3285D1', width=3),
            marker=dict(size=8, color='#3285D1')
        )
        
        fig.update_layout(
            height=300,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(title='Date', titlefont=dict(size=12, color='#4A5568'), tickfont=dict(size=12, color='#4A5568')),
            yaxis=dict(title='Alerts', titlefont=dict(size=12, color='#4A5568'), tickfont=dict(size=12, color='#4A5568')),
            font=dict(family='Arial, sans-serif'),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True, key="timeline_chart")
    else:
        st.info("No timeline data available")
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_recent_alerts(alerts):
    """Render recent alerts table"""
    
    st.markdown("""
    <div class="content-card">
        <h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">
            Recent Alerts
        </h3>
    """, unsafe_allow_html=True)
    
    if alerts:
        # Get most recent 10 alerts
        recent = sorted(alerts, key=lambda x: x['timestamp'], reverse=True)[:10]
        
        # Create display dataframe
        display_data = []
        for alert in recent:
            ts = pd.to_datetime(alert['timestamp'])
            display_data.append({
                'Time': ts.strftime('%Y-%m-%d %H:%M'),
                'User': alert['username'],
                'Rule': alert['rule_name'].replace('_', ' ').title(),
                'Severity': alert['severity'].upper(),
                'Status': alert['status'].replace('_', ' ').title(),
                'Description': alert['description'][:60] + '...' if len(alert['description']) > 60 else alert['description']
            })
        
        df = pd.DataFrame(display_data)
        
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        st.markdown("""
        <div style="margin-top: 1rem; text-align: center;">
            <p style="color: #718096; font-size: 0.875rem;">
                Navigate to <strong>Alert Management</strong> to view all alerts and details
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("No alerts to display")
    
    st.markdown("</div>", unsafe_allow_html=True)


def render_empty_dashboard():
    """Render empty state when no alerts"""
    
    st.markdown("""
    <div class="empty-state">
        <div class="empty-state-icon">📊</div>
        <div class="empty-state-text">No Alert Data Available</div>
        <div class="empty-state-subtext">Upload audit logs and run detection to populate the dashboard</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin-top: 2rem;'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style="background: white; padding: 2rem; border-radius: 12px; border: 1px solid #E2E8F0;">
            <h3 style="color: #1A202C; margin-bottom: 1rem;">Getting Started</h3>
            <ol style="color: #4A5568; line-height: 1.8;">
                <li>Navigate to <strong>Audit Log Explorer</strong></li>
                <li>Upload a CSV audit log file</li>
                <li>Review validation results</li>
                <li>Click <strong>Run Detection</strong></li>
                <li>Return to Dashboard to view metrics</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
