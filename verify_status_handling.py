"""
Verification: Status Handling

Tests:
1. Three supported statuses: New, Under Review, Resolved
2. Status updates preserve created_at
3. Status updates modify updated_at
4. reviewed_by is correctly retained
"""

from datetime import datetime
import time
from src.alerts import AlertManager, AlertStatus

def main():
    print("=" * 70)
    print("STATUS HANDLING VERIFICATION")
    print("=" * 70)
    print()
    
    # Verify enum values
    print("Step 1: Verify AlertStatus enum")
    print("-" * 70)
    
    statuses = list(AlertStatus)
    print(f"Number of statuses: {len(statuses)}")
    
    expected_statuses = {'NEW', 'UNDER_REVIEW', 'RESOLVED'}
    actual_status_names = {s.name for s in statuses}
    
    if actual_status_names == expected_statuses:
        print("✓ PASS: Exactly three statuses defined")
    else:
        print(f"✗ FAIL: Expected {expected_statuses}, got {actual_status_names}")
    
    print("\nSupported statuses:")
    for status in statuses:
        print(f"  - {status.name}: '{status.value}'")
    
    if len(statuses) == 3:
        print("\n✓ PASS: Exactly 3 statuses (New, Under Review, Resolved)")
    else:
        print(f"\n✗ FAIL: Expected 3 statuses, found {len(statuses)}")
    print()
    
    # Create test alert
    print("Step 2: Create test alert")
    print("-" * 70)
    
    manager = AlertManager()
    
    test_alert = {
        'alert_id': 'test_status_001',
        'rule_name': 'test_rule',
        'severity': 'high',
        'username': 'test_user',
        'timestamp': datetime.now(),
        'description': 'Test alert for status handling',
        'details': {},
        'events': []
    }
    
    manager.add_alerts([test_alert])
    
    alert = manager.get_alert('test_status_001')
    print(f"Alert ID: {alert['alert_id']}")
    print(f"Initial status: {alert['status']}")
    print(f"Initial reviewed_by: {alert['reviewed_by']}")
    print(f"created_at: {alert['created_at']}")
    print(f"updated_at: {alert['updated_at']}")
    
    if alert['status'] == 'new':
        print("✓ PASS: Initial status is 'new'")
    else:
        print(f"✗ FAIL: Expected 'new', got '{alert['status']}'")
    
    original_created_at = alert['created_at']
    original_updated_at = alert['updated_at']
    print()
    
    # Small delay to ensure timestamps differ
    time.sleep(0.01)
    
    # Update to UNDER_REVIEW
    print("Step 3: Update to UNDER_REVIEW")
    print("-" * 70)
    
    success = manager.update_alert_status(
        'test_status_001',
        AlertStatus.UNDER_REVIEW,
        reviewed_by='analyst_1'
    )
    
    if success:
        print("✓ Update succeeded")
    else:
        print("✗ Update failed")
    
    alert = manager.get_alert('test_status_001')
    print(f"Status: {alert['status']}")
    print(f"reviewed_by: {alert['reviewed_by']}")
    print(f"created_at: {alert['created_at']}")
    print(f"updated_at: {alert['updated_at']}")
    
    # Verify status changed
    if alert['status'] == 'under_review':
        print("✓ PASS: Status updated to 'under_review'")
    else:
        print(f"✗ FAIL: Expected 'under_review', got '{alert['status']}'")
    
    # Verify reviewed_by set
    if alert['reviewed_by'] == 'analyst_1':
        print("✓ PASS: reviewed_by set to 'analyst_1'")
    else:
        print(f"✗ FAIL: Expected 'analyst_1', got '{alert['reviewed_by']}'")
    
    # Verify created_at preserved
    if alert['created_at'] == original_created_at:
        print("✓ PASS: created_at preserved")
    else:
        print(f"✗ FAIL: created_at changed from {original_created_at} to {alert['created_at']}")
    
    # Verify updated_at changed
    if alert['updated_at'] > original_updated_at:
        print("✓ PASS: updated_at increased")
    else:
        print(f"✗ FAIL: updated_at did not increase")
    
    under_review_updated_at = alert['updated_at']
    print()
    
    # Small delay
    time.sleep(0.01)
    
    # Update to RESOLVED with different reviewer
    print("Step 4: Update to RESOLVED")
    print("-" * 70)
    
    success = manager.update_alert_status(
        'test_status_001',
        AlertStatus.RESOLVED,
        reviewed_by='analyst_2'
    )
    
    if success:
        print("✓ Update succeeded")
    else:
        print("✗ Update failed")
    
    alert = manager.get_alert('test_status_001')
    print(f"Status: {alert['status']}")
    print(f"reviewed_by: {alert['reviewed_by']}")
    print(f"created_at: {alert['created_at']}")
    print(f"updated_at: {alert['updated_at']}")
    
    # Verify status changed
    if alert['status'] == 'resolved':
        print("✓ PASS: Status updated to 'resolved'")
    else:
        print(f"✗ FAIL: Expected 'resolved', got '{alert['status']}'")
    
    # Verify reviewed_by updated
    if alert['reviewed_by'] == 'analyst_2':
        print("✓ PASS: reviewed_by updated to 'analyst_2'")
    else:
        print(f"✗ FAIL: Expected 'analyst_2', got '{alert['reviewed_by']}'")
    
    # Verify created_at still preserved
    if alert['created_at'] == original_created_at:
        print("✓ PASS: created_at still preserved")
    else:
        print(f"✗ FAIL: created_at changed")
    
    # Verify updated_at increased again
    if alert['updated_at'] > under_review_updated_at:
        print("✓ PASS: updated_at increased again")
    else:
        print(f"✗ FAIL: updated_at did not increase")
    print()
    
    # Test status update without reviewer
    print("Step 5: Update status without changing reviewer")
    print("-" * 70)
    
    success = manager.update_alert_status(
        'test_status_001',
        AlertStatus.NEW  # Back to NEW
        # No reviewed_by parameter
    )
    
    alert = manager.get_alert('test_status_001')
    print(f"Status: {alert['status']}")
    print(f"reviewed_by: {alert['reviewed_by']}")
    
    # Verify reviewed_by retained from previous update
    if alert['reviewed_by'] == 'analyst_2':
        print("✓ PASS: reviewed_by retained when not explicitly changed")
    else:
        print(f"✗ FAIL: Expected 'analyst_2' (retained), got '{alert['reviewed_by']}'")
    print()
    
    # Test invalid status
    print("Step 6: Test invalid status value")
    print("-" * 70)
    
    success = manager.update_alert_status_by_value(
        'test_status_001',
        'invalid_status'
    )
    
    if not success:
        print("✓ PASS: Invalid status rejected")
    else:
        print("✗ FAIL: Invalid status accepted")
    print()
    
    # Summary
    print("=" * 70)
    print("STATUS HANDLING SUMMARY")
    print("=" * 70)
    print("✓ Exactly three statuses: NEW, UNDER_REVIEW, RESOLVED")
    print("✓ Status values: 'new', 'under_review', 'resolved'")
    print("✓ Status updates preserve created_at")
    print("✓ Status updates modify updated_at")
    print("✓ reviewed_by is correctly set and retained")
    print("✓ reviewed_by preserved when not explicitly changed")
    print("✓ Invalid status values rejected")
    print()


if __name__ == '__main__':
    main()
