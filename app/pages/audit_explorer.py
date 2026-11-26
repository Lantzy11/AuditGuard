"""
Audit Log Explorer Page

Upload, validate, and inspect audit log files.
"""

import streamlit as st
import pandas as pd
import io
from app.utils.session import get_current_user, set_audit_data, get_audit_data, get_alert_manager, get_detection_config
from app.utils.auth import Permission, has_permission
from app.utils.styling import render_page_header
from src.data import load_audit_log
from src.detection import run_detection


def render_audit_explorer():
    """Render audit log explorer page"""
    
    render_page_header(
        "Audit Log Explorer",
        "Upload, validate, and analyze audit log data"
    )
    
    user = get_current_user()
    
    # Upload section
    if has_permission(user, Permission.UPLOAD_AUDIT_LOGS):
        render_upload_section()
    
    # Current data section
    render_current_data_section(user)


def render_upload_section():
    """Render file upload section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📤 Upload Audit Log</h3>', unsafe_allow_html=True)
    
    st.info("""
    **📋 CSV Requirements:**
    - Required columns: `username`, `timestamp`, `action`, `resource`
    - Timestamp format: `YYYY-MM-DD HH:MM:SS`
    - Column names are case-insensitive
    - Variations like `user_name`, `user`, `time` are automatically mapped
    """)
    
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        key="audit_upload"
    )
    
    if uploaded_file is not None:
        process_uploaded_file(uploaded_file)
    
    st.markdown('</div>', unsafe_allow_html=True)


def process_uploaded_file(uploaded_file):
    """Process uploaded audit log file"""
    
    try:
        # Read file
        with st.spinner("Validating audit log..."):
            # Convert uploaded file to string IO for loader
            string_data = io.StringIO(uploaded_file.getvalue().decode('utf-8'))
            
            # Use Phase 1 loader
            result = load_audit_log(string_data)
        
        # Display results
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">✅ Validation Results</h3>', unsafe_allow_html=True)
        
        if result['valid']:
            st.success(f"✅ Validation successful: {result['statistics']['valid_records']} valid records")
            
            # Show statistics
            stats = result['statistics']
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Records", stats['total_records'])
            with col2:
                st.metric("Valid Records", stats['valid_records'])
            with col3:
                st.metric("Invalid Records", stats['invalid_records'])
            with col4:
                # columns_mapped is a dict, display the count instead
                columns_mapped = stats.get('columns_mapped', {})
                st.metric("Columns Mapped", len(columns_mapped))
            
            # Store in session
            set_audit_data(result['valid_records'], result)
            
            # Preview valid data
            with st.expander("📊 Preview Valid Records", expanded=False):
                st.dataframe(result['valid_records'].head(20), use_container_width=True)
            
            # Show invalid records if any
            if stats['invalid_records'] > 0:
                with st.expander(f"⚠️ Invalid Records ({stats['invalid_records']})", expanded=False):
                    if not result['invalid_records'].empty:
                        st.dataframe(result['invalid_records'], use_container_width=True)
                        
                        # Show validation messages
                        if result['messages']:
                            st.markdown("**Validation Messages:**")
                            for msg in result['messages']:
                                if msg['level'] == 'error':
                                    st.error(msg['message'])
                                elif msg['level'] == 'warning':
                                    st.warning(msg['message'])
        
        else:
            st.error("❌ Validation failed")
            
            # Show error messages
            if result['messages']:
                for msg in result['messages']:
                    if msg['level'] == 'error':
                        st.error(msg['message'])
                    elif msg['level'] == 'warning':
                        st.warning(msg['message'])
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")


def render_current_data_section(user):
    """Render current audit data section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">📊 Current Audit Data</h3>', unsafe_allow_html=True)
    
    audit_data = get_audit_data()
    
    if audit_data is None or audit_data.empty:
        st.info("No audit data loaded. Upload a CSV file to begin.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Data summary
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Records", len(audit_data))
    
    with col2:
        unique_users = audit_data['username'].nunique()
        st.metric("Unique Users", unique_users)
    
    with col3:
        date_range = (audit_data['timestamp'].max() - audit_data['timestamp'].min()).days
        st.metric("Date Range (days)", date_range)
    
    with col4:
        unique_actions = audit_data['action'].nunique()
        st.metric("Unique Actions", unique_actions)
    
    # Data exploration tabs
    tab1, tab2, tab3 = st.tabs(["📋 Data View", "📊 Statistics", "🔍 Search"])
    
    with tab1:
        render_data_view(audit_data)
    
    with tab2:
        render_statistics(audit_data)
    
    with tab3:
        render_data_search(audit_data)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detection section
    if has_permission(user, Permission.RUN_DETECTION):
        render_detection_section(audit_data)


def render_data_view(audit_data):
    """Render data view tab"""
    
    st.markdown("### Audit Records")
    
    # Pagination
    page_size = st.select_slider("Records per page", options=[10, 25, 50, 100, 250], value=25)
    total_pages = (len(audit_data) + page_size - 1) // page_size
    page = st.number_input("Page", min_value=1, max_value=max(1, total_pages), value=1)
    
    start_idx = (page - 1) * page_size
    end_idx = min(start_idx + page_size, len(audit_data))
    
    st.markdown(f"Showing records {start_idx + 1} to {end_idx} of {len(audit_data)}")
    
    page_data = audit_data.iloc[start_idx:end_idx].copy()
    
    # Format timestamp for display
    if 'timestamp' in page_data.columns:
        page_data['timestamp'] = pd.to_datetime(page_data['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    st.dataframe(page_data, use_container_width=True, hide_index=True)


def render_statistics(audit_data):
    """Render statistics tab"""
    
    st.markdown("### Data Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Top Users")
        top_users = audit_data['username'].value_counts().head(10)
        st.dataframe(
            pd.DataFrame({'Username': top_users.index, 'Count': top_users.values}),
            use_container_width=True,
            hide_index=True
        )
    
    with col2:
        st.markdown("#### Top Actions")
        top_actions = audit_data['action'].value_counts().head(10)
        st.dataframe(
            pd.DataFrame({'Action': top_actions.index, 'Count': top_actions.values}),
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("#### Top Resources")
    top_resources = audit_data['resource'].value_counts().head(10)
    st.dataframe(
        pd.DataFrame({'Resource': top_resources.index, 'Count': top_resources.values}),
        use_container_width=True,
        hide_index=True
    )


def render_data_search(audit_data):
    """Render data search tab"""
    
    st.markdown("### Search Audit Records")
    
    col1, col2 = st.columns(2)
    
    with col1:
        search_username = st.text_input("Username", key="search_username")
    
    with col2:
        search_action = st.text_input("Action", key="search_action")
    
    search_resource = st.text_input("Resource", key="search_resource")
    
    # Apply filters
    filtered_data = audit_data.copy()
    
    if search_username:
        filtered_data = filtered_data[
            filtered_data['username'].str.contains(search_username, case=False, na=False)
        ]
    
    if search_action:
        filtered_data = filtered_data[
            filtered_data['action'].str.contains(search_action, case=False, na=False)
        ]
    
    if search_resource:
        filtered_data = filtered_data[
            filtered_data['resource'].str.contains(search_resource, case=False, na=False)
        ]
    
    st.markdown(f"**Found {len(filtered_data)} record(s)**")
    
    if not filtered_data.empty:
        # Format timestamp
        display_data = filtered_data.copy()
        if 'timestamp' in display_data.columns:
            display_data['timestamp'] = pd.to_datetime(display_data['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        st.dataframe(display_data.head(100), use_container_width=True, hide_index=True)
        
        if len(filtered_data) > 100:
            st.info(f"Showing first 100 of {len(filtered_data)} results")


def render_detection_section(audit_data):
    """Render detection execution section"""
    
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="margin: 0 0 1rem 0; color: #1A202C; font-size: 1.125rem; font-weight: 600;">🔍 Run Threat Detection</h3>', unsafe_allow_html=True)
    
    st.info("""
    Run the detection engine on the loaded audit data to generate alerts.
    This will analyze the data using configured detection rules and add
    new alerts to the Alert Management system.
    """)
    
    config = get_detection_config()
    
    # Show enabled rules
    enabled_rules = [rule for rule, settings in config.items() 
                    if settings.get('enabled', False)]
    
    st.markdown(f"**Enabled Rules ({len(enabled_rules)}):**")
    for rule in enabled_rules:
        st.markdown(f"- {rule.replace('_', ' ').title()}")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("▶️ Run Detection", type="primary", use_container_width=True):
            run_detection_engine(audit_data)
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("*This may take a moment for large datasets*")
    
    st.markdown('</div>', unsafe_allow_html=True)


def run_detection_engine(audit_data):
    """Execute detection engine on audit data"""
    
    with st.spinner("Running detection engine..."):
        try:
            # Get current config
            config = get_detection_config()
            
            # Run detection (Phase 2)
            alerts = run_detection(audit_data, config)
            
            # Add to alert manager (Phase 3)
            alert_manager = get_alert_manager()
            added_count = alert_manager.add_alerts(alerts)
            
            st.success(f"✅ Detection complete! Generated {len(alerts)} alert(s), {added_count} new.")
            
            # Show summary
            if alerts:
                st.markdown("#### Detection Summary")
                
                # Count by severity
                severity_counts = {}
                for alert in alerts:
                    sev = alert['severity']
                    severity_counts[sev] = severity_counts.get(sev, 0) + 1
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("High Severity", severity_counts.get('high', 0))
                with col2:
                    st.metric("Medium Severity", severity_counts.get('medium', 0))
                with col3:
                    st.metric("Low Severity", severity_counts.get('low', 0))
                
                st.info("Navigate to 'Alert Management' to review and investigate alerts.")
        
        except Exception as e:
            st.error(f"Detection error: {str(e)}")
            st.exception(e)
