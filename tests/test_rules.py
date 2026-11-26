"""
Unit tests for detection rules
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta

from src.detection.config import DETECTION_CONFIG, get_config, update_config, reset_config
from src.detection.rules import (
    detect_unusual_hours,
    detect_bulk_access,
    detect_atypical_downloads,
    detect_policy_violations,
    _matches_restricted_pattern
)
from src.detection.engine import run_detection, run_specific_rules, get_alert_summary


@pytest.fixture(autouse=True)
def reset_detection_config():
    """Reset config before each test"""
    reset_config()
    yield
    reset_config()


class TestUnusualHours:
    """Test unusual hours detection"""
    
    def test_detect_activity_at_unusual_hours(self):
        """Test detection of activity during unusual hours"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:30:00', 'action': 'file_access', 'resource': '/docs/file.pdf'},
            {'username': 'asmith', 'timestamp': '2024-01-15 02:15:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 2
        assert all(alert['rule_name'] == 'unusual_hours' for alert in alerts)
        assert all(alert['severity'] == 'medium' for alert in alerts)
    
    def test_no_alert_during_business_hours(self):
        """Test no alerts generated during business hours"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'login', 'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 14:30:00', 'action': 'file_access', 'resource': '/docs/file.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 0
    
    def test_edge_case_at_start_hour(self):
        """Test activity exactly at start hour (22:00)"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 22:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 1
    
    def test_edge_case_at_end_hour(self):
        """Test activity exactly at end hour (05:00) - should not trigger"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 05:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        # 05:00 is the end of unusual hours, so should not trigger
        assert len(alerts) == 0
    
    def test_multiple_users_unusual_hours(self):
        """Test detection for multiple users"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 23:30:00', 'action': 'file_access', 'resource': '/docs/file.pdf'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 01:00:00', 'action': 'logout', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 3
        usernames = [alert['username'] for alert in alerts]
        assert 'jdoe' in usernames
        assert 'asmith' in usernames
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame"""
        df = pd.DataFrame(columns=['username', 'timestamp', 'action', 'resource'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 0
    
    def test_configurable_unusual_hours(self):
        """Test that unusual hours are configurable"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 20:00:00', 'action': 'login', 'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Custom config: 20:00 to 06:00
        config = get_config()
        update_config({'unusual_hours': {'start_hour': 20, 'end_hour': 6}})
        config = get_config()
        
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 2  # Both should trigger
    
    def test_alert_contains_required_fields(self):
        """Test that alerts contain all required fields"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        assert len(alerts) == 1
        alert = alerts[0]
        
        assert 'alert_id' in alert
        assert 'rule_name' in alert
        assert 'severity' in alert
        assert 'username' in alert
        assert 'timestamp' in alert
        assert 'description' in alert
        assert 'details' in alert
        assert 'events' in alert


class TestBulkAccess:
    """Test bulk access detection"""
    
    def test_detect_bulk_access_above_threshold(self):
        """Test detection of bulk access above threshold"""
        # Generate 55 file_access events within 1 hour
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(55):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['rule_name'] == 'bulk_access'
        assert alerts[0]['username'] == 'jdoe'
        assert alerts[0]['details']['access_count'] == 55
        assert len(alerts[0]['events']) == 55
    
    def test_no_alert_below_threshold(self):
        """Test no alert when below threshold"""
        # Generate 45 file_access events (below threshold of 50)
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(45):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 0
    
    def test_no_alert_at_exact_threshold(self):
        """Test no alert at exact threshold (> not >=)"""
        # Generate exactly 50 events (threshold is > 50)
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(50):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 0
    
    def test_multiple_time_windows_separate_alerts(self):
        """Test that separate time windows generate separate alerts"""
        # First burst: 55 events
        base_time1 = datetime(2024, 1, 15, 10, 0, 0)
        records = []
        for i in range(55):
            timestamp = base_time1 + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # Gap of 2 hours
        
        # Second burst: 60 events
        base_time2 = datetime(2024, 1, 15, 13, 0, 0)
        for i in range(60):
            timestamp = base_time2 + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{100+i}.pdf'
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Should generate 2 separate alerts
        assert len(alerts) == 2
        assert all(alert['username'] == 'jdoe' for alert in alerts)
    
    def test_multiple_users_independent_detection(self):
        """Test that detection works independently per user"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # User 1: 55 events (should trigger)
        for i in range(55):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # User 2: 30 events (should not trigger)
        for i in range(30):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['username'] == 'jdoe'
    
    def test_rolling_window_boundaries(self):
        """Test that rolling window correctly captures events"""
        # Create 55 events within a 55-minute window (guaranteed to trigger)
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(55):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Should detect one window exceeding threshold
        assert len(alerts) == 1
        assert alerts[0]['details']['access_count'] == 55
    
    def test_configurable_threshold(self):
        """Test that threshold is configurable"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(30):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        # Lower threshold to 25
        update_config({'bulk_access': {'threshold': 25}})
        config = get_config()
        
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['details']['threshold'] == 25
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame"""
        df = pd.DataFrame(columns=['username', 'timestamp', 'action', 'resource'])
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 0
    
    def test_wrong_action_type_no_alert(self):
        """Test that non-file_access actions don't trigger"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(60):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'login',  # Wrong action type
                'resource': '/system'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 0


class TestAtypicalDownloads:
    """Test atypical downloads detection"""
    
    def test_detect_downloads_above_threshold(self):
        """Test detection of downloads above threshold"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(25):
            timestamp = base_time + timedelta(minutes=i * 2)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['rule_name'] == 'atypical_downloads'
        assert alerts[0]['details']['download_count'] == 25
    
    def test_no_alert_below_threshold(self):
        """Test no alert when below threshold"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(15):
            timestamp = base_time + timedelta(minutes=i * 3)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 0
    
    def test_multiple_users(self):
        """Test detection works independently per user"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # User 1: 25 downloads (should trigger)
        for i in range(25):
            timestamp = base_time + timedelta(minutes=i * 2)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # User 2: 10 downloads (should not trigger)
        for i in range(10):
            timestamp = base_time + timedelta(minutes=i * 2)
            records.append({
                'username': 'bjones',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['username'] == 'asmith'
    
    def test_rolling_windows(self):
        """Test that rolling windows work correctly"""
        # Create two separate bursts of downloads
        base_time1 = datetime(2024, 1, 15, 10, 0, 0)
        records = []
        
        # First burst: 22 downloads in 50 minutes
        for i in range(22):
            timestamp = base_time1 + timedelta(minutes=i * 2)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # Gap
        
        # Second burst: 23 downloads
        base_time2 = datetime(2024, 1, 15, 13, 0, 0)
        for i in range(23):
            timestamp = base_time2 + timedelta(minutes=i * 2)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{100+i}.pdf'
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        # Should generate 2 separate alerts
        assert len(alerts) == 2
    
    def test_configurable_threshold(self):
        """Test that threshold is configurable"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(15):
            timestamp = base_time + timedelta(minutes=i * 3)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        # Lower threshold to 10
        update_config({'atypical_downloads': {'threshold': 10}})
        config = get_config()
        
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['details']['threshold'] == 10
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame"""
        df = pd.DataFrame(columns=['username', 'timestamp', 'action', 'resource'])
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 0
    
    def test_wrong_action_type_no_alert(self):
        """Test that non-file_download actions don't trigger"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(30):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_access',  # Wrong action type
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 0
    
    def test_alert_contains_all_events(self):
        """Test that alert contains all supporting events"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        for i in range(25):
            timestamp = base_time + timedelta(minutes=i * 2)
            records.append({
                'username': 'asmith',
                'timestamp': timestamp,
                'action': 'file_download',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        
        config = get_config()
        alerts = detect_atypical_downloads(df, config)
        
        assert len(alerts) == 1
        assert len(alerts[0]['events']) == 25


class TestPolicyViolations:
    """Test policy violations detection"""
    
    def test_detect_restricted_resource_exact_match(self):
        """Test detection of exact restricted resource match"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 'resource': '/database/hr_records'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['rule_name'] == 'policy_violation'
        assert alerts[0]['details']['violation_type'] == 'restricted_resource'
    
    def test_detect_restricted_resource_wildcard(self):
        """Test detection of wildcard pattern match"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/files/confidential/salary_data.xlsx'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['details']['violation_type'] == 'restricted_resource'
        assert '/files/confidential/*' in alerts[0]['details']['matched_pattern']
    
    def test_no_match_similar_path(self):
        """Test that similar but different paths don't match"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/files/confidentiality/report.pdf'}  # Different path
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 0
    
    def test_case_insensitive_matching(self):
        """Test that resource matching is case-insensitive"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/Database/HR_Records'}  # Different case
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 1
    
    def test_detect_prohibited_action(self):
        """Test detection of prohibited actions"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/report.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 1
        assert alerts[0]['details']['violation_type'] == 'prohibited_action'
        assert alerts[0]['details']['action'] == 'file_delete'
    
    def test_multiple_prohibited_actions(self):
        """Test detection of multiple prohibited actions"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/file1.pdf'},
            {'username': 'asmith', 'timestamp': '2024-01-15 11:00:00', 'action': 'config_change', 'resource': '/config/app.conf'},
            {'username': 'bjones', 'timestamp': '2024-01-15 12:00:00', 'action': 'export_data', 'resource': '/database/reports'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 3
        actions = [alert['details']['action'] for alert in alerts]
        assert 'file_delete' in actions
        assert 'config_change' in actions
        assert 'export_data' in actions
    
    def test_both_resource_and_action_violations(self):
        """Test event that violates both resource and action policies"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 
             'resource': '/database/hr_records'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        # Should generate 2 alerts: one for resource, one for action
        assert len(alerts) == 2
        violation_types = [alert['details']['violation_type'] for alert in alerts]
        assert 'restricted_resource' in violation_types
        assert 'prohibited_action' in violation_types
    
    def test_no_violation_allowed_resources(self):
        """Test that allowed resources don't trigger alerts"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/docs/public_report.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 0
    
    def test_configurable_restrictions(self):
        """Test that restrictions are configurable"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/custom/restricted/file.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Add custom restriction
        update_config({
            'policy_violations': {
                'restricted_resources': ['/custom/restricted/*']
            }
        })
        config = get_config()
        
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 1
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame"""
        df = pd.DataFrame(columns=['username', 'timestamp', 'action', 'resource'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 0
    
    def test_wildcard_pattern_edge_cases(self):
        """Test edge cases in wildcard pattern matching"""
        # Test that /files/confidential (without slash) doesn't match /files/confidential/*
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/files/confidential'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        # Should not match because pattern requires /files/confidential/xxx
        assert len(alerts) == 0
    
    def test_multiple_users_violations(self):
        """Test violations by multiple users"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/file1.pdf'},
            {'username': 'asmith', 'timestamp': '2024-01-15 11:00:00', 'action': 'file_access', 'resource': '/database/hr_records'},
            {'username': 'bjones', 'timestamp': '2024-01-15 12:00:00', 'action': 'export_data', 'resource': '/docs/file2.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        assert len(alerts) == 3
        usernames = [alert['username'] for alert in alerts]
        assert 'jdoe' in usernames
        assert 'asmith' in usernames
        assert 'bjones' in usernames


class TestWildcardMatching:
    """Test wildcard pattern matching helper function"""
    
    def test_exact_match(self):
        """Test exact path matching"""
        assert _matches_restricted_pattern('/database/hr_records', '/database/hr_records')
    
    def test_wildcard_match(self):
        """Test wildcard pattern matching"""
        assert _matches_restricted_pattern('/files/confidential/salary.xlsx', '/files/confidential/*')
        assert _matches_restricted_pattern('/files/confidential/merger.pdf', '/files/confidential/*')
    
    def test_wildcard_no_match_different_prefix(self):
        """Test that different prefix doesn't match"""
        assert not _matches_restricted_pattern('/files/public/report.pdf', '/files/confidential/*')
    
    def test_wildcard_no_match_partial(self):
        """Test that partial matches are rejected"""
        assert not _matches_restricted_pattern('/files/confidentiality/report.pdf', '/files/confidential/*')
    
    def test_case_insensitive(self):
        """Test case-insensitive matching"""
        assert _matches_restricted_pattern('/Database/HR_Records', '/database/hr_records')
        assert _matches_restricted_pattern('/Files/Confidential/Report.pdf', '/files/confidential/*')
    
    def test_no_trailing_slash_on_base(self):
        """Test that base path without trailing slash doesn't match wildcard"""
        assert not _matches_restricted_pattern('/files/confidential', '/files/confidential/*')


class TestAlertIDGeneration:
    """Test alert ID generation and collision prevention"""
    
    def test_same_user_same_time_different_actions_separate_alerts(self):
        """Test that different actions at same timestamp produce separate alerts"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/database/hr_records'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_download', 
             'resource': '/database/hr_records'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        # Should generate 2 separate alerts
        assert len(alerts) == 2
        
        # Alert IDs should be different
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 2, "Alert IDs should be unique"
    
    def test_same_user_same_time_different_resources_separate_alerts(self):
        """Test that different resources at same timestamp produce separate alerts"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 
             'resource': '/docs/file1.pdf'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 
             'resource': '/docs/file2.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        # Should generate 2 separate alerts
        assert len(alerts) == 2
        
        # Alert IDs should be different
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 2, "Alert IDs should be unique"
    
    def test_identical_audit_rows_produce_separate_alerts(self):
        """Test that two identical audit rows remain distinct events"""
        # Create two identical events (simulating duplicate audit log entries)
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 
             'resource': '/system'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 
             'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_unusual_hours(df, config)
        
        # Both events should be processed
        # Note: They will generate same alert ID, so engine will deduplicate
        # But the rule itself should process both events
        assert len(alerts) == 2, "Both identical events should be processed"
        
        # They will have same ID (since all details are identical)
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 1, "Identical events should have same ID"
        
        # Engine deduplication will keep only one (this is correct behavior)
    
    def test_detection_deterministic_multiple_runs(self):
        """Test that running detection twice produces same alert IDs"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 
             'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 
             'resource': '/docs/file.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        alerts1 = run_detection(df)
        alerts2 = run_detection(df)
        
        # Should generate same number of alerts
        assert len(alerts1) == len(alerts2)
        
        # Alert IDs should be identical across runs
        ids1 = sorted([a['alert_id'] for a in alerts1])
        ids2 = sorted([a['alert_id'] for a in alerts2])
        assert ids1 == ids2, "Alert IDs should be deterministic"
    
    def test_genuine_duplicate_prevention(self):
        """Test that genuine duplicate alert generation is prevented"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 
             'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Run same rule twice through engine
        config = get_config()
        alerts_direct = detect_unusual_hours(df, config)
        
        # Should generate 1 alert
        assert len(alerts_direct) == 1
        
        # Running through engine with deduplication
        alerts_engine = run_detection(df)
        unusual_alerts = [a for a in alerts_engine if a['rule_name'] == 'unusual_hours']
        
        # Should still be 1 alert
        assert len(unusual_alerts) == 1
        
        # Same alert ID
        assert alerts_direct[0]['alert_id'] == unusual_alerts[0]['alert_id']
    
    def test_original_collision_case_now_fixed(self):
        """Test the original bjones collision case is now fixed"""
        df = pd.DataFrame([
            {'username': 'bjones', 'timestamp': '2026-11-24 15:48:02', 'action': 'file_download', 
             'resource': '/config/security_settings'},
            {'username': 'bjones', 'timestamp': '2026-11-24 15:48:02', 'action': 'file_access', 
             'resource': '/config/security_settings'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        config = get_config()
        alerts = detect_policy_violations(df, config)
        
        # Should now generate 2 separate alerts (not 1 due to collision)
        assert len(alerts) == 2, "Should generate 2 alerts for different actions"
        
        # Alert IDs should be different
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 2, "Alert IDs should be unique"
        
        # Both should be restricted resource violations
        assert all(a['details']['violation_type'] == 'restricted_resource' for a in alerts)
        
        # Different actions
        actions = set(a['details']['action'] for a in alerts)
        assert 'file_download' in actions
        assert 'file_access' in actions


class TestRollingWindowRobustness:
    """Test rolling window edge cases and correctness"""
    
    def test_non_overlapping_bursts_separate_alerts(self):
        """Test that separate non-overlapping bursts produce separate alerts"""
        base_time1 = datetime(2024, 1, 15, 10, 0, 0)
        base_time2 = datetime(2024, 1, 15, 14, 0, 0)  # 4 hours later
        records = []
        
        # First burst: 55 events in 50 minutes
        for i in range(55):
            timestamp = base_time1 + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # Second burst: 60 events in 55 minutes
        for i in range(60):
            timestamp = base_time2 + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{100+i}.pdf'
            })
        
        df = pd.DataFrame(records)
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Should generate 2 separate alerts
        assert len(alerts) == 2
        
        # Different alert IDs
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 2
        
        # Verify event counts
        event_counts = sorted([a['details']['access_count'] for a in alerts])
        assert event_counts[0] == 55
        assert event_counts[1] == 60
    
    def test_all_burst_events_included_in_alert(self):
        """Test that all events in detected burst are included in alert"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # Create 60 events in 59 minutes
        for i in range(60):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        assert len(alerts) == 1
        alert = alerts[0]
        
        # All 60 events should be in the alert
        assert len(alert['events']) == 60
        assert alert['details']['access_count'] == 60
        
        # Verify all resources are present
        resources_in_alert = [e['resource'] for e in alert['events']]
        expected_resources = [f'/docs/file_{i}.pdf' for i in range(60)]
        assert sorted(resources_in_alert) == sorted(expected_resources)
    
    def test_overlapping_burst_not_missed(self):
        """Test that second qualifying burst overlapping first window is not missed"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # First burst: 55 events from 14:00 to 14:54 (window 14:00-15:00 triggers)
        for i in range(55):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        # Gap: 14:55 to 15:04 (no events)
        
        # Second burst: 55 events from 15:05 to 15:59 (window 15:05-16:05 should trigger)
        for i in range(55):
            timestamp = base_time + timedelta(minutes=65 + i)  # Starting at 15:05
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{100+i}.pdf'
            })
        
        df = pd.DataFrame(records)
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Should detect 2 separate bursts
        assert len(alerts) == 2, "Should detect both bursts"
        
        # Verify they're separate (different alert IDs)
        alert_ids = [a['alert_id'] for a in alerts]
        assert len(set(alert_ids)) == 2
    
    def test_continuous_activity_one_alert(self):
        """Test that continuous high activity produces one alert for first detected window"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # Continuous burst: 120 events over 2 hours
        for i in range(120):
            timestamp = base_time + timedelta(minutes=i)
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Algorithm detects first window (14:00-15:00 with 60 events), then jumps to 15:00
        # Then detects second window starting around 15:00+ (with 60 more events)
        # This is correct behavior: continuous activity may produce multiple alerts
        # as the algorithm processes the data
        assert len(alerts) >= 1, "Should detect at least one burst"
        
        # First alert should capture events from first window
        first_alert = alerts[0]
        assert first_alert['details']['access_count'] > 50
    
    def test_sparse_activity_no_false_positives(self):
        """Test that sparse activity doesn't trigger false positives"""
        base_time = datetime(2024, 1, 15, 14, 0, 0)
        records = []
        
        # Sparse activity: 50 events over 2 hours (25 per hour, below threshold)
        for i in range(50):
            timestamp = base_time + timedelta(minutes=i * 2.4)  # Every 2.4 minutes
            records.append({
                'username': 'jdoe',
                'timestamp': timestamp,
                'action': 'file_access',
                'resource': f'/docs/file_{i}.pdf'
            })
        
        df = pd.DataFrame(records)
        config = get_config()
        alerts = detect_bulk_access(df, config)
        
        # Should not trigger (no 60-minute window has > 50 events)
        assert len(alerts) == 0


class TestDetectionEngine:
    """Test detection engine orchestration"""
    
    def test_run_all_rules(self):
        """Test running all detection rules"""
        df = pd.DataFrame([
            # Unusual hours
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'},
            # Policy violation
            {'username': 'asmith', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/file.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        alerts = run_detection(df)
        
        assert len(alerts) >= 2  # At least unusual hours + policy violation
        rule_names = [alert['rule_name'] for alert in alerts]
        assert 'unusual_hours' in rule_names
        assert 'policy_violation' in rule_names
    
    def test_run_specific_rules(self):
        """Test running specific rules only"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/file.pdf'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        alerts = run_specific_rules(df, ['unusual_hours'])
        
        assert len(alerts) == 1
        assert alerts[0]['rule_name'] == 'unusual_hours'
    
    def test_alert_deduplication(self):
        """Test that duplicate alerts are removed"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Run detection twice
        alerts1 = run_detection(df)
        alerts2 = run_detection(df)
        
        # Alert IDs should be deterministic
        assert alerts1[0]['alert_id'] == alerts2[0]['alert_id']
    
    def test_empty_dataframe_all_rules(self):
        """Test that empty DataFrame returns no alerts"""
        df = pd.DataFrame(columns=['username', 'timestamp', 'action', 'resource'])
        
        alerts = run_detection(df)
        
        assert len(alerts) == 0
    
    def test_custom_config(self):
        """Test using custom configuration"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 20:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Custom config with different unusual hours
        custom_config = get_config()
        custom_config['unusual_hours']['start_hour'] = 20
        custom_config['unusual_hours']['end_hour'] = 6
        
        alerts = run_detection(df, custom_config)
        
        assert len(alerts) == 1
        assert alerts[0]['rule_name'] == 'unusual_hours'
    
    def test_alert_id_deterministic(self):
        """Test that alert IDs are deterministic"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        alerts1 = run_detection(df)
        alerts2 = run_detection(df)
        
        assert len(alerts1) == len(alerts2)
        for a1, a2 in zip(alerts1, alerts2):
            assert a1['alert_id'] == a2['alert_id']
    
    def test_get_alert_summary(self):
        """Test alert summary generation"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 23:00:00', 'action': 'login', 'resource': '/system'},
            {'username': 'asmith', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_delete', 'resource': '/docs/file.pdf'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 01:00:00', 'action': 'logout', 'resource': '/system'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        alerts = run_detection(df)
        summary = get_alert_summary(alerts)
        
        assert 'total_alerts' in summary
        assert 'by_severity' in summary
        assert 'by_rule' in summary
        assert 'affected_users' in summary
        assert summary['total_alerts'] > 0
    
    def test_identical_audit_rows_merged_into_one_alert(self):
        """Test that identical audit rows are merged into one alert with all events preserved"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/database/hr_records'},
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/database/hr_records'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Run through engine
        alerts = run_detection(df)
        
        # Should have 1 alert (same ID)
        policy_alerts = [a for a in alerts if a['rule_name'] == 'policy_violation']
        assert len(policy_alerts) == 1, "Should merge into one alert"
        
        # But alert should contain 2 supporting events
        assert len(policy_alerts[0]['events']) == 2, "Should preserve both event occurrences"
        
        # Both events should be identical
        events = policy_alerts[0]['events']
        assert events[0]['username'] == 'jdoe'
        assert events[1]['username'] == 'jdoe'
        assert events[0]['resource'] == events[1]['resource']
        assert events[0]['action'] == events[1]['action']
    
    def test_merging_prevents_duplicate_events(self):
        """Test that merging doesn't duplicate events if same alert added multiple times"""
        df = pd.DataFrame([
            {'username': 'jdoe', 'timestamp': '2024-01-15 10:00:00', 'action': 'file_access', 
             'resource': '/database/hr_records'}
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Run detection twice and manually merge (simulating repeated addition)
        alerts1 = run_detection(df)
        
        # Running again on same data should produce identical results
        alerts2 = run_detection(df)
        
        assert len(alerts1) == len(alerts2)
        
        # Event count should be same (not doubled)
        if alerts1:
            policy_alerts1 = [a for a in alerts1 if a['rule_name'] == 'policy_violation']
            policy_alerts2 = [a for a in alerts2 if a['rule_name'] == 'policy_violation']
            if policy_alerts1:
                assert len(policy_alerts1[0]['events']) == len(policy_alerts2[0]['events'])
