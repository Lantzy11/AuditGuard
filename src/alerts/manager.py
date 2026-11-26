"""
Alert storage and status management for AuditGuard.
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from datetime import datetime
import copy


class AlertStatus(Enum):
    """Alert status enumeration"""
    NEW = "new"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"


class AlertManager:
    """
    Manages alert storage and status updates.
    
    Uses in-memory storage (suitable for Streamlit session state or standalone usage).
    Independent of UI framework - pure Python implementation.
    """
    
    def __init__(self):
        """Initialize alert manager with empty storage"""
        self.alerts = []  # List of alert dictionaries
        self.alert_index = {}  # alert_id -> index mapping for O(1) lookup
    
    def add_alerts(self, alerts: List[Dict[str, Any]]) -> int:
        """
        Add alerts from detection engine.
        
        Enhances each alert with management fields:
        - status: "new"
        - created_at: current timestamp
        - updated_at: current timestamp
        - reviewed_by: None
        
        Args:
            alerts: List of alert dictionaries from detection engine
            
        Returns:
            Number of alerts added
        """
        if not alerts:
            return 0
        
        current_time = datetime.now()
        added_count = 0
        
        for alert in alerts:
            # Create enhanced alert (don't modify original)
            enhanced_alert = copy.deepcopy(alert)
            
            # Add management fields
            enhanced_alert['status'] = AlertStatus.NEW.value
            enhanced_alert['created_at'] = current_time
            enhanced_alert['updated_at'] = current_time
            enhanced_alert['reviewed_by'] = None
            
            # Add to storage
            alert_id = enhanced_alert['alert_id']
            
            if alert_id not in self.alert_index:
                # New alert
                self.alerts.append(enhanced_alert)
                self.alert_index[alert_id] = len(self.alerts) - 1
                added_count += 1
            else:
                # Alert already exists - preserve management fields
                existing_idx = self.alert_index[alert_id]
                existing_alert = self.alerts[existing_idx]
                
                # Preserve management fields that may have been updated by analysts
                existing_created_at = existing_alert['created_at']
                existing_status = existing_alert['status']
                existing_reviewed_by = existing_alert['reviewed_by']
                
                # Update with new detection data
                self.alerts[existing_idx] = enhanced_alert
                
                # Restore preserved fields
                self.alerts[existing_idx]['created_at'] = existing_created_at
                self.alerts[existing_idx]['status'] = existing_status
                self.alerts[existing_idx]['reviewed_by'] = existing_reviewed_by
                # Note: updated_at is set to current time (represents re-detection)
        
        return added_count
    
    def get_alert(self, alert_id: str) -> Optional[Dict[str, Any]]:
        """
        Get single alert by ID.
        
        Args:
            alert_id: Alert identifier
            
        Returns:
            Alert dictionary if found, None otherwise
        """
        if alert_id not in self.alert_index:
            return None
        
        idx = self.alert_index[alert_id]
        return copy.deepcopy(self.alerts[idx])
    
    def get_all_alerts(self) -> List[Dict[str, Any]]:
        """
        Get all alerts.
        
        Returns:
            List of all alert dictionaries (deep copy)
        """
        return copy.deepcopy(self.alerts)
    
    def update_alert_status(
        self,
        alert_id: str,
        status: AlertStatus,
        reviewed_by: Optional[str] = None
    ) -> bool:
        """
        Update alert status.
        
        Args:
            alert_id: Alert identifier
            status: New status (AlertStatus enum)
            reviewed_by: Optional username who performed the update
            
        Returns:
            True if updated, False if alert not found
        """
        if alert_id not in self.alert_index:
            return False
        
        idx = self.alert_index[alert_id]
        
        # Ensure updated_at is different from created_at (for rapid successive calls)
        new_updated_at = datetime.now()
        if new_updated_at <= self.alerts[idx]['updated_at']:
            # Add microseconds to ensure it's newer
            from datetime import timedelta
            new_updated_at = self.alerts[idx]['updated_at'] + timedelta(microseconds=1)
        
        self.alerts[idx]['status'] = status.value
        self.alerts[idx]['updated_at'] = new_updated_at
        
        if reviewed_by is not None:
            self.alerts[idx]['reviewed_by'] = reviewed_by
        
        return True
    
    def update_alert_status_by_value(
        self,
        alert_id: str,
        status_value: str,
        reviewed_by: Optional[str] = None
    ) -> bool:
        """
        Update alert status using string value.
        
        Args:
            alert_id: Alert identifier
            status_value: Status string ("new", "under_review", "resolved")
            reviewed_by: Optional username who performed the update
            
        Returns:
            True if updated, False if alert not found or invalid status
        """
        # Validate status value
        try:
            status = AlertStatus(status_value)
        except ValueError:
            return False
        
        return self.update_alert_status(alert_id, status, reviewed_by)
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics.
        
        Returns:
            Dictionary with:
            - total: Total alert count
            - by_status: Counts by status
            - by_severity: Counts by severity
            - by_rule: Counts by detection rule
            - affected_users: List of unique usernames
        """
        if not self.alerts:
            return {
                'total': 0,
                'by_status': {},
                'by_severity': {},
                'by_rule': {},
                'affected_users': []
            }
        
        # Count by status
        status_counts = {}
        for alert in self.alerts:
            status = alert['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Count by severity
        severity_counts = {}
        for alert in self.alerts:
            severity = alert['severity']
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by rule
        rule_counts = {}
        for alert in self.alerts:
            rule = alert['rule_name']
            rule_counts[rule] = rule_counts.get(rule, 0) + 1
        
        # Get unique usernames
        affected_users = sorted(set(alert['username'] for alert in self.alerts))
        
        return {
            'total': len(self.alerts),
            'by_status': status_counts,
            'by_severity': severity_counts,
            'by_rule': rule_counts,
            'affected_users': affected_users
        }
    
    def clear_alerts(self) -> None:
        """Clear all alerts (for testing or new analysis)"""
        self.alerts = []
        self.alert_index = {}
    
    def get_alerts_by_status(self, status: AlertStatus) -> List[Dict[str, Any]]:
        """
        Get all alerts with specified status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of matching alerts
        """
        return [
            copy.deepcopy(alert)
            for alert in self.alerts
            if alert['status'] == status.value
        ]
    
    def get_alert_count(self) -> int:
        """Get total number of alerts"""
        return len(self.alerts)
