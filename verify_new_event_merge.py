"""
Targeted Verification: Adding New Events to Existing Alert

Tests that new qualifying events can be added to an existing alert
while preserving all management fields and status.
"""

import pandas as pd
from datetime import datetime, timedelta
from src.detection import run_detection
from src.alerts import AlertManager, AlertStatus

def main():
    print("=" * 70)
    print("VERIFICATION: Adding New Events to Existing Alert")
    print("=" * 70)
    print()
    
    # Step 1: Create initial audit event (policy violation)
    print("Step 1: Create initial audit event")
    print("-" * 70)
    
    initial_df = pd.DataFrame([{
        'username': 'test_user',
        'timestamp': '2024-01-15 10:00:00',
        'action': 'file_access',
        'resource': '/database/hr_records'  # Restricted resource
    }])
    initial_df['timestamp'] = pd.to_datetime(initial_df['timestamp'])
    
    print("Initial event:")
    print(f"  Username: {initial_df.iloc[0]['username']}")
    print(f"  Timestamp: {initial_df.iloc[0]['timestamp']}")
    print(f"  Action: {initial_df.iloc[0]['action']}")
    print(f"  Resource: {initial_df.iloc[0]['resource']}")
    print()
    
    # Step 2: Run detection and add to manager
    print("Step 2: Run detection and add to AlertManager")
    print("-" * 70)
    
    initial_alerts = run_detection(initial_df)
    print(f"Generated {len(initial_alerts)} alert(s)")
    
    # Find the policy violation alert
    policy_alerts = [a for a in initial_alerts if a['rule_name'] == 'policy_violation']
    if len(policy_alerts) == 0:
        print("✗ FAIL: No policy violation detected")
        return
    
    alert = policy_alerts[0]
    alert_id = alert['alert_id']
    print(f"Alert ID: {alert_id}")
    print(f"Initial event count: {len(alert['events'])}")
    
    manager = AlertManager()
    added_count = manager.add_alerts([alert])
    print(f"Added {added_count} alert(s) to manager")
    
    initial_alert = manager.get_alert(alert_id)
    print(f"Alert in manager - Event count: {len(initial_alert['events'])}")
    print()
    
    # Step 3: Update status and reviewer
    print("Step 3: Update status to UNDER_REVIEW")
    print("-" * 70)
    
    manager.update_alert_status(
        alert_id,
        AlertStatus.UNDER_REVIEW,
        reviewed_by='test_analyst'
    )
    
    alert_after_update = manager.get_alert(alert_id)
    print(f"Status: {alert_after_update['status']}")
    print(f"Reviewed by: {alert_after_update['reviewed_by']}")
    print(f"created_at: {alert_after_update['created_at']}")
    print(f"Event count: {len(alert_after_update['events'])}")
    
    original_created_at = alert_after_update['created_at']
    original_event = alert_after_update['events'][0]
    print()
    
    # Step 4: Create a NEW event that should merge into same alert
    print("Step 4: Create new event that merges into same alert")
    print("-" * 70)
    
    # Same user, slightly later time, SAME resource (policy violation)
    # This should generate same alert ID and merge
    new_df = pd.DataFrame([{
        'username': 'test_user',
        'timestamp': '2024-01-15 10:00:05',  # 5 seconds later
        'action': 'file_modify',  # Different action
        'resource': '/database/hr_records'  # Same restricted resource
    }])
    new_df['timestamp'] = pd.to_datetime(new_df['timestamp'])
    
    print("New event:")
    print(f"  Username: {new_df.iloc[0]['username']}")
    print(f"  Timestamp: {new_df.iloc[0]['timestamp']}")
    print(f"  Action: {new_df.iloc[0]['action']}")
    print(f"  Resource: {new_df.iloc[0]['resource']}")
    print()
    
    # Step 5: Run detection on BOTH events (simulating full re-scan)
    print("Step 5: Run detection on both events")
    print("-" * 70)
    
    combined_df = pd.concat([initial_df, new_df], ignore_index=True)
    print(f"Combined dataset: {len(combined_df)} events")
    
    updated_alerts = run_detection(combined_df)
    print(f"Generated {len(updated_alerts)} alert(s)")
    
    # Find alerts for our user
    policy_alerts_updated = [a for a in updated_alerts 
                            if a['rule_name'] == 'policy_violation' 
                            and a['username'] == 'test_user']
    print(f"Policy violation alerts for test_user: {len(policy_alerts_updated)}")
    
    if len(policy_alerts_updated) == 0:
        print("✗ FAIL: No policy alerts found")
        return
    
    # Check if we got one or two alerts
    if len(policy_alerts_updated) == 1:
        print("✓ Events merged into one alert (expected)")
        merged_alert = policy_alerts_updated[0]
        print(f"  Alert ID: {merged_alert['alert_id']}")
        print(f"  Event count: {len(merged_alert['events'])}")
    else:
        print(f"⚠ Got {len(policy_alerts_updated)} alerts (may have different IDs due to alert ID generation)")
        for i, a in enumerate(policy_alerts_updated):
            print(f"  Alert {i+1}: {a['alert_id']} - {len(a['events'])} events")
    
    # Add to manager
    print("\nAdding updated detection results to manager...")
    added_count = manager.add_alerts(updated_alerts)
    print(f"Added {added_count} NEW alert(s)")
    print()
    
    # Step 6: Verify results
    print("Step 6: Verification")
    print("-" * 70)
    
    final_alert = manager.get_alert(alert_id)
    
    if final_alert is None:
        print(f"✗ FAIL: Alert {alert_id} not found")
        return
    
    print(f"Alert ID: {final_alert['alert_id']}")
    print(f"Event count: {len(final_alert['events'])}")
    print(f"Status: {final_alert['status']}")
    print(f"Reviewed by: {final_alert['reviewed_by']}")
    print(f"created_at: {final_alert['created_at']}")
    print()
    
    # Verify alert count
    total_alerts = manager.get_alert_count()
    print(f"Total alerts in manager: {total_alerts}")
    if total_alerts == len(initial_alerts):
        print("✓ PASS: Alert count unchanged")
    else:
        print(f"✗ FAIL: Alert count changed from {len(initial_alerts)} to {total_alerts}")
    print()
    
    # Verify event count
    event_count = len(final_alert['events'])
    if event_count == 2:
        print("✓ PASS: Alert contains 2 events")
    else:
        print(f"✗ FAIL: Expected 2 events, got {event_count}")
    print()
    
    # Verify original event present
    original_event_found = any(
        e['action'] == original_event['action'] and
        e['resource'] == original_event['resource'] and
        e['timestamp'] == original_event['timestamp']
        for e in final_alert['events']
    )
    if original_event_found:
        print("✓ PASS: Original event still present")
    else:
        print("✗ FAIL: Original event not found")
    print()
    
    # Verify new event present
    new_event_found = any(
        e['action'] == 'file_modify' and
        e['resource'] == '/database/hr_records'
        for e in final_alert['events']
    )
    if new_event_found:
        print("✓ PASS: New event added")
    else:
        print("✗ FAIL: New event not found")
    print()
    
    # List all events
    print("Events in alert:")
    for i, event in enumerate(final_alert['events'], 1):
        print(f"  {i}. Action: {event['action']}, Time: {event['timestamp']}")
    print()
    
    # Verify created_at unchanged
    if final_alert['created_at'] == original_created_at:
        print("✓ PASS: created_at unchanged")
    else:
        print(f"✗ FAIL: created_at changed from {original_created_at} to {final_alert['created_at']}")
    print()
    
    # Verify status preserved
    if final_alert['status'] == 'under_review':
        print("✓ PASS: Status remains under_review")
    else:
        print(f"✗ FAIL: Status changed to {final_alert['status']}")
    print()
    
    # Verify reviewed_by preserved
    if final_alert['reviewed_by'] == 'test_analyst':
        print("✓ PASS: reviewed_by remains test_analyst")
    else:
        print(f"✗ FAIL: reviewed_by changed to {final_alert['reviewed_by']}")
    print()
    
    # Step 7: Re-add to verify no duplication
    print("Step 7: Re-add same detection results (should not duplicate events)")
    print("-" * 70)
    
    event_count_before = len(final_alert['events'])
    
    manager.add_alerts(updated_alerts)
    
    final_alert_after_rerun = manager.get_alert(alert_id)
    event_count_after = len(final_alert_after_rerun['events'])
    
    print(f"Event count before re-add: {event_count_before}")
    print(f"Event count after re-add: {event_count_after}")
    
    if event_count_after == event_count_before:
        print("✓ PASS: Events not duplicated on re-add")
    else:
        print(f"✗ FAIL: Event count changed from {event_count_before} to {event_count_after}")
    print()
    
    # Summary
    print("=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    all_pass = (
        total_alerts == len(initial_alerts) and
        event_count == 2 and
        original_event_found and
        new_event_found and
        final_alert['created_at'] == original_created_at and
        final_alert['status'] == 'under_review' and
        final_alert['reviewed_by'] == 'test_analyst' and
        event_count_after == event_count_before
    )
    
    if all_pass:
        print("✓ ALL CHECKS PASSED")
        print()
        print("Confirmed:")
        print("  ✓ Alert count unchanged")
        print("  ✓ Both events present (original + new)")
        print("  ✓ created_at preserved")
        print("  ✓ Status preserved (under_review)")
        print("  ✓ reviewed_by preserved (test_analyst)")
        print("  ✓ No duplication on re-add")
    else:
        print("✗ SOME CHECKS FAILED")
        print("Review output above for details")
    print()


if __name__ == '__main__':
    main()
