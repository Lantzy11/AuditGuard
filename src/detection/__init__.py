"""
Detection module for AuditGuard insider threat detection system.

This module provides rule-based detection capabilities for identifying
potentially suspicious authorized-user activities in audit logs.

TIMEZONE ASSUMPTION:
All timestamps are assumed to be in the same timezone.
No timezone conversion is performed.
Unusual hours detection uses local time hours (0-23).
"""

from .config import DETECTION_CONFIG, get_config, update_config
from .engine import run_detection, run_specific_rules, get_alert_summary

__all__ = [
    'DETECTION_CONFIG',
    'get_config',
    'update_config',
    'run_detection',
    'run_specific_rules',
    'get_alert_summary'
]
