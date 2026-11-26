"""
Detection configuration for AuditGuard.

This module centralizes all detection thresholds and parameters.
Configuration values can be updated at runtime through update_config().
"""

import copy


# Default detection configuration
DETECTION_CONFIG = {
    # Unusual Hours Detection
    'unusual_hours': {
        'enabled': True,
        'start_hour': 22,  # 10 PM (22:00)
        'end_hour': 5,     # 5 AM (05:00)
        'severity': 'medium',
        'description': 'Detects activity during non-business hours'
    },
    
    # Bulk Access Detection
    'bulk_access': {
        'enabled': True,
        'threshold': 50,            # Number of file_access events
        'window_minutes': 60,       # Time window in minutes
        'severity': 'high',
        'description': 'Detects unusually high volume of file access operations'
    },
    
    # Atypical Downloads Detection
    'atypical_downloads': {
        'enabled': True,
        'threshold': 20,            # Number of file_download events
        'window_minutes': 60,       # Time window in minutes
        'severity': 'high',
        'description': 'Detects unusually high download frequency'
    },
    
    # Policy Violations Detection
    'policy_violations': {
        'enabled': True,
        'restricted_resources': [
            '/database/hr_records',
            '/database/customer_data',
            '/files/confidential/*',
            '/config/security_settings'
        ],
        'prohibited_actions': [
            'file_delete',
            'config_change',
            'export_data'
        ],
        'severity': 'high',
        'description': 'Detects access to restricted resources or prohibited actions'
    }
}


def get_config():
    """
    Get a deep copy of the current detection configuration.
    
    Returns:
        dict: Current detection configuration
    """
    return copy.deepcopy(DETECTION_CONFIG)


def update_config(updates):
    """
    Update detection configuration with new values.
    
    Args:
        updates: Dictionary with configuration updates
                 Format: {'rule_name': {'param': value, ...}, ...}
    
    Example:
        update_config({
            'unusual_hours': {'start_hour': 20, 'end_hour': 6},
            'bulk_access': {'threshold': 75}
        })
    """
    for rule_name, params in updates.items():
        if rule_name in DETECTION_CONFIG:
            DETECTION_CONFIG[rule_name].update(params)
        else:
            raise ValueError(f"Unknown detection rule: {rule_name}")


def reset_config():
    """
    Reset configuration to default values.
    Used primarily for testing.
    """
    global DETECTION_CONFIG
    DETECTION_CONFIG = {
        'unusual_hours': {
            'enabled': True,
            'start_hour': 22,
            'end_hour': 5,
            'severity': 'medium',
            'description': 'Detects activity during non-business hours'
        },
        'bulk_access': {
            'enabled': True,
            'threshold': 50,
            'window_minutes': 60,
            'severity': 'high',
            'description': 'Detects unusually high volume of file access operations'
        },
        'atypical_downloads': {
            'enabled': True,
            'threshold': 20,
            'window_minutes': 60,
            'severity': 'high',
            'description': 'Detects unusually high download frequency'
        },
        'policy_violations': {
            'enabled': True,
            'restricted_resources': [
                '/database/hr_records',
                '/database/customer_data',
                '/files/confidential/*',
                '/config/security_settings'
            ],
            'prohibited_actions': [
                'file_delete',
                'config_change',
                'export_data'
            ],
            'severity': 'high',
            'description': 'Detects access to restricted resources or prohibited actions'
        }
    }
