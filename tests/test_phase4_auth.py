"""
Phase 4: Authentication and Authorization Tests

Tests for auth.py module including password hashing,
role-based permissions, and user management.
"""

import pytest
from app.utils.auth import (
    authenticate, has_permission, _hash_password,
    Role, Permission, User,
    get_all_users, add_user, update_user_role, delete_user, get_user_by_username,
    DEMO_USERS
)


class TestPasswordHashing:
    """Test password hashing functionality"""
    
    def test_hash_password_produces_hash(self):
        """Password hashing should produce a hex string"""
        password = "testpass123"
        hashed = _hash_password(password)
        
        assert isinstance(hashed, str)
        assert len(hashed) == 64  # SHA-256 produces 64 hex chars
        assert hashed != password  # Should not be plaintext
    
    def test_hash_password_consistent(self):
        """Same password should always produce same hash"""
        password = "testpass123"
        hash1 = _hash_password(password)
        hash2 = _hash_password(password)
        
        assert hash1 == hash2
    
    def test_hash_password_different_for_different_passwords(self):
        """Different passwords should produce different hashes"""
        hash1 = _hash_password("password1")
        hash2 = _hash_password("password2")
        
        assert hash1 != hash2


class TestAuthentication:
    """Test user authentication"""
    
    def test_authenticate_valid_admin(self):
        """Admin user should authenticate with correct password"""
        user = authenticate("admin", "admin123")
        
        assert user is not None
        assert user.username == "admin"
        assert user.role == Role.ADMINISTRATOR
    
    def test_authenticate_valid_analyst(self):
        """Analyst user should authenticate with correct password"""
        user = authenticate("analyst", "analyst123")
        
        assert user is not None
        assert user.username == "analyst"
        assert user.role == Role.ANALYST
    
    def test_authenticate_valid_viewer(self):
        """Viewer user should authenticate with correct password"""
        user = authenticate("viewer", "viewer123")
        
        assert user is not None
        assert user.username == "viewer"
        assert user.role == Role.VIEWER
    
    def test_authenticate_wrong_password(self):
        """Authentication should fail with wrong password"""
        user = authenticate("admin", "wrongpassword")
        
        assert user is None
    
    def test_authenticate_nonexistent_user(self):
        """Authentication should fail for nonexistent user"""
        user = authenticate("nonexistent", "anypassword")
        
        assert user is None
    
    def test_authenticate_case_sensitive_username(self):
        """Username should be case-sensitive"""
        user = authenticate("Admin", "admin123")
        
        assert user is None
    
    def test_authenticate_case_sensitive_password(self):
        """Password should be case-sensitive"""
        user = authenticate("admin", "Admin123")
        
        assert user is None


class TestRolePermissions:
    """Test role-based permissions"""
    
    def test_administrator_has_all_permissions(self):
        """Administrator should have all permissions"""
        user = authenticate("admin", "admin123")
        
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
            assert has_permission(user, permission), f"Admin should have {permission}"
    
    def test_analyst_permissions(self):
        """Analyst should have investigation permissions but not admin permissions"""
        user = authenticate("analyst", "analyst123")
        
        # Should have
        allowed = [
            Permission.VIEW_DASHBOARD,
            Permission.VIEW_ALERTS,
            Permission.UPDATE_ALERT_STATUS,
            Permission.VIEW_AUDIT_LOGS,
            Permission.UPLOAD_AUDIT_LOGS,
            Permission.RUN_DETECTION,
            Permission.VIEW_REPORTS,
            Permission.EXPORT_REPORTS,
        ]
        
        for permission in allowed:
            assert has_permission(user, permission), f"Analyst should have {permission}"
        
        # Should NOT have
        denied = [
            Permission.VIEW_CONFIG,
            Permission.EDIT_CONFIG,
            Permission.VIEW_USERS,
            Permission.MANAGE_USERS,
        ]
        
        for permission in denied:
            assert not has_permission(user, permission), f"Analyst should NOT have {permission}"
    
    def test_viewer_permissions(self):
        """Viewer should have read-only permissions"""
        user = authenticate("viewer", "viewer123")
        
        # Should have
        allowed = [
            Permission.VIEW_DASHBOARD,
            Permission.VIEW_ALERTS,
            Permission.VIEW_AUDIT_LOGS,
            Permission.VIEW_CONFIG,
            Permission.VIEW_REPORTS,
        ]
        
        for permission in allowed:
            assert has_permission(user, permission), f"Viewer should have {permission}"
        
        # Should NOT have
        denied = [
            Permission.UPDATE_ALERT_STATUS,
            Permission.UPLOAD_AUDIT_LOGS,
            Permission.RUN_DETECTION,
            Permission.EDIT_CONFIG,
            Permission.VIEW_USERS,
            Permission.MANAGE_USERS,
            Permission.EXPORT_REPORTS,
        ]
        
        for permission in denied:
            assert not has_permission(user, permission), f"Viewer should NOT have {permission}"
    
    def test_has_permission_none_user(self):
        """has_permission should return False for None user"""
        assert not has_permission(None, Permission.VIEW_DASHBOARD)


class TestUserManagement:
    """Test user management functions"""
    
    def setup_method(self):
        """Reset demo users before each test"""
        # Store original users
        self.original_users = dict(DEMO_USERS)
    
    def teardown_method(self):
        """Restore demo users after each test"""
        DEMO_USERS.clear()
        DEMO_USERS.update(self.original_users)
    
    def test_get_all_users(self):
        """get_all_users should return all demo users"""
        users = get_all_users()
        
        assert len(users) == 3
        usernames = [u.username for u in users]
        assert "admin" in usernames
        assert "analyst" in usernames
        assert "viewer" in usernames
    
    def test_add_user_success(self):
        """Adding new user should succeed"""
        success = add_user(
            username="newuser",
            password="newpass123",
            role=Role.ANALYST,
            full_name="New User",
            email="new@test.com"
        )
        
        assert success
        
        # Verify user was added
        user = authenticate("newuser", "newpass123")
        assert user is not None
        assert user.username == "newuser"
        assert user.role == Role.ANALYST
        assert user.is_active is True
    
    def test_add_user_duplicate_username(self):
        """Adding user with existing username should fail"""
        success = add_user(
            username="admin",  # Already exists
            password="password",
            role=Role.VIEWER,
            full_name="Duplicate",
            email="dup@test.com"
        )
        
        assert not success
    
    def test_add_user_password_hashed(self):
        """Added user's password should be hashed"""
        add_user(
            username="testuser",
            password="plainpass",
            role=Role.VIEWER,
            full_name="Test User",
            email="test@test.com"
        )
        
        user = get_user_by_username("testuser")
        assert user.password_hash != "plainpass"
        assert len(user.password_hash) == 64  # SHA-256
    
    def test_update_user_role_success(self):
        """Updating user role should succeed"""
        success = update_user_role("analyst", Role.ADMINISTRATOR)
        
        assert success
        
        # Verify role was updated
        user = get_user_by_username("analyst")
        assert user.role == Role.ADMINISTRATOR
    
    def test_update_user_role_nonexistent(self):
        """Updating nonexistent user should fail"""
        success = update_user_role("nonexistent", Role.VIEWER)
        
        assert not success
    
    def test_deactivate_user_success(self):
        """Deactivating user should succeed"""
        from app.utils.auth import deactivate_user
        
        # Add a second admin first
        add_user("admin2", "pass123", Role.ADMINISTRATOR, "Admin 2", "admin2@test.com")
        
        success = deactivate_user("analyst")
        
        assert success
        
        user = get_user_by_username("analyst")
        assert user.is_active is False
        
        # Should not be able to authenticate
        auth_user = authenticate("analyst", "analyst123")
        assert auth_user is None
    
    def test_deactivate_last_admin_fails(self):
        """Deactivating last active administrator should fail"""
        from app.utils.auth import deactivate_user
        
        success = deactivate_user("admin")
        
        assert not success
        
        # Admin should still be active
        user = get_user_by_username("admin")
        assert user.is_active is True
    
    def test_activate_user_success(self):
        """Activating deactivated user should succeed"""
        from app.utils.auth import deactivate_user, activate_user
        
        # Add second admin first
        add_user("admin2", "pass123", Role.ADMINISTRATOR, "Admin 2", "admin2@test.com")
        
        # Deactivate analyst
        deactivate_user("analyst")
        assert get_user_by_username("analyst").is_active is False
        
        # Reactivate analyst
        success = activate_user("analyst")
        
        assert success
        assert get_user_by_username("analyst").is_active is True
        
        # Should be able to authenticate again
        user = authenticate("analyst", "analyst123")
        assert user is not None
    
    def test_get_active_users(self):
        """get_active_users should return only active users"""
        from app.utils.auth import deactivate_user, activate_user, get_active_users
        
        # Add second admin
        add_user("admin2", "pass123", Role.ADMINISTRATOR, "Admin 2", "admin2@test.com")
        
        # Deactivate viewer
        deactivate_user("viewer")
        
        active_users = get_active_users()
        active_usernames = [u.username for u in active_users]
        
        assert "admin" in active_usernames
        assert "analyst" in active_usernames
        assert "admin2" in active_usernames
        assert "viewer" not in active_usernames
    
    def test_delete_user_success(self):
        """Deleting non-system user should succeed"""
        # Add a user to delete
        add_user("deleteuser", "pass123", Role.VIEWER, "Delete Me", "del@test.com")
        
        success = delete_user("deleteuser")
        
        assert success
        assert get_user_by_username("deleteuser") is None
    
    def test_delete_user_system_account(self):
        """Deleting system account should fail"""
        success = delete_user("admin")
        
        assert not success
        assert get_user_by_username("admin") is not None
    
    def test_delete_user_nonexistent(self):
        """Deleting nonexistent user should fail"""
        success = delete_user("nonexistent")
        
        assert not success
    
    def test_get_user_by_username_exists(self):
        """get_user_by_username should return user if exists"""
        user = get_user_by_username("admin")
        
        assert user is not None
        assert user.username == "admin"
    
    def test_get_user_by_username_not_exists(self):
        """get_user_by_username should return None if not exists"""
        user = get_user_by_username("nonexistent")
        
        assert user is None


class TestUserDataclass:
    """Test User dataclass structure"""
    
    def test_user_has_required_fields(self):
        """User should have all required fields"""
        user = authenticate("admin", "admin123")
        
        assert hasattr(user, 'username')
        assert hasattr(user, 'password_hash')
        assert hasattr(user, 'role')
        assert hasattr(user, 'full_name')
        assert hasattr(user, 'email')
    
    def test_user_role_is_enum(self):
        """User role should be Role enum"""
        user = authenticate("admin", "admin123")
        
        assert isinstance(user.role, Role)
    
    def test_role_enum_values(self):
        """Role enum should have correct values"""
        assert Role.ADMINISTRATOR.value == "Administrator"
        assert Role.ANALYST.value == "Security Analyst"
        assert Role.VIEWER.value == "Viewer"


class TestPermissionEnum:
    """Test Permission enum"""
    
    def test_permission_enum_has_all_permissions(self):
        """Permission enum should have all 12 permissions"""
        expected_permissions = [
            "VIEW_DASHBOARD",
            "VIEW_ALERTS",
            "UPDATE_ALERT_STATUS",
            "VIEW_AUDIT_LOGS",
            "UPLOAD_AUDIT_LOGS",
            "RUN_DETECTION",
            "VIEW_CONFIG",
            "EDIT_CONFIG",
            "VIEW_USERS",
            "MANAGE_USERS",
            "VIEW_REPORTS",
            "EXPORT_REPORTS",
        ]
        
        for perm_name in expected_permissions:
            assert hasattr(Permission, perm_name), f"Missing permission: {perm_name}"
