"""
Phase 3 Demo: Alert Management System

Demonstrates AlertManager functionality:
- Alert storage and status tracking
- Filtering and searching
- Sorting by multiple criteria
- CSV export with full event preservation
"""

import pandas as pd
from pathlib import Path
from src.data import load_audit_log
from src.detection import run_detection
from src.alerts import AlertManager, AlertStatus, filter_alerts, search_alerts, sort_alerts
from src.alerts.exporter import export_alerts_to_csv, export_alert_summary


def main():
    print("=" * 70)
    print("AuditGuard Phase 3 Demo: Alert Management")
    print("=" * 70)
    print()
    
    # Step 1: Load and validate audit log data
    print("Step 1: Loading audit log data...")
    result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
    
    if not result['valid']:
        print("Error: Invalid audit log data")
        return
    
    df = result['valid_records']
    print(f"✓ Loaded {len(df)} valid audit records")
    print()
    
    # Step 2: Run detection to generate alerts
    print("Step 2: Running detection rules...")
    alerts = run_detection(df)
    print(f"✓ Generated {len(alerts)} alerts")
    print()
    
    # Step 3: Create AlertManager and add alerts
    print("Step 3: Initializing Alert Management System...")
    manager = AlertManager()
    added_count = manager.add_alerts(alerts)
    print(f"✓ Added {added_count} alerts to manager")
    print(f"✓ All alerts initialized with status: {AlertStatus.NEW.value}")
    print()
    
    # Step 4: Show initial summary
    print("Step 4: Alert Summary (Initial State)")
    print("-" * 70)
    summary = manager.get_alert_summary()
    print(f"Total Alerts: {summary['total']}")
    print(f"\nBy Severity:")
    for severity, count in sorted(summary['by_severity'].items(), 
                                   key=lambda x: {'low': 1, 'medium': 2, 'high': 3}.get(x[0], 0), 
                                   reverse=True):
        print(f"  {severity.upper()}: {count}")
    
    print(f"\nBy Status:")
    for status, count in summary['by_status'].items():
        print(f"  {status.replace('_', ' ').title()}: {count}")
    
    print(f"\nBy Rule:")
    for rule, count in summary['by_rule'].items():
        print(f"  {rule}: {count}")
    
    print(f"\nAffected Users: {', '.join(summary['affected_users'][:5])}", end="")
    if len(summary['affected_users']) > 5:
        print(f" ... and {len(summary['affected_users']) - 5} more")
    else:
        print()
    print()
    
    # Step 5: Demonstrate filtering
    print("Step 5: Filtering Demonstrations")
    print("-" * 70)
    
    # Filter by severity
    high_severity = filter_alerts(manager.get_all_alerts(), severity='high')
    print(f"High Severity Alerts: {len(high_severity)}")
    
    # Filter by rule
    policy_violations = filter_alerts(manager.get_all_alerts(), rule_name='policy_violation')
    print(f"Policy Violation Alerts: {len(policy_violations)}")
    
    # Combined filter
    high_policy = filter_alerts(manager.get_all_alerts(), 
                               severity='high', 
                               rule_name='policy_violation')
    print(f"High Severity Policy Violations: {len(high_policy)}")
    print()
    
    # Step 6: Demonstrate search
    print("Step 6: Search Demonstrations")
    print("-" * 70)
    
    # Search for specific user
    user_alerts = search_alerts(manager.get_all_alerts(), 'bjones')
    print(f"Alerts mentioning 'bjones': {len(user_alerts)}")
    
    # Search in event details
    database_alerts = search_alerts(manager.get_all_alerts(), 'database')
    print(f"Alerts mentioning 'database': {len(database_alerts)}")
    print()
    
    # Step 7: Demonstrate sorting
    print("Step 7: Sorting Demonstrations")
    print("-" * 70)
    
    # Sort by severity (high to low)
    sorted_by_severity = sort_alerts(manager.get_all_alerts(), sort_by='severity')
    print(f"Top 3 alerts by severity:")
    for i, alert in enumerate(sorted_by_severity[:3], 1):
        print(f"  {i}. [{alert['severity'].upper()}] {alert['username']} - {alert['rule_name']}")
    
    # Sort by timestamp (newest first)
    sorted_by_time = sort_alerts(manager.get_all_alerts(), sort_by='timestamp')
    print(f"\nMost recent 3 alerts:")
    for i, alert in enumerate(sorted_by_time[:3], 1):
        print(f"  {i}. {alert['timestamp']} - {alert['username']} - {alert['rule_name']}")
    print()
    
    # Step 8: Update alert statuses
    print("Step 8: Status Management")
    print("-" * 70)
    
    # Mark some high severity alerts as under review
    high_alerts = filter_alerts(manager.get_all_alerts(), severity='high')
    if high_alerts:
        for alert in high_alerts[:3]:  # Review first 3 high severity
            manager.update_alert_status(
                alert['alert_id'], 
                AlertStatus.UNDER_REVIEW,
                reviewed_by='analyst_demo'
            )
        print(f"✓ Marked {min(3, len(high_alerts))} high severity alerts as UNDER_REVIEW")
    
    # Resolve one alert
    if high_alerts:
        manager.update_alert_status(
            high_alerts[0]['alert_id'],
            AlertStatus.RESOLVED,
            reviewed_by='analyst_demo'
        )
        print(f"✓ Marked 1 alert as RESOLVED")
    print()
    
    # Step 9: Show updated summary
    print("Step 9: Alert Summary (After Status Updates)")
    print("-" * 70)
    summary = manager.get_alert_summary()
    print(f"Total Alerts: {summary['total']}")
    print(f"\nBy Status:")
    for status, count in summary['by_status'].items():
        print(f"  {status.replace('_', ' ').title()}: {count}")
    print()
    
    # Step 10: Export to CSV
    print("Step 10: CSV Export")
    print("-" * 70)
    
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    
    # Export all alerts with full events
    alerts_file = output_dir / 'alerts_full.csv'
    export_alerts_to_csv(
        manager.get_all_alerts(),
        str(alerts_file),
        include_events=True
    )
    print(f"✓ Exported all alerts with full events to: {alerts_file}")
    
    # Export summary statistics
    summary_file = output_dir / 'alert_summary.csv'
    export_alert_summary(manager.get_all_alerts(), str(summary_file))
    print(f"✓ Exported alert summary to: {summary_file}")
    
    # Export filtered subset (only high severity)
    high_severity_file = output_dir / 'high_severity_alerts.csv'
    export_alerts_to_csv(
        filter_alerts(manager.get_all_alerts(), severity='high'),
        str(high_severity_file),
        include_events=True
    )
    print(f"✓ Exported high severity alerts to: {high_severity_file}")
    
    # Demonstrate event limit (first 5 events per alert)
    limited_file = output_dir / 'alerts_limited.csv'
    export_alerts_to_csv(
        manager.get_all_alerts(),
        str(limited_file),
        include_events=True,
        max_events_per_alert=5
    )
    print(f"✓ Exported alerts with event limit (max 5 per alert) to: {limited_file}")
    print()
    
    # Step 11: Verify CSV exports
    print("Step 11: Verification")
    print("-" * 70)
    
    # Read back and verify
    df_full = pd.read_csv(alerts_file)
    print(f"✓ Full export contains {len(df_full)} rows")
    print(f"✓ Columns: {', '.join(df_full.columns[:5])}...")
    
    # Check event preservation
    import json
    sample_events = json.loads(df_full.iloc[0]['supporting_events'])
    print(f"✓ First alert has {len(sample_events)} supporting events preserved")
    
    df_summary = pd.read_csv(summary_file)
    print(f"✓ Summary export contains {len(df_summary)} metrics")
    print()
    
    print("=" * 70)
    print("Phase 3 Demo Complete!")
    print("=" * 70)
    print("\nKey Features Demonstrated:")
    print("  ✓ Alert storage and retrieval")
    print("  ✓ Status tracking (New → Under Review → Resolved)")
    print("  ✓ Filtering by severity, rule, username, resource, status")
    print("  ✓ Full-text search across alerts and events")
    print("  ✓ Sorting by timestamp, severity, username, rule")
    print("  ✓ CSV export with full event preservation")
    print("  ✓ CSV export with event limits and omission tracking")
    print("  ✓ Summary statistics export")
    print("  ✓ Reviewer attribution")
    print()


if __name__ == '__main__':
    main()
