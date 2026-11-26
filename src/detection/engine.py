"""
Detection engine for AuditGuard.

Orchestrates all detection rules, manages alert deduplication,
and aggregates results.
"""

import pandas as pd
from typing import List, Dict, Any, Optional

from .config import get_config
from .rules import (
    detect_unusual_hours,
    detect_bulk_access,
    detect_atypical_downloads,
    detect_policy_violations
)


# Map rule names to functions
RULE_FUNCTIONS = {
    'unusual_hours': detect_unusual_hours,
    'bulk_access': detect_bulk_access,
    'atypical_downloads': detect_atypical_downloads,
    'policy_violations': detect_policy_violations
}


def run_detection(df: pd.DataFrame, config: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Run all enabled detection rules on the provided DataFrame.
    
    Args:
        df: Validated DataFrame from Phase 1 with audit log data
        config: Optional custom configuration dictionary.
                If None, uses default configuration from config.py
                
    Returns:
        List of alert dictionaries, deduplicated by alert_id.
        When multiple identical audit rows trigger the same rule, they are
        merged into one alert with all events preserved.
        
    Example:
        >>> from src.data.loader import load_audit_log
        >>> from src.detection import run_detection
        >>> 
        >>> result = load_audit_log('audit_log.csv')
        >>> if result['valid']:
        >>>     alerts = run_detection(result['valid_records'])
        >>>     print(f"Generated {len(alerts)} alerts")
    """
    if df.empty:
        return []
    
    # Use provided config or get default
    if config is None:
        config = get_config()
    
    all_alerts = []
    alert_index = {}  # alert_id -> index in all_alerts
    
    # Run each detection rule
    for rule_name, rule_function in RULE_FUNCTIONS.items():
        # Check if rule is enabled
        if config.get(rule_name, {}).get('enabled', False):
            try:
                alerts = rule_function(df, config)
                
                # Deduplicate alerts and merge identical event occurrences
                for alert in alerts:
                    alert_id = alert['alert_id']
                    
                    if alert_id not in alert_index:
                        # New alert
                        all_alerts.append(alert)
                        alert_index[alert_id] = len(all_alerts) - 1
                    else:
                        # Alert with this ID already exists - merge events
                        existing_idx = alert_index[alert_id]
                        existing_alert = all_alerts[existing_idx]
                        
                        # Merge supporting events (preserve ALL occurrences, including identical ones)
                        existing_events = existing_alert['events']
                        new_events = alert['events']
                        
                        # Add all new events (even if identical to existing ones)
                        # This preserves multiple occurrences of the same audit row
                        existing_events.extend(new_events)
                        
                        # Update event counts in details if applicable
                        if 'access_count' in existing_alert['details']:
                            # Recalculate from actual event list
                            existing_alert['details']['access_count'] = len(existing_events)
                        elif 'download_count' in existing_alert['details']:
                            existing_alert['details']['download_count'] = len(existing_events)
                
            except Exception as e:
                # Log error but continue with other rules
                # In production, this would use proper logging
                print(f"Warning: Error in rule '{rule_name}': {str(e)}")
                continue
    
    return all_alerts


def run_specific_rules(
    df: pd.DataFrame,
    rule_names: List[str],
    config: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Run specific detection rules on the provided DataFrame.
    
    Args:
        df: Validated DataFrame from Phase 1 with audit log data
        rule_names: List of rule names to execute
                   Valid names: 'unusual_hours', 'bulk_access',
                               'atypical_downloads', 'policy_violations'
        config: Optional custom configuration dictionary.
                If None, uses default configuration from config.py
                
    Returns:
        List of alert dictionaries, deduplicated by alert_id
        
    Raises:
        ValueError: If an invalid rule name is provided
        
    Example:
        >>> alerts = run_specific_rules(df, ['unusual_hours', 'bulk_access'])
    """
    if df.empty:
        return []
    
    # Validate rule names
    invalid_rules = [name for name in rule_names if name not in RULE_FUNCTIONS]
    if invalid_rules:
        raise ValueError(f"Invalid rule names: {invalid_rules}. "
                        f"Valid rules: {list(RULE_FUNCTIONS.keys())}")
    
    # Use provided config or get default
    if config is None:
        config = get_config()
    
    all_alerts = []
    seen_alert_ids = set()
    
    # Run specified rules
    for rule_name in rule_names:
        rule_function = RULE_FUNCTIONS[rule_name]
        
        # Check if rule is enabled in config
        if not config.get(rule_name, {}).get('enabled', False):
            continue
        
        try:
            alerts = rule_function(df, config)
            
            # Deduplicate alerts
            for alert in alerts:
                alert_id = alert['alert_id']
                if alert_id not in seen_alert_ids:
                    all_alerts.append(alert)
                    seen_alert_ids.add(alert_id)
        
        except Exception as e:
            # Log error but continue with other rules
            print(f"Warning: Error in rule '{rule_name}': {str(e)}")
            continue
    
    return all_alerts


def get_alert_summary(alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate summary statistics from alerts.
    
    Args:
        alerts: List of alert dictionaries
        
    Returns:
        Dictionary with summary statistics
    """
    if not alerts:
        return {
            'total_alerts': 0,
            'by_severity': {},
            'by_rule': {},
            'affected_users': []
        }
    
    # Count by severity
    severity_counts = {}
    for alert in alerts:
        severity = alert['severity']
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Count by rule
    rule_counts = {}
    for alert in alerts:
        rule = alert['rule_name']
        rule_counts[rule] = rule_counts.get(rule, 0) + 1
    
    # Get unique affected users
    affected_users = sorted(set(alert['username'] for alert in alerts))
    
    return {
        'total_alerts': len(alerts),
        'by_severity': severity_counts,
        'by_rule': rule_counts,
        'affected_users': affected_users
    }
