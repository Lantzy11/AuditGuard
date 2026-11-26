"""
Search, filtering, and sorting functions for alerts.
"""

from typing import List, Dict, Optional, Any


def filter_alerts(
    alerts: List[Dict[str, Any]],
    username: Optional[str] = None,
    resource: Optional[str] = None,
    severity: Optional[str] = None,
    rule_name: Optional[str] = None,
    status: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Filter alerts based on criteria.
    
    All filters use case-insensitive matching.
    username and resource use partial matching (contains).
    severity, rule_name, and status use exact matching.
    
    Args:
        alerts: List of alerts to filter
        username: Filter by affected username (partial match)
        resource: Filter by resource (partial match)
        severity: Filter by severity (exact match: "low", "medium", "high")
        rule_name: Filter by detection rule (exact match)
        status: Filter by status (exact match: "new", "under_review", "resolved")
    
    Returns:
        Filtered list of alerts
    """
    filtered = alerts
    
    # Filter by username (partial, case-insensitive)
    if username is not None:
        username_lower = username.lower()
        filtered = [
            alert for alert in filtered
            if username_lower in alert.get('username', '').lower()
        ]
    
    # Filter by resource (partial, case-insensitive, search in events too)
    if resource is not None:
        resource_lower = resource.lower()
        filtered = [
            alert for alert in filtered
            if (
                # Check alert-level details
                resource_lower in alert.get('details', {}).get('resource', '').lower()
                # Or check supporting events
                or any(resource_lower in event.get('resource', '').lower() 
                      for event in alert.get('events', []))
            )
        ]
    
    # Filter by severity (exact match, case-insensitive)
    if severity is not None:
        severity_lower = severity.lower()
        filtered = [
            alert for alert in filtered
            if alert.get('severity', '').lower() == severity_lower
        ]
    
    # Filter by rule name (exact match)
    if rule_name is not None:
        filtered = [
            alert for alert in filtered
            if alert.get('rule_name') == rule_name
        ]
    
    # Filter by status (exact match)
    if status is not None:
        filtered = [
            alert for alert in filtered
            if alert.get('status') == status
        ]
    
    return filtered


def search_alerts(
    alerts: List[Dict[str, Any]],
    search_term: str,
    fields: Optional[List[str]] = None
) -> List[Dict[str, Any]]:
    """
    Search alerts by keyword across specified fields.
    
    Uses case-insensitive partial matching.
    Searches in both alert-level fields and supporting event fields.
    
    Args:
        alerts: List of alerts to search
        search_term: Search term (case-insensitive)
        fields: Fields to search in. Default: ['username', 'resource', 'description', 
                'rule_name', 'events.action', 'events.resource']
    
    Returns:
        Alerts matching search term
    """
    if not search_term:
        return alerts
    
    if fields is None:
        fields = ['username', 'resource', 'description', 'rule_name', 'events']
    
    search_lower = search_term.lower()
    results = []
    
    for alert in alerts:
        match_found = False
        
        # Search in alert-level fields
        for field in fields:
            if field == 'events':
                # Handle event search separately
                continue
            elif field.startswith('events.'):
                # Handle specific event field
                continue
            
            field_value = str(alert.get(field, ''))
            if search_lower in field_value.lower():
                match_found = True
                break
        
        # Search in supporting events if requested
        if not match_found and 'events' in fields:
            for event in alert.get('events', []):
                # Search in all event fields
                event_text = ' '.join(str(v) for v in event.values())
                if search_lower in event_text.lower():
                    match_found = True
                    break
        
        # Search in specific event fields if requested
        if not match_found:
            for field in fields:
                if field.startswith('events.'):
                    event_field = field.split('.', 1)[1]
                    for event in alert.get('events', []):
                        field_value = str(event.get(event_field, ''))
                        if search_lower in field_value.lower():
                            match_found = True
                            break
                if match_found:
                    break
        
        if match_found:
            results.append(alert)
    
    return results


def sort_alerts(
    alerts: List[Dict[str, Any]],
    sort_by: str = 'timestamp',
    ascending: bool = False
) -> List[Dict[str, Any]]:
    """
    Sort alerts by specified field.
    
    Args:
        sort_by: Field to sort by ('timestamp', 'severity', 'username', 'rule_name', 'status')
        ascending: Sort order (default: False = descending/newest first)
    
    Returns:
        Sorted list of alerts
    """
    # Define severity order for sorting
    severity_order = {'low': 1, 'medium': 2, 'high': 3}
    
    # Define status order for sorting
    status_order = {'new': 1, 'under_review': 2, 'resolved': 3}
    
    if sort_by == 'severity':
        # Sort by severity (high to low by default)
        return sorted(
            alerts,
            key=lambda a: severity_order.get(a.get('severity', 'low'), 0),
            reverse=not ascending
        )
    elif sort_by == 'status':
        # Sort by status (new, under_review, resolved)
        return sorted(
            alerts,
            key=lambda a: status_order.get(a.get('status', 'new'), 0),
            reverse=not ascending
        )
    elif sort_by == 'timestamp':
        # Sort by timestamp
        return sorted(
            alerts,
            key=lambda a: a.get('timestamp', datetime.min),
            reverse=not ascending
        )
    elif sort_by == 'username':
        # Sort alphabetically by username
        return sorted(
            alerts,
            key=lambda a: a.get('username', '').lower(),
            reverse=not ascending
        )
    elif sort_by == 'rule_name':
        # Sort alphabetically by rule name
        return sorted(
            alerts,
            key=lambda a: a.get('rule_name', '').lower(),
            reverse=not ascending
        )
    else:
        # Unknown sort field, return as-is
        return alerts


# Import datetime for default value
from datetime import datetime
