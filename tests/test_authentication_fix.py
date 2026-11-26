"""
Test suite for authentication fix verification

Tests all three demo accounts with correct and incorrect credentials.
"""

import pytest
from app.utils.auth import (
    authenticate, _hash_password, DEMO_USERS, Role,
    has_permission, Permission, get_all_users,
    add_user, update_user_role, deactivate_user, activate_user
)


class TestDemoAccountAuthentication:
    """Test demo account authentication"""
    
    def test_admin_credentials_correct(self):
        """Administrator account authenticates with correct credentials"""
        user = authenticate("admin", "admin123")
        assert user is not None, "admin/admin123 should authenticate successfully"
        assert user.username == "admin"
        assert user.role == Role.ADMINISTRATOR
        assert user.is_active is True
        assert user.full_name == "System Administrator"
        assert user.email == "admin@auditguard.local"
    
    def test_analyst_credentials_correct(self):
        """Security Analyst account authenticates with correct credentials"""
        user = authenticate("analyst", "analyst123")
        assert user is not None, "analyst/analyst123 should authenticate successfully"
        assert user.username == "analyst"
        assert user.role == Role.ANALYST
        assert user.is_active is True
        assert user.full_name == "Security Analyst"
        assert user.email == "analyst@auditguard.local"
    
    def test_viewer_credentials_correct(self):
        """Viewer account authenticates with correct credentials"""
        user = authenticate("viewer", "viewer123")
        assert user is not None, "viewer/viewer123 should authenticate successfully"
        assert user.username == "viewer"
        assert user.role == Role.VIEWER
        assert user.is_active is True
        assert user.full_name == "Dashboard Viewer"
        assert user.email == "viewer@auditguard.local"
    
    def test_admin_wrong_password(self):
        """Administrator account rejects wrong password"""
        user = authenticate("admin", "wrongpassword")
        assert user is None, "Wrong password should be rejected"
    
    def test_analyst_wrong_password(self):
        """Security Analyst account rejects wrong password"""
        user = authenticate("analyst", "wrongpassword")
        assert user is None, "Wrong password should be rejected"
    
    def test_viewer_wrong_password(self):
        """Viewer account rejects wrong password"""
        user = authenticate("viewer", "wrongpassword")
        assert user is None, "Wrong password should be rejected"
    
    def test_nonexistent_user(self):
        """Non-existent username is rejected"""
        user = authenticate("nonexistent", "anypassword")
        assert user is None, "Non-existent user should be rejected"
    
    def test_empty_username(self):
        """Empty username is rejected"""
        user = authenticate("", "admin123")
        assert user is None, "Empty username should be rejected"
    
    def test_empty_password(self):
        """Empty password is rejected"""
        user = authenticate("admin", "")
        assert user is None, "Empty password should be rejected"
    
    def test_case_sensitive_username(self):
        """Username is case-sensitive"""
        user = authenticate("Admin", "admin123")
        assert user is None, "Username should be case-sensitive"
        
        user = authenticate("ADMIN", "admin123")
        assert user is None, "Username should be case-sensitive"
    
    def test_whitespace_in_credentials(self):
        """Credentials with leading/trailing whitespace should fail"""
        # Note: The UI now strips whitespace, but the auth function should not accept it
        user = authenticate(" admin ", "admin123")
        assert user is None, "Username with whitespace should be rejected by auth function"
        
        user = authenticate("admin", " admin123 ")
        assert user is None, "Password with whitespace should be rejected by auth function"


class TestPasswordHashing:
    """Test password hashing consistency"""
    
    def test_hash_function_deterministic(self):
        """Password hashing is deterministic"""
        hash1 = _hash_password("admin123")
        hash2 = _hash_password("admin123")
        assert hash1 == hash2, "Same password should produce same hash"
    
    def test_different_passwords_different_hashes(self):
        """Different passwords produce different hashes"""
        hash1 = _hash_password("admin123")
        hash2 = _hash_password("admin124")
        assert hash1 != hash2, "Different passwords should produce different hashes"
    
    def test_stored_hashes_match_function(self):
        """Stored password hashes match _hash_password output"""
        for username, expected_password in [
            ("admin", "admin123"),
            ("analyst", "analyst123"),
            ("viewer", "viewer123")
        ]:
            user = DEMO_USERS[username]
            computed_hash = _hash_password(expected_password)
            assert user.password_hash == computed_hash, \
                f"{username} stored hash should match computed hash for {expected_password}"
    
    def test_hash_format(self):
        """Password hash has correct format (SHA-256 hex)"""
        hash_value = _hash_password("test")
        assert len(hash_value) == 64, "SHA-256 hash should be 64 hex characters"
        assert all(c in '0123456789abcdef' for c in hash_value), \
            "Hash should only contain hex characters"
    
    def test_no_double_hashing(self):
        """Password is hashed exactly once"""
        password = "admin123"
        single_hash = _hash_password(password)
        double_hash = _hash_password(single_hash)
        
        # Stored hash should match single hash, not double hash
        admin_user = DEMO_USERS["admin"]
        assert admin_user.password_hash == single_hash
        assert admin_user.password_hash != double_hash


class TestAccountStatus:
    """Test account activation/deactivation"""
    
    def test_inactive_account_rejected(self):
        """Inactive account cannot authenticate"""
        # Deactivate admin temporarily
        original_status = DEMO_USERS["admin"].is_active
        DEMO_USERS["admin"].is_active = False
        
        try:
            user = authenticate("admin", "admin123")
            assert user is None, "Inactive account should not authenticate"
        finally:
            # Restore status
            DEMO_USERS["admin"].is_active = original_status
    
    def test_deactivate_user_function(self):
        """deactivate_user() function works correctly"""
        # Create a test user
        add_user("testuser", "testpass", Role.ANALYST, "Test User", "test@test.com")
        
        # Deactivate
        success = deactivate_user("testuser")
        assert success is True
        assert DEMO_USERS["testuser"].is_active is False
        
        # Cannot authenticate when inactive
        user = authenticate("testuser", "testpass")
        assert user is None
        
        # Cleanup
        del DEMO_USERS["testuser"]
    
    def test_activate_user_function(self):
        """activate_user() function works correctly"""
        # Create and deactivate a test user
        add_user("testuser", "testpass", Role.ANALYST, "Test User", "test@test.com")
        DEMO_USERS["testuser"].is_active = False
        
        # Activate
        success = activate_user("testuser")
        assert success is True
        assert DEMO_USERS["testuser"].is_active is True
        
        # Can authenticate when active
        user = authenticate("testuser", "testpass")
        assert user is not None
        
        # Cleanup
        del DEMO_USERS["testuser"]


class TestRolePermissions:
    """Test role-based permissions are correct"""
    
    def test_admin_has_all_permissions(self):
        """Administrator has all permissions"""
        admin = authenticate("admin", "admin123")
        assert admin is not None
        
        for permission in Permission:
            assert has_permission(admin, permission), \
                f"Administrator should have {permission.value}"
    
    def test_analyst_permissions(self):
        """Security Analyst has correct permissions"""
        analyst = authenticate("analyst", "analyst123")
        assert analyst is not None
        
        # Should have
        assert has_permission(analyst, Permission.VIEW_DASHBOARD)
        assert has_permission(analyst, Permission.VIEW_ALERTS)
        assert has_permission(analyst, Permission.UPDATE_ALERT_STATUS)
        assert has_permission(analyst, Permission.UPLOAD_AUDIT_LOGS)
        assert has_permission(analyst, Permission.RUN_DETECTION)
        assert has_permission(analyst, Permission.EXPORT_REPORTS)
        
        # Should NOT have
        assert not has_permission(analyst, Permission.EDIT_CONFIG)
        assert not has_permission(analyst, Permission.MANAGE_USERS)
    
    def test_viewer_permissions(self):
        """Viewer has correct permissions"""
        viewer = authenticate("viewer", "viewer123")
        assert viewer is not None
        
        # Should have
        assert has_permission(viewer, Permission.VIEW_DASHBOARD)
        assert has_permission(viewer, Permission.VIEW_ALERTS)
        assert has_permission(viewer, Permission.VIEW_AUDIT_LOGS)
        assert has_permission(viewer, Permission.VIEW_CONFIG)
        assert has_permission(viewer, Permission.VIEW_REPORTS)
        
        # Should NOT have
        assert not has_permission(viewer, Permission.UPDATE_ALERT_STATUS)
        assert not has_permission(viewer, Permission.UPLOAD_AUDIT_LOGS)
        assert not has_permission(viewer, Permission.RUN_DETECTION)
        assert not has_permission(viewer, Permission.EDIT_CONFIG)
        assert not has_permission(viewer, Permission.MANAGE_USERS)
        assert not has_permission(viewer, Permission.EXPORT_REPORTS)


class TestUserManagement:
    """Test user management functions"""
    
    def test_add_user(self):
        """Can add new user with correct password hashing"""
        success = add_user("newuser", "newpass", Role.ANALYST, "New User", "new@test.com")
        assert success is True
        assert "newuser" in DEMO_USERS
        
        # Can authenticate with new user
        user = authenticate("newuser", "newpass")
        assert user is not None
        assert user.username == "newuser"
        assert user.role == Role.ANALYST
        
        # Cleanup
        del DEMO_USERS["newuser"]
    
    def test_cannot_add_duplicate_user(self):
        """Cannot add user with existing username"""
        success = add_user("admin", "anypass", Role.VIEWER, "Duplicate", "dup@test.com")
        assert success is False, "Should not be able to add duplicate username"
    
    def test_update_user_role(self):
        """Can update user role"""
        # Create test user
        add_user("testuser", "testpass", Role.VIEWER, "Test User", "test@test.com")
        
        # Update role
        success = update_user_role("testuser", Role.ADMINISTRATOR)
        assert success is True
        assert DEMO_USERS["testuser"].role == Role.ADMINISTRATOR
        
        # Cleanup
        del DEMO_USERS["testuser"]


class TestLoginDisplayedCredentials:
    """Verify displayed credentials match actual credentials"""
    
    def test_displayed_admin_credentials(self):
        """admin/admin123 as displayed on login page works"""
        user = authenticate("admin", "admin123")
        assert user is not None, "Displayed admin credentials should work"
        assert user.role == Role.ADMINISTRATOR
    
    def test_displayed_analyst_credentials(self):
        """analyst/analyst123 as displayed on login page works"""
        user = authenticate("analyst", "analyst123")
        assert user is not None, "Displayed analyst credentials should work"
        assert user.role == Role.ANALYST
    
    def test_displayed_viewer_credentials(self):
        """viewer/viewer123 as displayed on login page works"""
        user = authenticate("viewer", "viewer123")
        assert user is not None, "Displayed viewer credentials should work"
        assert user.role == Role.VIEWER
