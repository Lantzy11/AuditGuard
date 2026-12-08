"""
Application Styling and CSS

Professional enterprise-style security monitoring dashboard design.
Enhanced for polished SaaS cybersecurity application.
"""

import streamlit as st


def apply_custom_css():
    """Apply custom CSS for enterprise dashboard look"""
    
    st.markdown("""
    <style>
    /* Enterprise SaaS Color System */
    :root {
        --primary-dark: #142B49;
        --secondary-navy: #203F65;
        --accent-blue: #3285D1;
        --background-gray: #F2F5F9;
        --surface-white: #FFFFFF;
        --text-primary: #1A202C;
        --text-secondary: #4A5568;
        --text-muted: #718096;
        --border-light: #E2E8F0;
        --success: #10B981;
        --warning: #F59E0B;
        --error: #EF4444;
        --info: #3B82F6;
    }
    
    /* Global Styles */
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
    }
    
    /* Main container */
    .main {
        background-color: var(--background-gray);
        padding: 0 !important;
    }
    
    .block-container {
        padding: 2rem 3rem !important;
        max-width: 1400px;
    }
    
    /* Sidebar - Dark Navy Theme */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--primary-dark) 0%, var(--secondary-navy) 100%);
        padding-top: 1rem;
        display: block !important;  /* Ensure sidebar is visible when rendered */
        visibility: visible !important;
    }
    
    /* Make sidebar collapse button MORE VISIBLE */
    [data-testid="stSidebar"] [data-testid="collapsedControl"] {
        background: var(--accent-blue) !important;
        color: white !important;
        border-radius: 0 8px 8px 0 !important;
        padding: 1rem 0.5rem !important;
        font-size: 1.5rem !important;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.3) !important;
        z-index: 999999 !important;
    }
    
    /* Style the collapsed sidebar button (when sidebar is hidden) */
    button[kind="header"] {
        background: var(--accent-blue) !important;
        color: white !important;
        border-radius: 0 8px 8px 0 !important;
        padding: 1rem 0.75rem !important;
        font-size: 1.5rem !important;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.3) !important;
        position: fixed !important;
        left: 0 !important;
        top: 4rem !important;
        z-index: 999999 !important;
        border: none !important;
    }
    
    button[kind="header"]:hover {
        background: var(--primary-dark) !important;
        transform: scale(1.1) !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background: transparent;
    }
    
    /* CRITICAL: Remove ALL excessive spacing in sidebar */
    [data-testid="stSidebar"] .element-container {
        margin-bottom: 0 !important;
        padding-bottom: 0 !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
    }
    
    /* Sidebar Text */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] .stMarkdown {
        color: rgba(255, 255, 255, 0.95) !important;
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: white !important;
        font-weight: 600;
    }
    
    /* Navigation Buttons - Aggressive spacing control */
    [data-testid="stSidebar"] .stButton {
        margin-top: 0 !important;
        margin-bottom: 0.5rem !important;
        padding: 0 !important;
    }
    
    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        text-align: left;
        padding: 0.625rem 1rem !important;
        margin: 0 !important;
        background: rgba(255, 255, 255, 0.1);
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        font-weight: 500;
        font-size: 0.9375rem;
        transition: all 0.2s ease;
        height: 44px !important;
        min-height: 44px !important;
        max-height: 44px !important;
        line-height: 44px !important;
    }
    
    [data-testid="stSidebar"] .stButton > button:hover {
        background: var(--accent-blue);
        border-color: var(--accent-blue);
        transform: translateX(4px);
    }
    
    /* Remove gap from button parent containers */
    [data-testid="stSidebar"] div:has(> .stButton) {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }
    
    /* Page Header */
    .page-header {
        background: var(--surface-white);
        padding: 1.5rem 2rem;
        margin: -2rem -3rem 2rem -3rem;
        border-bottom: 1px solid var(--border-light);
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    
    .page-title {
        font-size: 1.75rem;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0;
    }
    
    .page-subtitle {
        font-size: 0.95rem;
        color: var(--text-secondary);
        margin-top: 0.25rem;
    }
    
    /* Content Cards */
    .content-card {
        background: var(--surface-white);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border: 1px solid var(--border-light);
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    
    /* Metric Cards */
    .metric-card {
        background: var(--surface-white);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--border-light);
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        transition: all 0.2s ease;
    }
    
    .metric-card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
    }
    
    .metric-label {
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--text-primary);
        line-height: 1;
    }
    
    .metric-change {
        font-size: 0.875rem;
        margin-top: 0.5rem;
    }
    
    /* Severity Badges */
    .severity-critical {
        background: linear-gradient(135deg, #DC2626 0%, #991B1B 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        box-shadow: 0 2px 4px rgba(220, 38, 38, 0.3);
    }
    
    .severity-high {
        background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        box-shadow: 0 2px 4px rgba(239, 68, 68, 0.3);
    }
    
    .severity-medium {
        background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3);
    }
    
    .severity-low {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
    }
    
    /* Status Badges */
    .status-new {
        background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
    }
    
    .status-under-review {
        background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
    }
    
    .status-resolved {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        color: white;
        padding: 0.375rem 0.875rem;
        border-radius: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: var(--accent-blue);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.625rem 1.5rem;
        font-weight: 600;
        font-size: 0.9375rem;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(50, 133, 209, 0.2);
    }
    
    .stButton > button:hover {
        background: #2670BA;
        box-shadow: 0 4px 12px rgba(50, 133, 209, 0.3);
        transform: translateY(-1px);
    }
    
    .stButton > button[kind="primary"] {
        background: var(--accent-blue);
    }
    
    .stButton > button[kind="secondary"] {
        background: var(--secondary-navy);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stTextArea > div > div > textarea {
        border-radius: 8px;
        border: 1px solid var(--border-light);
        padding: 0.625rem 1rem;
        font-size: 0.9375rem;
        transition: border-color 0.2s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--accent-blue);
        box-shadow: 0 0 0 3px rgba(50, 133, 209, 0.1);
    }
    
    /* Tables */
    .dataframe {
        border: none !important;
        border-radius: 8px;
        overflow: hidden;
    }
    
    .dataframe thead tr th {
        background: var(--background-gray) !important;
        color: var(--text-primary) !important;
        font-weight: 600 !important;
        font-size: 0.875rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        padding: 1rem !important;
        border: none !important;
    }
    
    .dataframe tbody tr td {
        padding: 0.875rem 1rem !important;
        border-bottom: 1px solid var(--border-light) !important;
        font-size: 0.9375rem;
    }
    
    .dataframe tbody tr:hover {
        background: var(--background-gray) !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: transparent;
        border-bottom: 2px solid var(--border-light);
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1.5rem;
        background: transparent;
        border: none;
        color: var(--text-secondary);
        font-weight: 600;
        border-radius: 8px 8px 0 0;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(50, 133, 209, 0.05);
        color: var(--accent-blue);
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--surface-white);
        color: var(--accent-blue);
        border-bottom: 3px solid var(--accent-blue);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: var(--background-gray);
        border-radius: 8px;
        padding: 0.875rem 1.25rem;
        font-weight: 600;
        color: var(--text-primary);
        border: 1px solid var(--border-light);
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(50, 133, 209, 0.05);
        border-color: var(--accent-blue);
    }
    
    /* Alert Messages */
    .stAlert {
        border-radius: 8px;
        border: none;
        padding: 1rem 1.25rem;
    }
    
    /* Success */
    div[data-baseweb="notification"][kind="success"] {
        background: #ECFDF5;
        border-left: 4px solid var(--success);
    }
    
    /* Info */
    div[data-baseweb="notification"][kind="info"] {
        background: #EFF6FF;
        border-left: 4px solid var(--info);
    }
    
    /* Warning */
    div[data-baseweb="notification"][kind="warning"] {
        background: #FFFBEB;
        border-left: 4px solid var(--warning);
    }
    
    /* Error */
    div[data-baseweb="notification"][kind="error"] {
        background: #FEF2F2;
        border-left: 4px solid var(--error);
    }
    
    /* Metrics from Streamlit */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Empty State */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        background: var(--surface-white);
        border-radius: 12px;
        border: 2px dashed var(--border-light);
    }
    
    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        opacity: 0.4;
    }
    
    .empty-state-text {
        font-size: 1.125rem;
        color: var(--text-secondary);
        margin-bottom: 0.5rem;
        font-weight: 500;
    }
    
    .empty-state-subtext {
        font-size: 0.9375rem;
        color: var(--text-muted);
    }
    
    /* User Info Badge */
    .user-badge {
        background: rgba(255, 255, 255, 0.15);
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .user-name {
        font-size: 0.9375rem;
        font-weight: 600;
        color: white;
        margin-bottom: 0.25rem;
    }
    
    .user-role {
        font-size: 0.75rem;
        color: rgba(255, 255, 255, 0.8);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* File Uploader */
    [data-testid="stFileUploader"] {
        background: var(--surface-white);
        border: 2px dashed var(--border-light);
        border-radius: 12px;
        padding: 2rem;
        transition: all 0.2s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: var(--accent-blue);
        background: rgba(50, 133, 209, 0.02);
    }
    
    /* Slider */
    .stSlider > div > div > div {
        background: var(--accent-blue);
    }
    
    /* Plotly Charts */
    .js-plotly-plot {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Login Page Specific */
    .login-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        background: linear-gradient(135deg, var(--primary-dark) 0%, var(--secondary-navy) 100%);
    }
    
    .login-card {
        background: var(--surface-white);
        border-radius: 16px;
        padding: 3rem;
        max-width: 480px;
        width: 100%;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    }
    
    .login-logo {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .login-title {
        font-size: 2rem;
        font-weight: 700;
        color: var(--primary-dark);
        margin-bottom: 0.5rem;
    }
    
    .login-subtitle {
        font-size: 1rem;
        color: var(--text-secondary);
        margin-bottom: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str = ""):
    """
    Render professional page header.
    
    Args:
        title: Page title
        subtitle: Optional subtitle/description
    """
    st.markdown(f"""
    <div class="page-header">
        <h1 class="page-title">{title}</h1>
        {f'<p class="page-subtitle">{subtitle}</p>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)


def render_severity_badge(severity: str) -> str:
    """
    Render severity badge HTML with icon.
    
    Args:
        severity: Severity level (critical, high, medium, low)
        
    Returns:
        HTML string for severity badge
    """
    severity_lower = severity.lower()
    icons = {
        'critical': '🔴',
        'high': '⚠️',
        'medium': '⚡',
        'low': 'ℹ️'
    }
    icon = icons.get(severity_lower, '•')
    return f'<span class="severity-{severity_lower}">{icon} {severity.upper()}</span>'


def render_status_badge(status: str) -> str:
    """
    Render status badge HTML with icon.
    
    Args:
        status: Status value (new, under_review, resolved)
        
    Returns:
        HTML string for status badge
    """
    status_normalized = status.replace('_', '-')
    status_display = status.replace('_', ' ').title()
    icons = {
        'new': '🔵',
        'under-review': '🟡',
        'resolved': '🟢'
    }
    icon = icons.get(status_normalized, '•')
    return f'<span class="status-{status_normalized}">{icon} {status_display}</span>'


def render_metric_card(title: str, value: str, icon: str = "📊") -> str:
    """
    Render metric card HTML.
    
    Args:
        title: Metric title
        value: Metric value
        icon: Icon emoji
        
    Returns:
        HTML string for metric card
    """
    return f"""
    <div class="metric-card">
        <div style="font-size: 2em; margin-bottom: 10px;">{icon}</div>
        <div style="font-size: 2.5em; font-weight: 600; color: #1e3a5f; margin-bottom: 5px;">{value}</div>
        <div style="font-size: 0.9em; color: #718096; font-weight: 500;">{title}</div>
    </div>
    """


def render_empty_state(message: str, icon: str = "📭") -> str:
    """
    Render empty state HTML.
    
    Args:
        message: Empty state message
        icon: Icon emoji
        
    Returns:
        HTML string for empty state
    """
    return f"""
    <div class="empty-state">
        <div class="empty-state-icon">{icon}</div>
        <p style="font-size: 1.2em; margin-bottom: 0.5rem;">{message}</p>
    </div>
    """
