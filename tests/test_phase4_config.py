"""
Phase 4: Detection Configuration Tests

Tests for detection configuration validation and structure.
"""

import pytest
from app.pages.detection_config import validate_config


class TestConfigValidation:
    """Test configuration validation logic"""
    
    def test_validate_valid_config(self):
        """Valid configuration should pass validation"""
        config = {
            'unusual_hours': {
                'enabled': True,
                'start_hour': 20,
                'end_hour': 6,
                'severity': 'medium'
            },
            'bulk_access': {
                'enabled': True,
                'threshold': 50,
                'window_minutes': 10,
                'severity': 'high'
            },
            'atypical_downloads': {
                'enabled': True,
                'threshold': 30,
                'window_minutes': 15,
                'severity': 'high'
            },
            'policy_violations': {
                'enabled': True,
                'restricted_resources': ['/confidential/*', '/finance/*'],
                'prohibited_actions': ['file_delete'],
                'severity': 'high'
            }
        }
        
        errors = validate_config(config)
        assert len(errors) == 0
    
    def test_validate_unusual_hours_invalid_start(self):
        """Invalid start_hour should fail validation"""
        config = {
            'unusual_hours': {
                'enabled': True,
                'start_hour': 25,  # Invalid
                'end_hour': 6,
                'severity': 'medium'
            },
            'bulk_access': {'enabled': False},
            'atypical_downloads': {'enabled': False},
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('start must be between 0 and 23' in e for e in errors)
    
    def test_validate_unusual_hours_invalid_end(self):
        """Invalid end_hour should fail validation"""
        config = {
            'unusual_hours': {
                'enabled': True,
                'start_hour': 20,
                'end_hour': -1,  # Invalid
                'severity': 'medium'
            },
            'bulk_access': {'enabled': False},
            'atypical_downloads': {'enabled': False},
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('end must be between 0 and 23' in e for e in errors)
    
    def test_validate_bulk_access_invalid_threshold(self):
        """Invalid bulk_access threshold should fail validation"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {
                'enabled': True,
                'threshold': 0,  # Invalid
                'window_minutes': 10,
                'severity': 'high'
            },
            'atypical_downloads': {'enabled': False},
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('threshold must be at least 1' in e for e in errors)
    
    def test_validate_bulk_access_invalid_window(self):
        """Invalid bulk_access window should fail validation"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {
                'enabled': True,
                'threshold': 50,
                'window_minutes': 0,  # Invalid
                'severity': 'high'
            },
            'atypical_downloads': {'enabled': False},
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('window must be at least 1 minute' in e for e in errors)
    
    def test_validate_atypical_downloads_invalid_threshold(self):
        """Invalid atypical_downloads threshold should fail validation"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {'enabled': False},
            'atypical_downloads': {
                'enabled': True,
                'threshold': -5,  # Invalid
                'window_minutes': 15,
                'severity': 'high'
            },
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('threshold must be at least 1' in e for e in errors)
    
    def test_validate_policy_violation_no_restrictions(self):
        """Policy violation with no restrictions should fail validation"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {'enabled': False},
            'atypical_downloads': {'enabled': False},
            'policy_violations': {
                'enabled': True,
                'restricted_resources': [],  # Empty
                'prohibited_actions': [],     # Empty
                'severity': 'high'
            }
        }
        
        errors = validate_config(config)
        assert len(errors) > 0
        assert any('at least one restricted resource or prohibited action' in e for e in errors)
    
    def test_validate_disabled_rules_no_errors(self):
        """Disabled rules should not be validated"""
        config = {
            'unusual_hours': {
                'enabled': False,
                'start_hour': 999,  # Invalid but rule disabled
                'end_hour': -999,
                'severity': 'medium'
            },
            'bulk_access': {
                'enabled': False,
                'threshold': 0,  # Invalid but rule disabled
                'window_minutes': 0,
                'severity': 'high'
            },
            'atypical_downloads': {
                'enabled': False,
                'threshold': 0,  # Invalid but rule disabled
                'window_minutes': 0,
                'severity': 'high'
            },
            'policy_violations': {
                'enabled': False,
                'restricted_resources': [],  # Invalid but rule disabled
                'prohibited_actions': [],
                'severity': 'high'
            }
        }
        
        errors = validate_config(config)
        assert len(errors) == 0
    
    def test_validate_policy_violation_with_resources_only(self):
        """Policy violation with only resources should pass"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {'enabled': False},
            'atypical_downloads': {'enabled': False},
            'policy_violations': {
                'enabled': True,
                'restricted_resources': ['/secret/*'],
                'prohibited_actions': [],
                'severity': 'high'
            }
        }
        
        errors = validate_config(config)
        assert len(errors) == 0
    
    def test_validate_policy_violation_with_actions_only(self):
        """Policy violation with only actions should pass"""
        config = {
            'unusual_hours': {'enabled': False},
            'bulk_access': {'enabled': False},
            'atypical_downloads': {'enabled': False},
            'policy_violations': {
                'enabled': True,
                'restricted_resources': [],
                'prohibited_actions': ['file_delete', 'account_disable'],
                'severity': 'high'
            }
        }
        
        errors = validate_config(config)
        assert len(errors) == 0
    
    def test_validate_multiple_errors(self):
        """Multiple validation errors should all be reported"""
        config = {
            'unusual_hours': {
                'enabled': True,
                'start_hour': 50,  # Invalid
                'end_hour': -10,    # Invalid
                'severity': 'medium'
            },
            'bulk_access': {
                'enabled': True,
                'threshold': 0,              # Invalid
                'window_minutes': 0,         # Invalid
                'severity': 'high'
            },
            'atypical_downloads': {'enabled': False},
            'policy_violations': {'enabled': False}
        }
        
        errors = validate_config(config)
        assert len(errors) == 4

