"""
CSV export functionality for alerts.
"""

import pandas as pd
import json
from pathlib import Path
from typing import List, Dict, Any, Optional


def export_alerts_to_csv(
    alerts: List[Dict[str, Any]],
    output_path: str,
    include_events: bool = True,
    max_events_per_alert: Optional[int] = None
) -> str:
    """
    Export alerts to CSV file.
    
    By default, exports ALL supporting events. If max_events_per_alert is specified,
    indicates total event count and number of omitted events.
    
    Args:
        alerts: List of alerts to export
        output_path: Path to output CSV file
        include_events: Whether to include supporting events (default: True)
        max_events_per_alert: Optional limit on events per alert.
                             If specified, includes note about omitted events.
    
    Returns:
        Path to created CSV file
        
    Raises:
        IOError: If file cannot be written
    """
    if not alerts:
        # Create empty CSV with headers
        df = pd.DataFrame(columns=[
            'alert_id', 'rule_name', 'severity', 'status', 'username',
            'timestamp', 'description', 'details_summary', 'event_count',
            'supporting_events', 'events_omitted', 'created_at', 'updated_at',
            'reviewed_by'
        ])
        df.to_csv(output_path, index=False)
        return output_path
    
    # Prepare data for CSV
    rows = []
    
    for alert in alerts:
        # Extract basic fields
        row = {
            'alert_id': alert.get('alert_id', ''),
            'rule_name': alert.get('rule_name', ''),
            'severity': alert.get('severity', ''),
            'status': alert.get('status', ''),
            'username': alert.get('username', ''),
            'timestamp': str(alert.get('timestamp', '')),
            'description': alert.get('description', ''),
            'created_at': str(alert.get('created_at', '')),
            'updated_at': str(alert.get('updated_at', '')),
            'reviewed_by': alert.get('reviewed_by', '')
        }
        
        # Serialize details as JSON
        details = alert.get('details', {})
        row['details_summary'] = json.dumps(details, default=str)
        
        # Handle supporting events
        events = alert.get('events', [])
        total_event_count = len(events)
        row['event_count'] = total_event_count
        
        if include_events:
            if max_events_per_alert is not None and total_event_count > max_events_per_alert:
                # Limit events and indicate omission
                events_to_export = events[:max_events_per_alert]
                row['supporting_events'] = json.dumps(events_to_export, default=str)
                row['events_omitted'] = total_event_count - max_events_per_alert
            else:
                # Export all events
                row['supporting_events'] = json.dumps(events, default=str)
                row['events_omitted'] = 0
        else:
            # Explicitly set to empty string to avoid NaN in CSV
            row['supporting_events'] = ''
            row['events_omitted'] = ''
        
        rows.append(row)
    
    # Create DataFrame and export
    df = pd.DataFrame(rows)
    
    # Ensure output directory exists
    output_path_obj = Path(output_path)
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        df.to_csv(output_path, index=False)
    except Exception as e:
        raise IOError(f"Failed to write CSV file: {str(e)}")
    
    return output_path


def export_alert_summary(
    alerts: List[Dict[str, Any]],
    output_path: str
) -> str:
    """
    Export alert summary statistics to CSV.
    
    Args:
        alerts: List of alerts
        output_path: Path to output CSV file
    
    Returns:
        Path to created CSV file
        
    Raises:
        IOError: If file cannot be written
    """
    if not alerts:
        # Create empty summary
        df = pd.DataFrame([
            {'metric': 'Total Alerts', 'count': 0}
        ])
        df.to_csv(output_path, index=False)
        return output_path
    
    rows = []
    
    # Total alerts
    rows.append({'metric': 'Total Alerts', 'count': len(alerts)})
    
    # By severity
    severity_counts = {}
    for alert in alerts:
        severity = alert.get('severity', 'unknown')
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    for severity, count in sorted(severity_counts.items()):
        rows.append({'metric': f'Severity: {severity.capitalize()}', 'count': count})
    
    # By status
    status_counts = {}
    for alert in alerts:
        status = alert.get('status', 'unknown')
        status_counts[status] = status_counts.get(status, 0) + 1
    
    for status, count in sorted(status_counts.items()):
        rows.append({'metric': f'Status: {status.replace("_", " ").title()}', 'count': count})
    
    # By rule
    rule_counts = {}
    for alert in alerts:
        rule = alert.get('rule_name', 'unknown')
        rule_counts[rule] = rule_counts.get(rule, 0) + 1
    
    for rule, count in sorted(rule_counts.items()):
        rows.append({'metric': f'Rule: {rule}', 'count': count})
    
    # Affected users
    unique_users = set(alert.get('username', '') for alert in alerts)
    rows.append({'metric': 'Unique Users', 'count': len(unique_users)})
    
    # Create DataFrame and export
    df = pd.DataFrame(rows)
    
    # Ensure output directory exists
    output_path_obj = Path(output_path)
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        df.to_csv(output_path, index=False)
    except Exception as e:
        raise IOError(f"Failed to write CSV file: {str(e)}")
    
    return output_path
