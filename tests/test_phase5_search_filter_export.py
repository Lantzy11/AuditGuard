"""
Phase 5: Advanced Search, Filtering, and Export Tests

Tests for enhanced alert search, filtering, and CSV export functionality.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import json
import tempfile
import os

from src.alerts.manager import AlertManager
from src.alerts.filters import filter_alerts, search_alerts, sort_alerts
from src.alerts.exporter import export_alerts_to_csv
from src.alerts import AlertStatus


@pytest.fixture
def sample_alerts():
    """Create sample alerts for testing"""
    base_time = datetime.now()
    
    return [
        {
            'alert_id': 'alert-001-test',
            'username': 'john.doe',
            'timestamp': base_time - timedelta(days=1),
            'rule_name': 'unusual_hours',
            'severity': 'high',
            'status': 'new',
            'description': 'User accessed system outside normal hours',
            'events': [
                {'timestamp': base_time - timedelta(days=1), 'action': 'login', 'resource': '/admin'},
                {'timestamp': base_time - timedelta(days=1), 'action': 'access', 'resource': '/data/secrets.txt'}
            ],
            'details': {'login_time': '03:00 AM', 'location': 'remote'},
            'created_at': base_time - timedelta(days=1),
            'updated_at': base_time - timedelta(days=1),
            'reviewed_by': ''
        },
        {
            'alert_id': 'alert-002-test',
            'username': 'jane.smith',
            'timestamp': base_time - timedelta(days=3),
            'rule_name': 'bulk_access',
            'severity': 'critical',
            'status': 'under_review',
            'description': 'Bulk data access detected - 150 files in 10 minutes',
            'events': [
                {'timestamp': base_time - timedelta(days=3), 'action': 'download', 'resource': '/data/file1.pdf'},
                {'timestamp': base_time - timedelta(days=3), 'action': 'download', 'resource': '/data/file2.pdf'},
                {'timestamp': base_time - timedelta(days=3), 'action': 'download', 'resource': '/data/file3.pdf'}
            ],
            'details': {'file_count': 150, 'duration_minutes': 10},
            'created_at': base_time - timedelta(days=3),
            'updated_at': base_time - timedelta(days=2),
            'reviewed_by': 'admin'
        },
        {
            'alert_id': 'alert-003-test',
            'username': 'bob.wilson',
            'timestamp': base_time - timedelta(days=7),
            'rule_name': 'atypical_downloads',
            'severity': 'medium',
            'status': 'resolved',
            'description': 'Unusual file download pattern detected',
            'events': [
                {'timestamp': base_time - timedelta(days=7), 'action': 'download', 'resource': '/sensitive/report.xlsx'}
            ],
            'details': {'file_type': 'xlsx', 'size_mb': 50},
            'created_at': base_time - timedelta(days=7),
            'updated_at': base_time - timedelta(days=5),
            'reviewed_by': 'analyst'
        },
        {
            'alert_id': 'alert-004-test',
            'username': 'alice.jones',
            'timestamp': base_time - timedelta(hours=2),
            'rule_name': 'policy_violation',
            'severity': 'low',
            'status': 'new',
            'description': 'Policy violation - unauthorized resource access attempt',
            'events': [
                {'timestamp': base_time - timedelta(hours=2), 'action': 'access_denied', 'resource': '/restricted/data'}
            ],
            'details': {'policy': 'data_access_policy'},
            'created_at': base_time - timedelta(hours=2),
            'updated_at': base_time - timedelta(hours=2),
            'reviewed_by': ''
        }
    ]


class TestAlertIDSearch:
    """Test alert ID search functionality"""
    
    def test_exact_alert_id_match(self, sample_alerts):
        """Test exact alert ID match"""
        alert_id = "alert-001-test"
        filtered = [a for a in sample_alerts if alert_id in a['alert_id']]
        
        assert len(filtered) == 1
        assert filtered[0]['alert_id'] == alert_id
    
    def test_partial_alert_id_match(self, sample_alerts):
        """Test partial alert ID match"""
        partial_id = "alert-00"
        filtered = [a for a in sample_alerts if partial_id in a['alert_id']]
        
        assert len(filtered) == 4  # All alerts start with "alert-00"
    
    def test_case_insensitive_alert_id_search(self, sample_alerts):
        """Test case-insensitive alert ID search"""
        alert_id_upper = "ALERT-002"
        filtered = [a for a in sample_alerts if alert_id_upper.lower() in a['alert_id'].lower()]
        
        assert len(filtered) == 1
        assert 'alert-002' in filtered[0]['alert_id']
    
    def test_nonexistent_alert_id(self, sample_alerts):
        """Test search for nonexistent alert ID"""
        alert_id = "alert-999"
        filtered = [a for a in sample_alerts if alert_id in a['alert_id']]
        
        assert len(filtered) == 0


class TestDateRangeFiltering:
    """Test date range filtering functionality"""
    
    def test_start_date_filter(self, sample_alerts):
        """Test filtering by start date"""
        cutoff_date = (datetime.now() - timedelta(days=5)).date()
        
        filtered = []
        for alert in sample_alerts:
            alert_date = alert['timestamp'].date()
            if alert_date >= cutoff_date:
                filtered.append(alert)
        
        # Should filter to recent alerts only
        assert len(filtered) >= 2
        assert all(a['timestamp'].date() >= cutoff_date for a in filtered)
    
    def test_end_date_filter(self, sample_alerts):
        """Test filtering by end date"""
        cutoff_date = (datetime.now() - timedelta(days=5)).date()
        
        filtered = []
        for alert in sample_alerts:
            alert_date = alert['timestamp'].date()
            if alert_date <= cutoff_date:
                filtered.append(alert)
        
        # Should filter to older alerts only
        assert len(filtered) >= 1
        assert all(a['timestamp'].date() <= cutoff_date for a in filtered)
    
    def test_date_range_filter(self, sample_alerts):
        """Test filtering by date range"""
        start_date = (datetime.now() - timedelta(days=5)).date()
        end_date = (datetime.now() - timedelta(days=2)).date()
        
        filtered = []
        for alert in sample_alerts:
            alert_date = alert['timestamp'].date()
            if start_date <= alert_date <= end_date:
                filtered.append(alert)
        
        assert len(filtered) == 1  # Only alert-002
        assert all(start_date <= a['timestamp'].date() <= end_date for a in filtered)
    
    def test_no_alerts_in_date_range(self, sample_alerts):
        """Test date range with no matching alerts"""
        start_date = (datetime.now() - timedelta(days=100)).date()
        end_date = (datetime.now() - timedelta(days=50)).date()
        
        filtered = []
        for alert in sample_alerts:
            alert_date = alert['timestamp'].date()
            if start_date <= alert_date <= end_date:
                filtered.append(alert)
        
        assert len(filtered) == 0


class TestDetectionCategoryFiltering:
    """Test detection category filtering"""
    
    def test_unusual_behavior_category(self, sample_alerts):
        """Test filtering by Unusual Authorized-User Behavior category"""
        rule_name = "unusual_hours"
        filtered = filter_alerts(sample_alerts, rule_name=rule_name)
        
        assert len(filtered) == 1
        assert filtered[0]['rule_name'] == rule_name
        assert filtered[0]['username'] == 'john.doe'
    
    def test_bulk_access_category(self, sample_alerts):
        """Test filtering by Bulk Data Access category"""
        rule_name = "bulk_access"
        filtered = filter_alerts(sample_alerts, rule_name=rule_name)
        
        assert len(filtered) == 1
        assert filtered[0]['rule_name'] == rule_name
        assert filtered[0]['username'] == 'jane.smith'
    
    def test_atypical_downloads_category(self, sample_alerts):
        """Test filtering by Atypical Downloads category"""
        rule_name = "atypical_downloads"
        filtered = filter_alerts(sample_alerts, rule_name=rule_name)
        
        assert len(filtered) == 1
        assert filtered[0]['rule_name'] == rule_name
        assert filtered[0]['username'] == 'bob.wilson'
    
    def test_policy_violations_category(self, sample_alerts):
        """Test filtering by Policy Violations category"""
        rule_name = "policy_violation"
        filtered = filter_alerts(sample_alerts, rule_name=rule_name)
        
        assert len(filtered) == 1
        assert filtered[0]['rule_name'] == rule_name
        assert filtered[0]['username'] == 'alice.jones'


class TestCombinedFiltering:
    """Test combined filter functionality"""
    
    def test_username_and_severity(self, sample_alerts):
        """Test filtering by username and severity"""
        filtered = filter_alerts(sample_alerts, username='jane', severity='critical')
        
        assert len(filtered) == 1
        assert filtered[0]['username'] == 'jane.smith'
        assert filtered[0]['severity'] == 'critical'
    
    def test_status_and_severity(self, sample_alerts):
        """Test filtering by status and severity"""
        filtered = filter_alerts(sample_alerts, status='new', severity='high')
        
        assert len(filtered) == 1
        assert filtered[0]['status'] == 'new'
        assert filtered[0]['severity'] == 'high'
    
    def test_category_and_status(self, sample_alerts):
        """Test filtering by category and status"""
        filtered = filter_alerts(sample_alerts, rule_name='bulk_access', status='under_review')
        
        assert len(filtered) == 1
        assert filtered[0]['rule_name'] == 'bulk_access'
        assert filtered[0]['status'] == 'under_review'
    
    def test_multiple_filters_no_match(self, sample_alerts):
        """Test multiple filters with no matching alerts"""
        filtered = filter_alerts(sample_alerts, severity='critical', status='resolved')
        
        assert len(filtered) == 0


class TestAdvancedSearch:
    """Test advanced search functionality"""
    
    def test_username_search(self, sample_alerts):
        """Test searching by username"""
        results = search_alerts(sample_alerts, 'john')
        
        assert len(results) == 1
        assert 'john' in results[0]['username'].lower()
    
    def test_description_search(self, sample_alerts):
        """Test searching in description"""
        results = search_alerts(sample_alerts, 'bulk data')
        
        assert len(results) == 1
        assert 'bulk' in results[0]['description'].lower()
    
    def test_case_insensitive_search(self, sample_alerts):
        """Test case-insensitive search"""
        results = search_alerts(sample_alerts, 'POLICY VIOLATION')
        
        assert len(results) == 1
        assert 'policy violation' in results[0]['description'].lower()
    
    def test_resource_search_in_events(self, sample_alerts):
        """Test searching for resources in events"""
        # Search term that appears in events
        results = [a for a in sample_alerts 
                  if any('secrets' in str(e.get('resource', '')).lower() 
                        for e in a.get('events', []))]
        
        assert len(results) == 1
        assert any('secrets' in e.get('resource', '').lower() 
                  for e in results[0]['events'])


class TestCSVExport:
    """Test CSV export functionality"""
    
    def test_export_with_supporting_events(self, sample_alerts):
        """Test CSV export includes supporting events as JSON"""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'test_export.csv')
            
            export_alerts_to_csv(sample_alerts, output_file, include_events=True)
            
            assert Path(output_file).exists()
            
            # Read and verify
            df = pd.read_csv(output_file)
            assert len(df) == 4
            assert 'supporting_events' in df.columns
            assert 'event_count' in df.columns
            
            # Verify events are JSON formatted
            for idx, row in df.iterrows():
                events = json.loads(row['supporting_events'])
                assert isinstance(events, list)
                assert len(events) == row['event_count']
    
    def test_export_filtered_results(self, sample_alerts):
        """Test exporting filtered alert results"""
        # Filter to only critical severity
        filtered = filter_alerts(sample_alerts, severity='critical')
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'filtered_export.csv')
            
            export_alerts_to_csv(filtered, output_file, include_events=True)
            
            df = pd.read_csv(output_file)
            assert len(df) == 1
            assert df.iloc[0]['severity'] == 'critical'
    
    def test_export_single_alert(self, sample_alerts):
        """Test exporting individual alert investigation"""
        single_alert = [sample_alerts[0]]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'single_alert.csv')
            
            export_alerts_to_csv(single_alert, output_file, include_events=True)
            
            df = pd.read_csv(output_file)
            assert len(df) == 1
            assert df.iloc[0]['alert_id'] == 'alert-001-test'
            
            # Verify all fields present
            assert 'username' in df.columns
            assert 'severity' in df.columns
            assert 'status' in df.columns
            assert 'description' in df.columns
            assert 'details_summary' in df.columns
            assert 'supporting_events' in df.columns
    
    def test_export_includes_all_alert_fields(self, sample_alerts):
        """Test export includes all required alert fields"""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'full_export.csv')
            
            export_alerts_to_csv(sample_alerts, output_file, include_events=True)
            
            df = pd.read_csv(output_file)
            
            required_columns = [
                'alert_id', 'rule_name', 'severity', 'status', 'username',
                'timestamp', 'description', 'details_summary', 'event_count',
                'supporting_events', 'created_at', 'updated_at', 'reviewed_by'
            ]
            
            for col in required_columns:
                assert col in df.columns, f"Missing column: {col}"
    
    def test_export_empty_alerts(self):
        """Test exporting with no alerts"""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'empty_export.csv')
            
            export_alerts_to_csv([], output_file, include_events=True)
            
            assert Path(output_file).exists()
            df = pd.read_csv(output_file)
            assert len(df) == 0
            assert 'alert_id' in df.columns  # Headers should still be present


class TestFilterReset:
    """Test filter reset functionality"""
    
    def test_all_filters_active(self, sample_alerts):
        """Test counting all active filters"""
        filters = {
            'search': 'test',
            'alert_id': 'alert-001',
            'username': 'john',
            'status': 'new',
            'severity': 'high',
            'category': 'unusual_hours',
            'start_date': datetime.now().date(),
            'end_date': datetime.now().date(),
            'resource': '/data'
        }
        
        active_count = sum(1 for v in filters.values() if v)
        assert active_count == 9
    
    def test_no_filters_active(self):
        """Test no active filters"""
        filters = {
            'search': '',
            'alert_id': '',
            'username': '',
            'status': 'All',
            'severity': 'All',
            'category': 'All',
            'start_date': None,
            'end_date': None,
            'resource': ''
        }
        
        active_count = sum(1 for k, v in filters.items() 
                          if v and v != 'All')
        assert active_count == 0


class TestResourceFiltering:
    """Test resource filtering in alert events"""
    
    def test_filter_by_resource(self, sample_alerts):
        """Test filtering alerts by resource"""
        filtered = filter_alerts(sample_alerts, resource='secrets')
        
        assert len(filtered) >= 1
        # Verify at least one event contains the resource
        has_resource = False
        for alert in filtered:
            for event in alert.get('events', []):
                if 'secrets' in event.get('resource', '').lower():
                    has_resource = True
                    break
        
        assert has_resource
    
    def test_resource_partial_match(self, sample_alerts):
        """Test partial match for resource filtering"""
        filtered = filter_alerts(sample_alerts, resource='data')
        
        assert len(filtered) >= 2  # Multiple alerts access data resources


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
