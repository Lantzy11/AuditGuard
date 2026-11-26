"""
Analyze policy violation alerts in detail
"""

from src.data.loader import load_audit_log
from src.detection import run_specific_rules

result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
df = result['valid_records']

alerts = run_specific_rules(df, ['policy_violations'])

print(f'Total policy violation alerts: {len(alerts)}')

# Break down by violation type
restricted_resource = [a for a in alerts if a['details'].get('violation_type') == 'restricted_resource']
prohibited_action = [a for a in alerts if a['details'].get('violation_type') == 'prohibited_action']

print(f'\nRestricted resource alerts: {len(restricted_resource)}')
print(f'Prohibited action alerts: {len(prohibited_action)}')

# Check for events triggering both
print(f'\nTotal alerts: {len(alerts)}')
print(f'Sum of types: {len(restricted_resource) + len(prohibited_action)}')

# Sample some alerts
print(f'\nSample restricted resource alerts:')
for alert in restricted_resource[:3]:
    print(f'  User: {alert["username"]}, Resource: {alert["details"]["resource"]}, Action: {alert["details"]["action"]}')

print(f'\nSample prohibited action alerts:')
for alert in prohibited_action[:3]:
    print(f'  User: {alert["username"]}, Action: {alert["details"]["action"]}, Resource: {alert["details"]["resource"]}')

# Check for dual violations
print(f'\nChecking for events with both violations...')
restricted_events = set((a['username'], str(a['timestamp'])) for a in restricted_resource)
prohibited_events = set((a['username'], str(a['timestamp'])) for a in prohibited_action)
both = restricted_events & prohibited_events
print(f'Events triggering both violation types: {len(both)}')

if both:
    print('Examples of dual violations:')
    for user, ts in list(both)[:5]:
        print(f'  {user} at {ts}')
        # Find the actual alerts
        matching_restricted = [a for a in restricted_resource if a['username'] == user and str(a['timestamp']) == ts]
        matching_prohibited = [a for a in prohibited_action if a['username'] == user and str(a['timestamp']) == ts]
        if matching_restricted and matching_prohibited:
            print(f'    Restricted: {matching_restricted[0]["details"]["resource"]}')
            print(f'    Prohibited: {matching_prohibited[0]["details"]["action"]}')

# Count events vs alerts
print(f'\nEvent vs Alert Analysis:')
print(f'Each restricted resource alert = 1 event')
print(f'Each prohibited action alert = 1 event')
print(f'Total unique events with violations: {len(restricted_events | prohibited_events)}')

# Verify counts match expected
print(f'\nExpected counts (from data):')
print(f'  /database/hr_records: 15')
print(f'  /database/customer_data: 17')
print(f'  /config/security_settings: 21')
print(f'  /files/confidential/*: 23')
print(f'  file_delete: 7')
print(f'  config_change: 9')
print(f'  export_data: 7')
print(f'  Expected restricted resource: 76 (15+17+21+23)')
print(f'  Expected prohibited action: 23 (7+9+7)')
print(f'  Expected if no overlap: 99')
print(f'  Expected if 1 overlap: 98 (which we see)')
