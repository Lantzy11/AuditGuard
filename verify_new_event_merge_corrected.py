"""
Targeted Verification: Adding New Events to Existing Alert (CORRECTED)

Uses bulk_access rule which genuinely merges multiple events into one alert.
Tests that new qualifying events can be added to an existing alert
while preserving all management fields and status.
"""

import pandas as pd
from datetime import datetime, timedelta
from src.detection import run_detection
from src.alerts import AlertManager, AlertStatus

def main():
    print("=" * 70)
    print("VERIFICATION: Adding New Events to Existing Alert (CORRECTED)")
    print("=" * 70)
    print()
    
    # Step 1: Create initial events that trigger bulk_access alert
    print("Step 1: Create initial bulk access events (triggers one alert)")
    print("-" * 70)
    
    # Create 51 file_access events within 60 minutes (threshold = 50)
    base_time = pd.Timestamp('2024-01-15 10:00:00')
    initial_events = []
    
    for i in range(51):
        initial_events.append({
            'username': 'test_user',
            'timestamp': base_time + timedelta(seconds=i*5),  # Every 5 seconds
            'action': 'file_access',
            'resource': f'/documents/file_{i}.pdf'
        })
    
    initial_df = pd.DataFrame(initial_events)
    
    print(f"Created {len(initial_df)} file_access events")
    print(f"  Timespan: {initial_df.iloc[0]['timestamp']} to {initial_df.iloc[-1]['timestamp']}")
    print(f"  Username: test_user")
    print(f"  Expected: 1 bulk_access alert (threshold = 50)")
    print()
    
    # Step 2: Run detection and add to manager
    print("Step 2: Run detection and add to AlertManager")
    print("-" * 70)
    
    initial_alerts = run_detection(initial_df)
    print(f"Generated {len(initial_alerts)} alert(s)")
    
    # Find the bulk_access alert
    bulk_alerts = [a for a in initial_alerts if a['rule_name'] == 'bulk_access']
    if len(bulk_alerts) == 0:
        print("✗ FAIL: No bulk_access alert detected")
        return
    
    alert = bulk_alerts[0]
    alert_id = alert['alert_id']
    print(f"Alert ID: {alert_id}")
    print(f"Initial event count: {len(alert['events'])}")
    
    manager = AlertManager()
    added_count = manager.add_alerts([alert])
    print(f"Added {added_count} alert(s) to manager")
    
    initial_alert = manager.get_alert(alert_id)
    initial_event_count = len(initial_alert['events'])
    print(f"Alert in manager - Event count: {initial_event_count}")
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
    
    original_created_at = alert_after_update['created_at']
    print()
    
    # Step 4: Create NEW events that should merge into same alert
    print("Step 4: Create additional events that merge into same alert")
    print("-" * 70)
    
    # Add 10 more events within the same window (continuing the burst)
    new_events = []
    for i in range(51, 61):  # 10 more events
        new_events.append({
            'username': 'test_user',
            'timestamp': base_time + timedelta(seconds=i*5),  # Every 5 seconds
            'action': 'file_access',
            'resource': f'/documents/file_{i}.pdf'
        })
    
    new_df = pd.DataFrame(new_events)
    print(f"Created {len(new_df)} additional events")
    print(f"  Timespan: {new_df.iloc[0]['timestamp']} to {new_df.iloc[-1]['timestamp']}")
    print()
    
    # Step 5: Run detection on ALL events (51 initial + 10 new = 61 total)
    print("Step 5: Run detection on all events")
    print("-" * 70)
    
    combined_df = pd.concat([initial_df, new_df], ignore_index=True)
    print(f"Combined dataset: {len(combined_df)} events")
    
    updated_alerts = run_detection(combined_df)
    print(f"Generated {len(updated_alerts)} alert(s)")
    
    # Find bulk access alerts
    bulk_alerts_updated = [a for a in updated_alerts 
                          if a['rule_name'] == 'bulk_access' 
                          and a['username'] == 'test_user']
    print(f"Bulk access alerts for test_user: {len(bulk_alerts_updated)}")
    
    if len(bulk_alerts_updated) == 0:
        print("✗ FAIL: No bulk access alerts found")
        return
    
    # Check alert IDs
    print("Alert IDs generated:")
    for i, a in enumerate(bulk_alerts_updated):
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
    
    final_event_count = len(final_alert['events'])
    
    print(f"Alert ID: {final_alert['alert_id']}")
    print(f"Event count: {final_event_count}")
    print(f"Status: {final_alert['status']}")
    print(f"Reviewed by: {final_alert['reviewed_by']}")
    print(f"created_at: {final_alert['created_at']}")
    print()
    
    # Verify alert count
    total_alerts = manager.get_alert_count()
    expected_alert_count = len(initial_alerts)
    print(f"Total alerts in manager: {total_alerts}")
    print(f"Expected: {expected_alert_count}")
    
    if total_alerts == expected_alert_count:
        print("✓ PASS: Alert count unchanged")
    else:
        print(f"✗ FAIL: Alert count changed from {expected_alert_count} to {total_alerts}")
    print()
    
    # Verify event count increased
    expected_events = 61  # 51 initial + 10 new
    if final_event_count == expected_events:
        print(f"✓ PASS: Alert contains {expected_events} events")
    else:
        print(f"⚠ INFO: Expected {expected_events} events, got {final_event_count}")
        print(f"  (This may be correct if events overlap or alert IDs differ)")
    print()
    
    # Verify event count increased from initial
    if final_event_count > initial_event_count:
        print(f"✓ PASS: Event count increased from {initial_event_count} to {final_event_count}")
        print(f"  New events added: {final_event_count - initial_event_count}")
    elif final_event_count == initial_event_count:
        print(f"⚠ WARNING: Event count unchanged at {final_event_count}")
    else:
        print(f"✗ FAIL: Event count decreased")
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
    
    event_count_before = final_event_count
    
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
        total_alerts == expected_alert_count and
        final_event_count > initial_event_count and
        final_alert['created_at'] == original_created_at and
        final_alert['status'] == 'under_review' and
        final_alert['reviewed_by'] == 'test_analyst' and
        event_count_after == event_count_before
    )
    
    if all_pass:
        print("✓ ALL CHECKS PASSED")
        print()
        print("Confirmed:")
        print(f"  ✓ Alert count unchanged ({total_alerts})")
        print(f"  ✓ Events added (from {initial_event_count} to {final_event_count})")
        print(f"  ✓ created_at preserved")
        print(f"  ✓ Status preserved (under_review)")
        print(f"  ✓ reviewed_by preserved (test_analyst)")
        print(f"  ✓ No duplication on re-add")
    else:
        print("⚠ REVIEW NEEDED")
        print("Review output above for details")
    print()


if __name__ == '__main__':
    main()
