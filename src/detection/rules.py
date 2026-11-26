"""
Detection rules for AuditGuard insider threat detection.

Each detection rule is implemented as an independent function that:
1. Analyzes a validated DataFrame from Phase 1
2. Applies rule-specific logic
3. Returns a list of alert dictionaries

All rules use configuration from config.py for thresholds and parameters.
"""

import pandas as pd
import hashlib
from datetime import timedelta
from typing import List, Dict, Any


def _validate_dataframe(df: pd.DataFrame) -> None:
    """
    Validate that DataFrame has required columns.
    
    Args:
        df: DataFrame to validate
        
    Raises:
        ValueError: If required columns are missing
    """
    required_columns = ['username', 'timestamp', 'action', 'resource']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        raise ValueError(f"DataFrame missing required columns: {missing_columns}")


def _generate_alert_id(rule_name: str, username: str, timestamp: pd.Timestamp, event_count: int = 1) -> str:
    """
    Generate deterministic alert ID based on rule, user, timestamp, and event count.
    
    Used for bulk/atypical download alerts where event_count distinguishes alert groups.
    
    Args:
        rule_name: Name of the detection rule
        username: Affected username
        timestamp: Alert timestamp (rounded to minute)
        event_count: Number of events (for deduplication)
        
    Returns:
        16-character hexadecimal alert ID
    """
    # Round timestamp to minute for consistency
    timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M')
    key_string = f"{rule_name}:{username}:{timestamp_str}:{event_count}"
    return hashlib.sha256(key_string.encode()).hexdigest()[:16]


def _generate_event_alert_id(rule_name: str, event: pd.Series) -> str:
    """
    Generate deterministic alert ID based on complete event details.
    
    Used for individual event alerts (unusual hours, policy violations) where each
    audit event should produce a distinct alert even if timestamps are identical.
    
    Args:
        rule_name: Name of the detection rule
        event: Complete event record with username, timestamp, action, resource
        
    Returns:
        16-character hexadecimal alert ID
    """
    # Include full timestamp precision (to the second)
    timestamp_str = event['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
    
    # Create fingerprint including all event details
    key_string = f"{rule_name}:{event['username']}:{timestamp_str}:{event['action']}:{event['resource']}"
    
    return hashlib.sha256(key_string.encode()).hexdigest()[:16]


def _generate_bulk_alert_id(rule_name: str, username: str, events: pd.DataFrame) -> str:
    """
    Generate deterministic alert ID for bulk detection alerts.
    
    Creates ID based on fingerprint of all supporting events to ensure different
    event groups produce different IDs.
    
    Args:
        rule_name: Name of the detection rule
        username: Affected username
        events: DataFrame of all supporting events
        
    Returns:
        16-character hexadecimal alert ID
    """
    # Use window start time and event count
    window_start = events['timestamp'].min().strftime('%Y-%m-%d %H:%M:%S')
    event_count = len(events)
    
    # Create fingerprint of event group
    # Include first and last event for additional uniqueness
    first_resource = events.iloc[0]['resource']
    last_resource = events.iloc[-1]['resource']
    
    key_string = f"{rule_name}:{username}:{window_start}:{event_count}:{first_resource}:{last_resource}"
    
    return hashlib.sha256(key_string.encode()).hexdigest()[:16]


def _matches_restricted_pattern(resource: str, pattern: str) -> bool:
    """
    Check if resource matches a restricted pattern.
    Supports wildcard '*' at end of pattern for prefix matching.
    
    Args:
        resource: Resource path to check
        pattern: Pattern to match (supports /* wildcard)
        
    Returns:
        True if resource matches pattern
        
    Examples:
        >>> _matches_restricted_pattern('/files/confidential/report.pdf', '/files/confidential/*')
        True
        >>> _matches_restricted_pattern('/files/confidentiality/report.pdf', '/files/confidential/*')
        False
        >>> _matches_restricted_pattern('/database/hr_records', '/database/hr_records')
        True
    """
    resource = resource.lower()
    pattern = pattern.lower()
    
    if pattern.endswith('/*'):
        # Prefix match: pattern /files/confidential/* matches /files/confidential/xxx
        prefix = pattern[:-2]  # Remove /*
        # Ensure resource starts with prefix + '/' to avoid partial matches
        return resource.startswith(prefix + '/')
    else:
        # Exact match
        return resource == pattern


def detect_unusual_hours(df: pd.DataFrame, config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Detect activity during configured unusual hours.
    
    Args:
        df: Validated DataFrame with audit log data
        config: Detection configuration dictionary
        
    Returns:
        List of alert dictionaries
    """
    if df.empty:
        return []
    
    _validate_dataframe(df)
    
    rule_config = config['unusual_hours']
    
    if not rule_config['enabled']:
        return []
    
    start_hour = rule_config['start_hour']
    end_hour = rule_config['end_hour']
    severity = rule_config['severity']
    
    alerts = []
    
    # Ensure timestamp is datetime type
    if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Filter events during unusual hours
    # Unusual hours wrap around midnight: 22:00 (10 PM) to 05:00 (5 AM)
    df['hour'] = df['timestamp'].dt.hour
    
    if start_hour > end_hour:
        # Wraps around midnight (e.g., 22 to 5)
        unusual_events = df[(df['hour'] >= start_hour) | (df['hour'] < end_hour)]
    else:
        # Same day range (e.g., 1 to 5)
        unusual_events = df[(df['hour'] >= start_hour) & (df['hour'] < end_hour)]
    
    # Create one alert per unusual event
    for _, event in unusual_events.iterrows():
        alert_id = _generate_event_alert_id('unusual_hours', event)
        
        alert = {
            'alert_id': alert_id,
            'rule_name': 'unusual_hours',
            'severity': severity,
            'username': event['username'],
            'timestamp': event['timestamp'],
            'description': (
                f"User {event['username']} accessed system at {event['timestamp'].strftime('%H:%M:%S')} "
                f"(outside business hours: {start_hour:02d}:00-{end_hour:02d}:00)"
            ),
            'details': {
                'event_hour': int(event['hour']),
                'unusual_window': f"{start_hour:02d}:00-{end_hour:02d}:00",
                'action': event['action'],
                'resource': event['resource']
            },
            'events': [
                {
                    'username': event['username'],
                    'timestamp': event['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                    'action': event['action'],
                    'resource': event['resource']
                }
            ]
        }
        
        alerts.append(alert)
    
    return alerts


def detect_bulk_access(df: pd.DataFrame, config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Detect bulk file access using rolling time windows.
    
    Uses sliding window algorithm to identify continuous bursts of activity.
    Generates one alert per continuous activity period per user.
    
    Args:
        df: Validated DataFrame with audit log data
        config: Detection configuration dictionary
        
    Returns:
        List of alert dictionaries
    """
    if df.empty:
        return []
    
    _validate_dataframe(df)
    
    rule_config = config['bulk_access']
    
    if not rule_config['enabled']:
        return []
    
    threshold = rule_config['threshold']
    window_minutes = rule_config['window_minutes']
    severity = rule_config['severity']
    
    alerts = []
    
    # Ensure timestamp is datetime type
    if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Filter only file_access events
    access_events = df[df['action'] == 'file_access'].copy()
    
    if access_events.empty:
        return []
    
    # Group by username
    for username, user_events in access_events.groupby('username'):
        # Sort by timestamp
        user_events = user_events.sort_values('timestamp').reset_index(drop=True)
        
        i = 0
        while i < len(user_events):
            window_start = user_events.loc[i, 'timestamp']
            window_end = window_start + timedelta(minutes=window_minutes)
            
            # Find all events in this window
            window_mask = (user_events['timestamp'] >= window_start) & (user_events['timestamp'] < window_end)
            window_events = user_events[window_mask]
            
            # Check if threshold exceeded
            if len(window_events) > threshold:
                # Create alert with fingerprint of event group
                alert_id = _generate_bulk_alert_id('bulk_access', username, window_events)
                
                # Get unique resources
                unique_resources = window_events['resource'].nunique()
                
                alert = {
                    'alert_id': alert_id,
                    'rule_name': 'bulk_access',
                    'severity': severity,
                    'username': username,
                    'timestamp': window_start,
                    'description': (
                        f"User {username} performed {len(window_events)} file access operations "
                        f"in {window_minutes} minutes (threshold: {threshold})"
                    ),
                    'details': {
                        'access_count': int(len(window_events)),
                        'threshold': threshold,
                        'time_window_start': window_start.strftime('%Y-%m-%d %H:%M:%S'),
                        'time_window_end': window_end.strftime('%Y-%m-%d %H:%M:%S'),
                        'unique_resources': int(unique_resources)
                    },
                    'events': [
                        {
                            'username': row['username'],
                            'timestamp': row['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                            'action': row['action'],
                            'resource': row['resource']
                        }
                        for _, row in window_events.iterrows()
                    ]
                }
                
                alerts.append(alert)
                
                # Jump past this window to avoid overlapping alerts
                next_events = user_events[user_events['timestamp'] >= window_end]
                if not next_events.empty:
                    i = next_events.index[0]
                else:
                    break
            else:
                i += 1
    
    return alerts


def detect_atypical_downloads(df: pd.DataFrame, config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Detect atypical download frequency using rolling time windows.
    
    Uses sliding window algorithm to identify continuous bursts of download activity.
    Generates one alert per continuous activity period per user.
    
    Args:
        df: Validated DataFrame with audit log data
        config: Detection configuration dictionary
        
    Returns:
        List of alert dictionaries
    """
    if df.empty:
        return []
    
    _validate_dataframe(df)
    
    rule_config = config['atypical_downloads']
    
    if not rule_config['enabled']:
        return []
    
    threshold = rule_config['threshold']
    window_minutes = rule_config['window_minutes']
    severity = rule_config['severity']
    
    alerts = []
    
    # Ensure timestamp is datetime type
    if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Filter only file_download events
    download_events = df[df['action'] == 'file_download'].copy()
    
    if download_events.empty:
        return []
    
    # Group by username
    for username, user_events in download_events.groupby('username'):
        # Sort by timestamp
        user_events = user_events.sort_values('timestamp').reset_index(drop=True)
        
        i = 0
        while i < len(user_events):
            window_start = user_events.loc[i, 'timestamp']
            window_end = window_start + timedelta(minutes=window_minutes)
            
            # Find all events in this window
            window_mask = (user_events['timestamp'] >= window_start) & (user_events['timestamp'] < window_end)
            window_events = user_events[window_mask]
            
            # Check if threshold exceeded
            if len(window_events) > threshold:
                # Create alert with fingerprint of event group
                alert_id = _generate_bulk_alert_id('atypical_downloads', username, window_events)
                
                # Get unique resources
                unique_resources = window_events['resource'].nunique()
                
                alert = {
                    'alert_id': alert_id,
                    'rule_name': 'atypical_downloads',
                    'severity': severity,
                    'username': username,
                    'timestamp': window_start,
                    'description': (
                        f"User {username} performed {len(window_events)} file download operations "
                        f"in {window_minutes} minutes (threshold: {threshold})"
                    ),
                    'details': {
                        'download_count': int(len(window_events)),
                        'threshold': threshold,
                        'time_window_start': window_start.strftime('%Y-%m-%d %H:%M:%S'),
                        'time_window_end': window_end.strftime('%Y-%m-%d %H:%M:%S'),
                        'unique_resources': int(unique_resources)
                    },
                    'events': [
                        {
                            'username': row['username'],
                            'timestamp': row['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                            'action': row['action'],
                            'resource': row['resource']
                        }
                        for _, row in window_events.iterrows()
                    ]
                }
                
                alerts.append(alert)
                
                # Jump past this window to avoid overlapping alerts
                next_events = user_events[user_events['timestamp'] >= window_end]
                if not next_events.empty:
                    i = next_events.index[0]
                else:
                    break
            else:
                i += 1
    
    return alerts


def detect_policy_violations(df: pd.DataFrame, config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Detect policy violations: restricted resource access and prohibited actions.
    
    Args:
        df: Validated DataFrame with audit log data
        config: Detection configuration dictionary
        
    Returns:
        List of alert dictionaries
    """
    if df.empty:
        return []
    
    _validate_dataframe(df)
    
    rule_config = config['policy_violations']
    
    if not rule_config['enabled']:
        return []
    
    restricted_resources = rule_config['restricted_resources']
    prohibited_actions = rule_config['prohibited_actions']
    severity = rule_config['severity']
    
    alerts = []
    
    # Ensure timestamp is datetime type
    if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Check each event for violations
    for _, event in df.iterrows():
        violations = []
        
        # Check restricted resources
        for pattern in restricted_resources:
            if _matches_restricted_pattern(event['resource'], pattern):
                violations.append({
                    'type': 'restricted_resource',
                    'policy': 'restricted_resources',
                    'pattern': pattern
                })
                break  # Only report once per resource
        
        # Check prohibited actions
        if event['action'] in prohibited_actions:
            violations.append({
                'type': 'prohibited_action',
                'policy': 'prohibited_actions',
                'action': event['action']
            })
        
        # Create alerts for violations
        for violation in violations:
            # Generate ID based on complete event details
            alert_id = _generate_event_alert_id(
                f"policy_violation_{violation['type']}",
                event
            )
            
            if violation['type'] == 'restricted_resource':
                description = (
                    f"User {event['username']} accessed restricted resource: "
                    f"{event['resource']} (matches pattern: {violation['pattern']})"
                )
                details = {
                    'violation_type': 'restricted_resource',
                    'resource': event['resource'],
                    'matched_pattern': violation['pattern'],
                    'action': event['action'],
                    'policy': 'restricted_resources'
                }
            else:  # prohibited_action
                description = (
                    f"User {event['username']} performed prohibited action: "
                    f"{event['action']} on {event['resource']}"
                )
                details = {
                    'violation_type': 'prohibited_action',
                    'action': event['action'],
                    'resource': event['resource'],
                    'policy': 'prohibited_actions'
                }
            
            alert = {
                'alert_id': alert_id,
                'rule_name': 'policy_violation',
                'severity': severity,
                'username': event['username'],
                'timestamp': event['timestamp'],
                'description': description,
                'details': details,
                'events': [
                    {
                        'username': event['username'],
                        'timestamp': event['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                        'action': event['action'],
                        'resource': event['resource']
                    }
                ]
            }
            
            alerts.append(alert)
    
    return alerts
