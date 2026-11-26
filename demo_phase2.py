"""
Phase 2 Demo: Detection Rules and Engine
"""

from pathlib import Path
from src.data.loader import load_audit_log
from src.detection import run_detection, run_specific_rules, get_alert_summary
from src.detection.config import get_config, update_config
import json


def print_separator():
    print("\n" + "=" * 80 + "\n")


def demo_unusual_hours_detection():
    """Demonstrate unusual hours detection"""
    print("DEMO 1: Unusual Hours Detection")
    print("-" * 40)
    
    # Load detection scenario data
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run only unusual hours detection
        alerts = run_specific_rules(df, ['unusual_hours'])
        
        print(f"Total events analyzed: {len(df)}")
        print(f"Unusual hours alerts generated: {len(alerts)}")
        
        if alerts:
            print(f"\nSample Alert:")
            alert = alerts[0]
            print(f"  Alert ID: {alert['alert_id']}")
            print(f"  Rule: {alert['rule_name']}")
            print(f"  Severity: {alert['severity']}")
            print(f"  Username: {alert['username']}")
            print(f"  Timestamp: {alert['timestamp']}")
            print(f"  Description: {alert['description']}")
            print(f"  Event Hour: {alert['details']['event_hour']}")


def demo_bulk_access_detection():
    """Demonstrate bulk access detection"""
    print("DEMO 2: Bulk Access Detection")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run only bulk access detection
        alerts = run_specific_rules(df, ['bulk_access'])
        
        print(f"Total events analyzed: {len(df)}")
        print(f"Bulk access alerts generated: {len(alerts)}")
        
        if alerts:
            print(f"\nSample Alert:")
            alert = alerts[0]
            print(f"  Alert ID: {alert['alert_id']}")
            print(f"  Rule: {alert['rule_name']}")
            print(f"  Severity: {alert['severity']}")
            print(f"  Username: {alert['username']}")
            print(f"  Description: {alert['description']}")
            print(f"  Access Count: {alert['details']['access_count']}")
            print(f"  Threshold: {alert['details']['threshold']}")
            print(f"  Time Window: {alert['details']['time_window_start']} to {alert['details']['time_window_end']}")
            print(f"  Unique Resources: {alert['details']['unique_resources']}")
            print(f"  Supporting Events: {len(alert['events'])}")


def demo_atypical_downloads_detection():
    """Demonstrate atypical downloads detection"""
    print("DEMO 3: Atypical Downloads Detection")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run only atypical downloads detection
        alerts = run_specific_rules(df, ['atypical_downloads'])
        
        print(f"Total events analyzed: {len(df)}")
        print(f"Atypical download alerts generated: {len(alerts)}")
        
        if alerts:
            print(f"\nSample Alert:")
            alert = alerts[0]
            print(f"  Alert ID: {alert['alert_id']}")
            print(f"  Rule: {alert['rule_name']}")
            print(f"  Severity: {alert['severity']}")
            print(f"  Username: {alert['username']}")
            print(f"  Description: {alert['description']}")
            print(f"  Download Count: {alert['details']['download_count']}")
            print(f"  Threshold: {alert['details']['threshold']}")
            print(f"  Supporting Events: {len(alert['events'])}")


def demo_policy_violations_detection():
    """Demonstrate policy violations detection"""
    print("DEMO 4: Policy Violations Detection")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run only policy violations detection
        alerts = run_specific_rules(df, ['policy_violations'])
        
        print(f"Total events analyzed: {len(df)}")
        print(f"Policy violation alerts generated: {len(alerts)}")
        
        if alerts:
            # Show different types of violations
            restricted_resource_alerts = [a for a in alerts if a['details'].get('violation_type') == 'restricted_resource']
            prohibited_action_alerts = [a for a in alerts if a['details'].get('violation_type') == 'prohibited_action']
            
            print(f"  - Restricted resource access: {len(restricted_resource_alerts)}")
            print(f"  - Prohibited actions: {len(prohibited_action_alerts)}")
            
            if restricted_resource_alerts:
                print(f"\nSample Restricted Resource Alert:")
                alert = restricted_resource_alerts[0]
                print(f"  Username: {alert['username']}")
                print(f"  Description: {alert['description']}")
                print(f"  Resource: {alert['details']['resource']}")
                print(f"  Matched Pattern: {alert['details']['matched_pattern']}")
            
            if prohibited_action_alerts:
                print(f"\nSample Prohibited Action Alert:")
                alert = prohibited_action_alerts[0]
                print(f"  Username: {alert['username']}")
                print(f"  Description: {alert['description']}")
                print(f"  Action: {alert['details']['action']}")


def demo_all_rules_combined():
    """Demonstrate running all detection rules"""
    print("DEMO 5: All Rules Combined")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run all detection rules
        alerts = run_detection(df)
        
        print(f"Total events analyzed: {len(df)}")
        print(f"Total alerts generated: {len(alerts)}")
        
        # Get summary
        summary = get_alert_summary(alerts)
        
        print(f"\nAlert Summary:")
        print(f"  Total Alerts: {summary['total_alerts']}")
        
        print(f"\n  By Severity:")
        for severity, count in sorted(summary['by_severity'].items()):
            print(f"    {severity.capitalize()}: {count}")
        
        print(f"\n  By Rule:")
        for rule, count in sorted(summary['by_rule'].items()):
            print(f"    {rule}: {count}")
        
        print(f"\n  Affected Users: {', '.join(summary['affected_users'])}")


def demo_configurable_thresholds():
    """Demonstrate configurable detection thresholds"""
    print("DEMO 6: Configurable Thresholds")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        
        # Run with default config
        alerts_default = run_detection(df)
        
        print(f"With default configuration:")
        print(f"  Total alerts: {len(alerts_default)}")
        
        # Change thresholds
        update_config({
            'bulk_access': {'threshold': 30},
            'atypical_downloads': {'threshold': 10},
            'unusual_hours': {'start_hour': 20, 'end_hour': 6}
        })
        
        alerts_custom = run_detection(df)
        
        print(f"\nWith stricter thresholds:")
        print(f"  Bulk access threshold: 50 -> 30")
        print(f"  Atypical downloads threshold: 20 -> 10")
        print(f"  Unusual hours: 22:00-05:00 -> 20:00-06:00")
        print(f"  Total alerts: {len(alerts_custom)}")
        print(f"  Increase: +{len(alerts_custom) - len(alerts_default)} alerts")
        
        # Reset config
        from src.detection.config import reset_config
        reset_config()


def demo_alert_structure():
    """Demonstrate detailed alert structure"""
    print("DEMO 7: Alert Structure")
    print("-" * 40)
    
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if result['valid']:
        df = result['valid_records']
        alerts = run_detection(df)
        
        if alerts:
            alert = alerts[0]
            print(f"Complete Alert Structure:")
            print(json.dumps({
                'alert_id': alert['alert_id'],
                'rule_name': alert['rule_name'],
                'severity': alert['severity'],
                'username': alert['username'],
                'timestamp': str(alert['timestamp']),
                'description': alert['description'],
                'details': alert['details'],
                'events_count': len(alert['events']),
                'sample_event': alert['events'][0] if alert['events'] else None
            }, indent=2))


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print(" AuditGuard - Phase 2 Demonstration")
    print(" Detection Rules and Engine")
    print("=" * 80)
    
    demo_unusual_hours_detection()
    print_separator()
    
    demo_bulk_access_detection()
    print_separator()
    
    demo_atypical_downloads_detection()
    print_separator()
    
    demo_policy_violations_detection()
    print_separator()
    
    demo_all_rules_combined()
    print_separator()
    
    demo_configurable_thresholds()
    print_separator()
    
    demo_alert_structure()
    print_separator()
    
    print("==> Phase 2 demonstration complete!")
    print("\nPhase 2 successfully implements:")
    print("  * Unusual hours detection (configurable time window)")
    print("  * Bulk access detection (rolling time windows)")
    print("  * Atypical downloads detection (rolling time windows)")
    print("  * Policy violations detection (restricted resources & prohibited actions)")
    print("  * Configurable detection thresholds")
    print("  * Deterministic alert IDs")
    print("  * Alert deduplication")
    print("  * Comprehensive alert details with supporting events")
    print("\n" + "=" * 80 + "\n")
