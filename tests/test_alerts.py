"""
Unit tests for alert management (Phase 3)
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import json

from src.alerts.manager import AlertManager, AlertStatus
from src.alerts.filters import filter_alerts, search_alerts, sort_alerts
from src.alerts.exporter import export_alerts_to_csv, export_alert_summary


# Sample alert data for testing
def create_sample_alert(alert_id='test123', username='jdoe', severity='high', 
                       rule_name='policy_violation', status='new'):
    """Helper to create sample alert"""
    return {
        'alert_id': alert_id,
        'rule_name': rule_name,
        'severity': severity,
        'username': username,
        'timestamp': datetime(2024, 1, 15, 10, 0, 0),
        'description': f'Test alert for {username}',
        'details': {'test': 'details'},
        'events': [
            {
                'username': username,
                'timestamp': '2024-01-15 10:00:00',
                'action': 'file_access',
                'resource': '/database/hr_records'
            }
        ],
        'status': status,
        'created_at': datetime(2024, 1, 15, 10, 0, 0),
        'updated_at': datetime(2024, 1, 15, 10, 0, 0),
        'reviewed_by': None
    }


class TestAlertManager:
    """Test AlertManager class"""
    
    def test_init(self):
        """Test manager initialization"""
        manager = AlertManager()
        assert manager.get_alert_count() == 0
        assert manager.get_all_alerts() == []
    
    def test_add_alerts(self):
        """Test adding alerts"""
        manager = AlertManager()
        
        alerts = [
            {'alert_id': 'a1', 'rule_name': 'test', 'severity': 'high',
             'username': 'jdoe', 'timestamp': datetime.now(),
             'description': 'Test', 'details': {}, 'events': []},
            {'alert_id': 'a2', 'rule_name': 'test', 'severity': 'medium',
             'username': 'asmith', 'timestamp': datetime.now(),
             'description': 'Test2', 'details': {}, 'events': []}
        ]
        
        count = manager.add_alerts(alerts)
        
        assert count == 2
        assert manager.get_alert_count() == 2
    
    def test_add_alerts_enhances_with_management_fields(self):
        """Test that alerts are enhanced with status fields"""
        manager = AlertManager()
        
        alert = {
            'alert_id': 'a1',
            'rule_name': 'test',
            'severity': 'high',
            'username': 'jdoe',
            'timestamp': datetime.now(),
            'description': 'Test',
            'details': {},
            'events': []
        }
        
        manager.add_alerts([alert])
        
        retrieved = manager.get_alert('a1')
        assert retrieved is not None
        assert retrieved['status'] == 'new'
        assert 'created_at' in retrieved
        assert 'updated_at' in retrieved
        assert retrieved['reviewed_by'] is None
    
    def test_get_alert(self):
        """Test getting alert by ID"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        retrieved = manager.get_alert('a1')
        assert retrieved is not None
        assert retrieved['alert_id'] == 'a1'
        assert retrieved['username'] == 'jdoe'
    
    def test_get_alert_not_found(self):
        """Test getting nonexistent alert"""
        manager = AlertManager()
        
        result = manager.get_alert('nonexistent')
        assert result is None
    
    def test_get_all_alerts(self):
        """Test getting all alerts"""
        manager = AlertManager()
        
        alerts = [
            create_sample_alert('a1', 'jdoe'),
            create_sample_alert('a2', 'asmith')
        ]
        manager.add_alerts(alerts)
        
        all_alerts = manager.get_all_alerts()
        assert len(all_alerts) == 2
    
    def test_update_alert_status(self):
        """Test updating alert status"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        success = manager.update_alert_status('a1', AlertStatus.UNDER_REVIEW)
        assert success is True
        
        retrieved = manager.get_alert('a1')
        assert retrieved['status'] == 'under_review'
        # updated_at should be changed
        assert retrieved['updated_at'] > retrieved['created_at']
    
    def test_update_alert_status_with_reviewer(self):
        """Test updating status with reviewer"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        manager.update_alert_status('a1', AlertStatus.RESOLVED, reviewed_by='analyst1')
        
        retrieved = manager.get_alert('a1')
        assert retrieved['status'] == 'resolved'
        assert retrieved['reviewed_by'] == 'analyst1'
    
    def test_update_alert_status_not_found(self):
        """Test updating nonexistent alert"""
        manager = AlertManager()
        
        success = manager.update_alert_status('nonexistent', AlertStatus.RESOLVED)
        assert success is False
    
    def test_update_alert_status_by_value(self):
        """Test updating status using string value"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        success = manager.update_alert_status_by_value('a1', 'under_review')
        assert success is True
        
        retrieved = manager.get_alert('a1')
        assert retrieved['status'] == 'under_review'
    
    def test_update_alert_status_invalid_value(self):
        """Test updating with invalid status value"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        success = manager.update_alert_status_by_value('a1', 'invalid_status')
        assert success is False
    
    def test_get_alert_summary(self):
        """Test getting summary statistics"""
        manager = AlertManager()
        
        alerts = [
            create_sample_alert('a1', 'jdoe', 'high', 'policy_violation'),
            create_sample_alert('a2', 'asmith', 'medium', 'unusual_hours'),
            create_sample_alert('a3', 'jdoe', 'high', 'policy_violation')
        ]
        manager.add_alerts(alerts)
        
        # Update one alert to resolved status (simulating real workflow)
        manager.update_alert_status('a3', AlertStatus.RESOLVED)
        
        summary = manager.get_alert_summary()
        
        assert summary['total'] == 3
        assert summary['by_severity']['high'] == 2
        assert summary['by_severity']['medium'] == 1
        assert summary['by_status']['new'] == 2
        assert summary['by_status']['resolved'] == 1
        assert 'jdoe' in summary['affected_users']
        assert 'asmith' in summary['affected_users']
    
    def test_clear_alerts(self):
        """Test clearing all alerts"""
        manager = AlertManager()
        
        alerts = [create_sample_alert('a1'), create_sample_alert('a2')]
        manager.add_alerts(alerts)
        
        assert manager.get_alert_count() == 2
        
        manager.clear_alerts()
        
        assert manager.get_alert_count() == 0
        assert manager.get_all_alerts() == []
    
    def test_get_alerts_by_status(self):
        """Test getting alerts by status"""
        manager = AlertManager()
        
        alerts = [
            create_sample_alert('a1', status='new'),
            create_sample_alert('a2', status='under_review'),
            create_sample_alert('a3', status='new')
        ]
        # Manually set status for testing
        for alert in alerts:
            alert['status'] = alert.get('status', 'new')
        
        manager.alerts = alerts
        manager.alert_index = {a['alert_id']: i for i, a in enumerate(alerts)}
        
        new_alerts = manager.get_alerts_by_status(AlertStatus.NEW)
        assert len(new_alerts) == 2
    
    def test_add_duplicate_alert_preserves_created_at(self):
        """Test that re-adding alert preserves created_at"""
        manager = AlertManager()
        
        alert = create_sample_alert('a1')
        manager.add_alerts([alert])
        
        first_retrieved = manager.get_alert('a1')
        first_created = first_retrieved['created_at']
        
        # Wait a moment and add again
        import time
        time.sleep(0.01)
        
        manager.add_alerts([alert])
        
        second_retrieved = manager.get_alert('a1')
        assert second_retrieved['created_at'] == first_created
    
    def test_add_updated_alert_preserves_management_fields(self):
        """Test that adding updated detection results preserves status and reviewer"""
        manager = AlertManager()
        
        # Create initial alert
        alert = create_sample_alert('a1', 'jdoe')
        manager.add_alerts([alert])
        
        # Update status and reviewer
        manager.update_alert_status('a1', AlertStatus.UNDER_REVIEW, reviewed_by='analyst1')
        
        after_update = manager.get_alert('a1')
        original_created_at = after_update['created_at']
        assert after_update['status'] == 'under_review'
        assert after_update['reviewed_by'] == 'analyst1'
        
        # Simulate re-detection: same alert with potentially updated event data
        updated_alert = create_sample_alert('a1', 'jdoe')
        # Add a new supporting event
        updated_alert['events'].append({
            'username': 'jdoe',
            'timestamp': '2024-01-15 10:01:00',
            'action': 'file_modify',
            'resource': '/database/hr_records'
        })
        
        manager.add_alerts([updated_alert])
        
        final_alert = manager.get_alert('a1')
        
        # Management fields should be preserved
        assert final_alert['created_at'] == original_created_at
        assert final_alert['status'] == 'under_review'
        assert final_alert['reviewed_by'] == 'analyst1'
        
        # Events should be updated (merged)
        assert len(final_alert['events']) == 2


class TestFilterAlerts:
    """Test alert filtering"""
    
    def test_filter_by_username(self):
        """Test filtering by username"""
        alerts = [
            create_sample_alert('a1', 'jdoe'),
            create_sample_alert('a2', 'asmith'),
            create_sample_alert('a3', 'jdoe')
        ]
        
        filtered = filter_alerts(alerts, username='jdoe')
        assert len(filtered) == 2
    
    def test_filter_by_username_partial_match(self):
        """Test partial username matching"""
        alerts = [
            create_sample_alert('a1', 'john_doe'),
            create_sample_alert('a2', 'jane_smith')
        ]
        
        filtered = filter_alerts(alerts, username='john')
        assert len(filtered) == 1
    
    def test_filter_by_resource(self):
        """Test filtering by resource"""
        alert1 = create_sample_alert('a1')
        alert1['events'][0]['resource'] = '/database/hr_records'
        
        alert2 = create_sample_alert('a2')
        alert2['events'][0]['resource'] = '/docs/file.pdf'
        
        alerts = [alert1, alert2]
        
        filtered = filter_alerts(alerts, resource='database')
        assert len(filtered) == 1
    
    def test_filter_by_severity(self):
        """Test filtering by severity"""
        alerts = [
            create_sample_alert('a1', severity='high'),
            create_sample_alert('a2', severity='medium'),
            create_sample_alert('a3', severity='high')
        ]
        
        filtered = filter_alerts(alerts, severity='high')
        assert len(filtered) == 2
    
    def test_filter_by_rule_name(self):
        """Test filtering by rule name"""
        alerts = [
            create_sample_alert('a1', rule_name='policy_violation'),
            create_sample_alert('a2', rule_name='unusual_hours'),
            create_sample_alert('a3', rule_name='policy_violation')
        ]
        
        filtered = filter_alerts(alerts, rule_name='policy_violation')
        assert len(filtered) == 2
    
    def test_filter_by_status(self):
        """Test filtering by status"""
        alerts = [
            create_sample_alert('a1', status='new'),
            create_sample_alert('a2', status='resolved'),
            create_sample_alert('a3', status='new')
        ]
        
        filtered = filter_alerts(alerts, status='new')
        assert len(filtered) == 2
    
    def test_filter_multiple_criteria(self):
        """Test filtering with multiple criteria"""
        alerts = [
            create_sample_alert('a1', 'jdoe', 'high', 'policy_violation', 'new'),
            create_sample_alert('a2', 'jdoe', 'medium', 'unusual_hours', 'new'),
            create_sample_alert('a3', 'asmith', 'high', 'policy_violation', 'resolved')
        ]
        
        filtered = filter_alerts(alerts, username='jdoe', severity='high', status='new')
        assert len(filtered) == 1
        assert filtered[0]['alert_id'] == 'a1'
    
    def test_filter_empty_alerts(self):
        """Test filtering empty alert list"""
        filtered = filter_alerts([], username='jdoe')
        assert filtered == []
    
    def test_filter_no_matches(self):
        """Test filtering with no matches"""
        alerts = [create_sample_alert('a1', 'jdoe')]
        filtered = filter_alerts(alerts, username='nonexistent')
        assert filtered == []


class TestSearchAlerts:
    """Test alert searching"""
    
    def test_search_by_username(self):
        """Test searching by username"""
        alerts = [
            create_sample_alert('a1', 'jdoe'),
            create_sample_alert('a2', 'asmith')
        ]
        
        results = search_alerts(alerts, 'jdoe')
        assert len(results) == 1
    
    def test_search_case_insensitive(self):
        """Test case-insensitive search"""
        alerts = [create_sample_alert('a1', 'JohnDoe')]
        
        results = search_alerts(alerts, 'johndoe')
        assert len(results) == 1
    
    def test_search_in_description(self):
        """Test searching in description"""
        alert = create_sample_alert('a1')
        alert['description'] = 'User accessed sensitive database'
        alerts = [alert]
        
        results = search_alerts(alerts, 'database')
        assert len(results) == 1
    
    def test_search_in_events(self):
        """Test searching in supporting events"""
        alert = create_sample_alert('a1')
        alert['events'][0]['resource'] = '/config/security_settings'
        alerts = [alert]
        
        # Search includes events by default
        results = search_alerts(alerts, 'security')
        assert len(results) == 1
    
    def test_search_no_matches(self):
        """Test search with no matches"""
        alerts = [create_sample_alert('a1', 'jdoe')]
        
        results = search_alerts(alerts, 'nonexistent')
        assert len(results) == 0
    
    def test_search_empty_term(self):
        """Test search with empty term"""
        alerts = [create_sample_alert('a1')]
        
        results = search_alerts(alerts, '')
        assert len(results) == 1  # Returns all when search is empty
    
    def test_search_multiple_matches(self):
        """Test search returning multiple results"""
        alerts = [
            create_sample_alert('a1', 'john_doe'),
            create_sample_alert('a2', 'jane_doe'),
            create_sample_alert('a3', 'bob_smith')
        ]
        
        results = search_alerts(alerts, 'doe')
        assert len(results) == 2


class TestSortAlerts:
    """Test alert sorting"""
    
    def test_sort_by_timestamp_descending(self):
        """Test sorting by timestamp (newest first)"""
        alerts = [
            create_sample_alert('a1'),
            create_sample_alert('a2'),
            create_sample_alert('a3')
        ]
        alerts[0]['timestamp'] = datetime(2024, 1, 15, 10, 0, 0)
        alerts[1]['timestamp'] = datetime(2024, 1, 16, 10, 0, 0)
        alerts[2]['timestamp'] = datetime(2024, 1, 14, 10, 0, 0)
        
        sorted_alerts = sort_alerts(alerts, sort_by='timestamp', ascending=False)
        
        assert sorted_alerts[0]['alert_id'] == 'a2'  # Newest
        assert sorted_alerts[2]['alert_id'] == 'a3'  # Oldest
    
    def test_sort_by_severity(self):
        """Test sorting by severity"""
        alerts = [
            create_sample_alert('a1', severity='low'),
            create_sample_alert('a2', severity='high'),
            create_sample_alert('a3', severity='medium')
        ]
        
        sorted_alerts = sort_alerts(alerts, sort_by='severity', ascending=False)
        
        assert sorted_alerts[0]['severity'] == 'high'
        assert sorted_alerts[1]['severity'] == 'medium'
        assert sorted_alerts[2]['severity'] == 'low'
    
    def test_sort_by_username(self):
        """Test sorting by username"""
        alerts = [
            create_sample_alert('a1', 'charlie'),
            create_sample_alert('a2', 'alice'),
            create_sample_alert('a3', 'bob')
        ]
        
        sorted_alerts = sort_alerts(alerts, sort_by='username', ascending=True)
        
        assert sorted_alerts[0]['username'] == 'alice'
        assert sorted_alerts[1]['username'] == 'bob'
        assert sorted_alerts[2]['username'] == 'charlie'
    
    def test_sort_by_rule_name(self):
        """Test sorting by rule name"""
        alerts = [
            create_sample_alert('a1', rule_name='unusual_hours'),
            create_sample_alert('a2', rule_name='bulk_access'),
            create_sample_alert('a3', rule_name='policy_violation')
        ]
        
        sorted_alerts = sort_alerts(alerts, sort_by='rule_name', ascending=True)
        
        assert sorted_alerts[0]['rule_name'] == 'bulk_access'


class TestExportAlertsToCSV:
    """Test CSV export functionality"""
    
    def test_export_basic(self, tmp_path):
        """Test basic CSV export"""
        alerts = [create_sample_alert('a1', 'jdoe')]
        
        output_file = tmp_path / 'alerts.csv'
        result_path = export_alerts_to_csv(alerts, str(output_file))
        
        assert Path(result_path).exists()
        
        # Read back and verify
        df = pd.read_csv(result_path)
        assert len(df) == 1
        assert df.iloc[0]['alert_id'] == 'a1'
    
    def test_export_with_events(self, tmp_path):
        """Test export includes supporting events"""
        alert = create_sample_alert('a1')
        alert['events'] = [
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00',
             'action': 'file_access', 'resource': '/database/hr_records'}
        ]
        
        output_file = tmp_path / 'alerts.csv'
        export_alerts_to_csv([alert], str(output_file), include_events=True)
        
        df = pd.read_csv(output_file)
        events_json = df.iloc[0]['supporting_events']
        events = json.loads(events_json)
        
        assert len(events) == 1
        assert events[0]['action'] == 'file_access'
    
    def test_export_without_events(self, tmp_path):
        """Test export without supporting events"""
        alerts = [create_sample_alert('a1')]
        
        output_file = tmp_path / 'alerts.csv'
        export_alerts_to_csv(alerts, str(output_file), include_events=False)
        
        df = pd.read_csv(output_file, keep_default_na=False)
        assert df.iloc[0]['supporting_events'] == ''
    
    def test_export_with_event_limit(self, tmp_path):
        """Test export with event limit"""
        alert = create_sample_alert('a1')
        alert['events'] = [
            {'username': 'jdoe', 'timestamp': f'2024-01-15 10:{i:02d}:00',
             'action': 'file_access', 'resource': f'/file{i}.pdf'}
            for i in range(20)
        ]
        
        output_file = tmp_path / 'alerts.csv'
        export_alerts_to_csv([alert], str(output_file), max_events_per_alert=10)
        
        df = pd.read_csv(output_file)
        assert df.iloc[0]['event_count'] == 20
        assert df.iloc[0]['events_omitted'] == 10
        
        events = json.loads(df.iloc[0]['supporting_events'])
        assert len(events) == 10
    
    def test_export_empty_alerts(self, tmp_path):
        """Test exporting empty alert list"""
        output_file = tmp_path / 'empty.csv'
        export_alerts_to_csv([], str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 0
        assert 'alert_id' in df.columns
    
    def test_export_multiple_alerts(self, tmp_path):
        """Test exporting multiple alerts"""
        alerts = [
            create_sample_alert('a1', 'jdoe'),
            create_sample_alert('a2', 'asmith'),
            create_sample_alert('a3', 'bjones')
        ]
        
        output_file = tmp_path / 'multiple.csv'
        export_alerts_to_csv(alerts, str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 3


class TestExportAlertSummary:
    """Test summary export"""
    
    def test_export_summary(self, tmp_path):
        """Test exporting summary statistics"""
        alerts = [
            create_sample_alert('a1', 'jdoe', 'high', 'policy_violation'),
            create_sample_alert('a2', 'asmith', 'medium', 'unusual_hours'),
            create_sample_alert('a3', 'jdoe', 'high', 'policy_violation')
        ]
        
        output_file = tmp_path / 'summary.csv'
        export_alert_summary(alerts, str(output_file))
        
        df = pd.read_csv(output_file)
        
        # Check that summary contains expected metrics
        metrics = df['metric'].tolist()
        assert 'Total Alerts' in metrics
        assert any('Severity' in m for m in metrics)
        assert any('Rule' in m for m in metrics)
    
    def test_export_empty_summary(self, tmp_path):
        """Test exporting empty summary"""
        output_file = tmp_path / 'empty_summary.csv'
        export_alert_summary([], str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 1
        assert df.iloc[0]['count'] == 0
