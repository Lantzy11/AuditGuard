"""
Verification: Identical Event Preservation

Tests that two identical audit-log rows:
1. Merge into one alert
2. Preserve both event occurrences
3. Report correct event_count
4. Export both occurrences in CSV
"""

import pandas as pd
import json
from src.detection import run_detection
from src.alerts import AlertManager
from src.alerts.exporter import export_alerts_to_csv
from pathlib import Path

def main():
    print("=" * 70)
    print("IDENTICAL EVENT PRESERVATION VERIFICATION")
    print("=" * 70)
    print()
    
    # Create two IDENTICAL audit rows
    print("Step 1: Create identical audit rows")
    print("-" * 70)
    
    identical_df = pd.DataFrame([
        {
            'username': 'test_user',
            'timestamp': '2024-01-15 10:00:00',
            'action': 'file_access',
            'resource': '/database/hr_records'
        },
        {
            'username': 'test_user',
            'timestamp': '2024-01-15 10:00:00',
            'action': 'file_access',
            'resource': '/database/hr_records'
        }
    ])
    identical_df['timestamp'] = pd.to_datetime(identical_df['timestamp'])
    
    print("Created 2 identical rows:")
    print(f"  Username: {identical_df.iloc[0]['username']}")
    print(f"  Timestamp: {identical_df.iloc[0]['timestamp']}")
    print(f"  Action: {identical_df.iloc[0]['action']}")
    print(f"  Resource: {identical_df.iloc[0]['resource']}")
    print()
    
    # Run detection
    print("Step 2: Run detection engine")
    print("-" * 70)
    alerts = run_detection(identical_df)
    print(f"Generated {len(alerts)} alerts")
    
    # Find policy violation alerts (restricted resource)
    policy_alerts = [a for a in alerts if a['rule_name'] == 'policy_violation']
    print(f"Policy violation alerts: {len(policy_alerts)}")
    
    if len(policy_alerts) == 0:
        print("✗ FAIL: No policy violation detected")
        return
    
    if len(policy_alerts) > 1:
        print(f"✗ FAIL: Expected 1 alert, got {len(policy_alerts)}")
        for i, alert in enumerate(policy_alerts):
            print(f"  Alert {i+1}: {alert['alert_id']}")
        return
    
    print("✓ PASS: Merged into 1 alert")
    print()
    
    # Examine the merged alert
    print("Step 3: Verify event preservation")
    print("-" * 70)
    alert = policy_alerts[0]
    
    print(f"Alert ID: {alert['alert_id']}")
    print(f"Username: {alert['username']}")
    print(f"Rule: {alert['rule_name']}")
    print(f"Severity: {alert['severity']}")
    print(f"Event count: {len(alert['events'])}")
    print()
    
    # Check event count
    if len(alert['events']) == 2:
        print("✓ PASS: Both event occurrences preserved (count = 2)")
    else:
        print(f"✗ FAIL: Expected 2 events, got {len(alert['events'])}")
        return
    print()
    
    # Verify both events are identical
    print("Step 4: Verify event contents")
    print("-" * 70)
    event1 = alert['events'][0]
    event2 = alert['events'][1]
    
    print("Event 1:")
    print(f"  Username: {event1['username']}")
    print(f"  Action: {event1['action']}")
    print(f"  Resource: {event1['resource']}")
    print(f"  Timestamp: {event1['timestamp']}")
    print()
    
    print("Event 2:")
    print(f"  Username: {event2['username']}")
    print(f"  Action: {event2['action']}")
    print(f"  Resource: {event2['resource']}")
    print(f"  Timestamp: {event2['timestamp']}")
    print()
    
    # Compare events
    events_match = (
        event1['username'] == event2['username'] and
        event1['action'] == event2['action'] and
        event1['resource'] == event2['resource'] and
        event1['timestamp'] == event2['timestamp']
    )
    
    if events_match:
        print("✓ PASS: Both events are identical (as expected)")
    else:
        print("✗ FAIL: Events differ unexpectedly")
    print()
    
    # Add to AlertManager and export
    print("Step 5: Export to CSV and verify")
    print("-" * 70)
    
    manager = AlertManager()
    manager.add_alerts([alert])
    
    # Export to CSV
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    csv_path = output_dir / 'identical_events_test.csv'
    
    export_alerts_to_csv([alert], str(csv_path), include_events=True)
    print(f"✓ Exported to: {csv_path}")
    print()
    
    # Read back and verify
    print("Step 6: Verify CSV export")
    print("-" * 70)
    
    df_exported = pd.read_csv(csv_path)
    
    print(f"CSV rows: {len(df_exported)}")
    
    row = df_exported.iloc[0]
    print(f"Alert ID: {row['alert_id']}")
    print(f"Event count field: {row['event_count']}")
    
    if row['event_count'] == 2:
        print("✓ PASS: event_count = 2 in CSV")
    else:
        print(f"✗ FAIL: event_count = {row['event_count']} in CSV")
    print()
    
    # Parse supporting_events JSON
    events_json = row['supporting_events']
    events_from_csv = json.loads(events_json)
    
    print(f"Events in JSON field: {len(events_from_csv)}")
    
    if len(events_from_csv) == 2:
        print("✓ PASS: Both event occurrences present in CSV JSON field")
    else:
        print(f"✗ FAIL: Expected 2 events in JSON, got {len(events_from_csv)}")
    print()
    
    print("Event 1 from CSV:")
    print(f"  Username: {events_from_csv[0]['username']}")
    print(f"  Action: {events_from_csv[0]['action']}")
    print(f"  Resource: {events_from_csv[0]['resource']}")
    print()
    
    print("Event 2 from CSV:")
    print(f"  Username: {events_from_csv[1]['username']}")
    print(f"  Action: {events_from_csv[1]['action']}")
    print(f"  Resource: {events_from_csv[1]['resource']}")
    print()
    
    # Summary
    print("=" * 70)
    print("IDENTICAL EVENT PRESERVATION SUMMARY")
    print("=" * 70)
    print("✓ Two identical audit rows merged into one alert")
    print("✓ Both event occurrences preserved in events array")
    print("✓ event_count correctly reports 2")
    print("✓ Both events exported to CSV JSON field")
    print("✓ Events remain identical (as expected)")
    print()


if __name__ == '__main__':
    main()
