"""
Phase 4: Integration Test

Simulates the complete workflow without requiring Streamlit browser interaction.
Tests the integration of all components.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from io import StringIO

# Phase 1 imports
from src.data import load_audit_log

# Phase 2 imports
from src.detection import run_detection
from src.detection.config import get_config

# Phase 3 imports
from src.alerts import AlertManager, AlertStatus

# Phase 4 imports
from app.utils.auth import authenticate, has_permission, Permission, Role


class TestFullWorkflowIntegration:
    """Test complete workflow from authentication to alert export"""
    
    def setup_method(self):
        """Reset demo users before each test to avoid pollution"""
        from app.utils.auth import _hash_password, DEMO_USERS, User
        # Reset to known state
        DEMO_USERS.clear()
        DEMO_USERS['admin'] = User(
            username="admin",
            password_hash=_hash_password("admin123"),
            role=Role.ADMINISTRATOR,
            full_name="System Administrator",
            email="admin@auditguard.local"
        )
        DEMO_USERS['analyst'] = User(
            username="analyst",
            password_hash=_hash_password("analyst123"),
            role=Role.ANALYST,
            full_name="Security Analyst",
            email="analyst@auditguard.local"
        )
        DEMO_USERS['viewer'] = User(
            username="viewer",
            password_hash=_hash_password("viewer123"),
            role=Role.VIEWER,
            full_name="Dashboard Viewer",
            email="viewer@auditguard.local"
        )
    
    def test_complete_analyst_workflow(self):
        """
        Test complete workflow as Security Analyst:
        1. Authenticate as analyst
        2. Load audit log
        3. Validate data
        4. Run detection
        5. Add alerts to manager
        6. Search and filter alerts
        7. Update alert status
        8. Export alerts
        """
        
        # Step 1: Authenticate as analyst
        user = authenticate("analyst", "analyst123")
        assert user is not None
        assert user.role == Role.ANALYST
        
        # Verify analyst permissions
        assert has_permission(user, Permission.VIEW_DASHBOARD)
        assert has_permission(user, Permission.UPLOAD_AUDIT_LOGS)
        assert has_permission(user, Permission.RUN_DETECTION)
        assert has_permission(user, Permission.UPDATE_ALERT_STATUS)
        assert not has_permission(user, Permission.EDIT_CONFIG)
        assert not has_permission(user, Permission.MANAGE_USERS)
        
        # Step 2: Create sample audit data
        audit_csv = """username,timestamp,action,resource
alice,2024-01-15 02:30:00,file_access,/projects/project_x/data.csv
alice,2024-01-15 02:31:00,file_access,/projects/project_x/report.pdf
alice,2024-01-15 02:32:00,file_access,/projects/project_x/analysis.xlsx
bob,2024-01-15 14:00:00,file_download,/shared/document1.pdf
bob,2024-01-15 14:01:00,file_download,/shared/document2.pdf
charlie,2024-01-15 15:00:00,file_access,/confidential/secrets.txt
"""
        
        # Step 3: Load and validate audit data
        audit_io = StringIO(audit_csv)
        result = load_audit_log(audit_io)
        
        assert result['valid'] is True
        assert result['statistics']['valid_records'] == 6
        audit_data = result['valid_records']
        
        # Step 4: Run detection
        config = get_config()
        alerts = run_detection(audit_data, config)
        
        assert len(alerts) > 0
        
        # Step 5: Add alerts to manager
        alert_manager = AlertManager()
        added_count = alert_manager.add_alerts(alerts)
        
        assert added_count == len(alerts)
        assert alert_manager.get_alert_count() == len(alerts)
        
        # Step 6: Search alerts
        from src.alerts import search_alerts, filter_alerts
        
        # Search by username
        alice_alerts = filter_alerts(alerts, username='alice')
        assert len(alice_alerts) > 0
        assert all(a['username'] == 'alice' for a in alice_alerts)
        
        # Step 7: Update alert status (requires permission)
        if has_permission(user, Permission.UPDATE_ALERT_STATUS):
            first_alert = alert_manager.get_all_alerts()[0]
            success = alert_manager.update_alert_status(
                first_alert['alert_id'],
                AlertStatus.UNDER_REVIEW,
                reviewed_by=user.username
            )
            assert success
            
            # Verify update
            updated_alert = alert_manager.get_alert(first_alert['alert_id'])
            assert updated_alert['status'] == 'under_review'
            assert updated_alert['reviewed_by'] == user.username
        
        # Step 8: Export alerts (requires permission)
        if has_permission(user, Permission.EXPORT_REPORTS):
            from src.alerts import export_alerts_to_csv
            import tempfile
            import os
            
            # Create temp file for export
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
                temp_path = f.name
            
            try:
                csv_path = export_alerts_to_csv(
                    alert_manager.get_all_alerts(),
                    temp_path,
                    include_events=True
                )
                assert csv_path == temp_path
                assert os.path.exists(csv_path)
                
                # Read and verify content
                with open(csv_path, 'r') as f:
                    csv_content = f.read()
                    assert 'alert_id' in csv_content
                    assert len(csv_content) > 0
            finally:
                # Clean up
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
    
    def test_complete_admin_workflow(self):
        """
        Test administrator workflow including user management and config changes
        """
        
        # Step 1: Authenticate as admin
        user = authenticate("admin", "admin123")
        assert user is not None
        assert user.role == Role.ADMINISTRATOR
        
        # Verify admin has all permissions
        all_permissions = [
            Permission.VIEW_DASHBOARD,
            Permission.VIEW_ALERTS,
            Permission.UPDATE_ALERT_STATUS,
            Permission.VIEW_AUDIT_LOGS,
            Permission.UPLOAD_AUDIT_LOGS,
            Permission.RUN_DETECTION,
            Permission.VIEW_CONFIG,
            Permission.EDIT_CONFIG,
            Permission.VIEW_USERS,
            Permission.MANAGE_USERS,
            Permission.VIEW_REPORTS,
            Permission.EXPORT_REPORTS,
        ]
        
        for permission in all_permissions:
            assert has_permission(user, permission)
        
        # Step 2: Verify can manage users
        from app.utils.auth import add_user, get_all_users, delete_user
        
        initial_count = len(get_all_users())
        
        success = add_user(
            username="testanalyst",
            password="test123",
            role=Role.ANALYST,
            full_name="Test Analyst",
            email="test@test.com"
        )
        assert success
        assert len(get_all_users()) == initial_count + 1
        
        # Clean up
        delete_user("testanalyst")
        assert len(get_all_users()) == initial_count
        
        # Step 3: Verify can modify configuration
        config = get_config()
        assert 'unusual_hours' in config
        
        # Admin can modify and validate config
        from app.pages.detection_config import validate_config
        
        modified_config = config.copy()
        modified_config['unusual_hours']['unusual_hours_start'] = 22
        
        errors = validate_config(modified_config)
        assert len(errors) == 0
    
    def test_viewer_restrictions(self):
        """
        Test that viewer cannot perform restricted actions
        """
        
        # Step 1: Authenticate as viewer
        user = authenticate("viewer", "viewer123")
        assert user is not None
        assert user.role == Role.VIEWER
        
        # Step 2: Verify viewer can only view
        assert has_permission(user, Permission.VIEW_DASHBOARD)
        assert has_permission(user, Permission.VIEW_ALERTS)
        assert has_permission(user, Permission.VIEW_AUDIT_LOGS)
        assert has_permission(user, Permission.VIEW_CONFIG)
        assert has_permission(user, Permission.VIEW_REPORTS)
        
        # Step 3: Verify viewer cannot modify
        assert not has_permission(user, Permission.UPDATE_ALERT_STATUS)
        assert not has_permission(user, Permission.UPLOAD_AUDIT_LOGS)
        assert not has_permission(user, Permission.RUN_DETECTION)
        assert not has_permission(user, Permission.EDIT_CONFIG)
        assert not has_permission(user, Permission.MANAGE_USERS)
        assert not has_permission(user, Permission.EXPORT_REPORTS)
        
        # Step 4: Create alerts and verify viewer cannot update
        alert_manager = AlertManager()
        audit_csv = """username,timestamp,action,resource
test,2024-01-15 02:00:00,file_access,/test.txt
"""
        audit_io = StringIO(audit_csv)
        result = load_audit_log(audit_io)
        audit_data = result['valid_records']
        
        config = get_config()
        alerts = run_detection(audit_data, config)
        
        if alerts:
            alert_manager.add_alerts(alerts)
            first_alert = alert_manager.get_all_alerts()[0]
            
            # Viewer should NOT be able to update status
            assert not has_permission(user, Permission.UPDATE_ALERT_STATUS)


class TestDashboardMetrics:
    """Test dashboard metric calculations"""
    
    def test_dashboard_metrics_from_alerts(self):
        """Dashboard should calculate correct metrics from AlertManager"""
        
        # Create sample alerts
        alert_manager = AlertManager()
        
        audit_csv = """username,timestamp,action,resource
user1,2024-01-15 02:00:00,file_access,/confidential/secret.txt
user1,2024-01-15 02:01:00,file_access,/confidential/data.csv
user2,2024-01-15 03:00:00,file_download,/shared/file.pdf
user3,2024-01-15 14:00:00,file_access,/projects/project.doc
"""
        
        audit_io = StringIO(audit_csv)
        result = load_audit_log(audit_io)
        audit_data = result['valid_records']
        
        config = get_config()
        alerts = run_detection(audit_data, config)
        
        if alerts:
            alert_manager.add_alerts(alerts)
            
            # Calculate metrics like dashboard would
            total_alerts = alert_manager.get_alert_count()
            assert total_alerts > 0
            
            summary = alert_manager.get_alert_summary()
            assert 'by_severity' in summary
            assert 'by_status' in summary
            
            # Verify metric consistency
            severity_total = sum(summary['by_severity'].values())
            assert severity_total == total_alerts


class TestPermissionEnforcement:
    """Test that permissions are enforced correctly"""
    
    def setup_method(self):
        """Reset demo users before each test to avoid pollution"""
        from app.utils.auth import _hash_password, DEMO_USERS, User
        # Reset to known state
        DEMO_USERS.clear()
        DEMO_USERS['admin'] = User(
            username="admin",
            password_hash=_hash_password("admin123"),
            role=Role.ADMINISTRATOR,
            full_name="System Administrator",
            email="admin@auditguard.local"
        )
        DEMO_USERS['analyst'] = User(
            username="analyst",
            password_hash=_hash_password("analyst123"),
            role=Role.ANALYST,
            full_name="Security Analyst",
            email="analyst@auditguard.local"
        )
        DEMO_USERS['viewer'] = User(
            username="viewer",
            password_hash=_hash_password("viewer123"),
            role=Role.VIEWER,
            full_name="Dashboard Viewer",
            email="viewer@auditguard.local"
        )
    
    def test_detection_config_requires_view_permission(self):
        """Detection config page should check VIEW_CONFIG permission"""
        
        viewer = authenticate("viewer", "viewer123")
        analyst = authenticate("analyst", "analyst123")
        admin = authenticate("admin", "admin123")
        
        # Viewer should have VIEW_CONFIG
        assert has_permission(viewer, Permission.VIEW_CONFIG)
        
        # Analyst should NOT have VIEW_CONFIG (corrected requirement)
        assert not has_permission(analyst, Permission.VIEW_CONFIG)
        
        # Admin should have VIEW_CONFIG
        assert has_permission(admin, Permission.VIEW_CONFIG)
    
    def test_detection_config_edit_requires_edit_permission(self):
        """Only admin should be able to edit detection config"""
        
        viewer = authenticate("viewer", "viewer123")
        analyst = authenticate("analyst", "analyst123")
        admin = authenticate("admin", "admin123")
        
        # Only admin should have EDIT_CONFIG
        assert not has_permission(viewer, Permission.EDIT_CONFIG)
        assert not has_permission(analyst, Permission.EDIT_CONFIG)
        assert has_permission(admin, Permission.EDIT_CONFIG)
    
    def test_user_management_requires_manage_permission(self):
        """Only admin should access user management"""
        
        viewer = authenticate("viewer", "viewer123")
        analyst = authenticate("analyst", "analyst123")
        admin = authenticate("admin", "admin123")
        
        # Only admin should have MANAGE_USERS
        assert not has_permission(viewer, Permission.MANAGE_USERS)
        assert not has_permission(analyst, Permission.MANAGE_USERS)
        assert has_permission(admin, Permission.MANAGE_USERS)


class TestPasswordSecurity:
    """Test password security measures"""
    
    def test_passwords_are_hashed(self):
        """Verify passwords are stored as hashes, not plaintext"""
        from app.utils.auth import DEMO_USERS, _hash_password
        
        # Check all demo users have hashed passwords
        for username, user in DEMO_USERS.items():
            # Password hash should be 64 characters (SHA-256)
            assert len(user.password_hash) == 64
            
            # Should not be the plaintext password
            if username == "admin":
                assert user.password_hash != "admin123"
                # Should match the hash
                assert user.password_hash == _hash_password("admin123")
    
    def test_authentication_uses_hash_comparison(self):
        """Authentication should compare hashes, not plaintext"""
        from app.utils.auth import _hash_password
        
        # Correct password should authenticate
        user = authenticate("admin", "admin123")
        assert user is not None
        
        # Even if password hash is known, raw hash should not authenticate
        admin_hash = _hash_password("admin123")
        user = authenticate("admin", admin_hash)
        assert user is None  # Raw hash should not work as password
