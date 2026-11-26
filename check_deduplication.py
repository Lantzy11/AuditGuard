"""Check for alert ID deduplication"""

from src.data.loader import load_audit_log
from src.detection import run_specific_rules
from src.detection.rules import detect_policy_violations
from src.detection.config import get_config
from collections import Counter

result = load_audit_log('data/sample_logs/audit_log_detection_scenarios.csv')
df = result['valid_records']

# Using engine (with deduplication)
alerts_engine = run_specific_rules(df, ['policy_violations'])
print(f'Alerts via engine (with deduplication): {len(alerts_engine)}')

# Direct call (no deduplication)
alerts_direct = detect_policy_violations(df, get_config())
print(f'Alerts via direct call (no deduplication): {len(alerts_direct)}')

# Check alert IDs
alert_ids_direct = [a['alert_id'] for a in alerts_direct]

print(f'\nTotal alerts generated: {len(alert_ids_direct)}')
print(f'Unique alert IDs: {len(set(alert_ids_direct))}')
print(f'Duplicate IDs: {len(alert_ids_direct) - len(set(alert_ids_direct))}')

if len(alert_ids_direct) != len(set(alert_ids_direct)):
    print(f'\nFound duplicate alert IDs!')
    duplicates = [id for id, count in Counter(alert_ids_direct).items() if count > 1]
    print(f'Number of duplicate IDs: {len(duplicates)}')
    
    for dup_id in duplicates[:5]:
        matching = [a for a in alerts_direct if a['alert_id'] == dup_id]
        print(f'\nDuplicate ID: {dup_id}')
        for a in matching:
            vtype = a['details']['violation_type']
            print(f'  User: {a["username"]}, Time: {a["timestamp"]}, Type: {vtype}')
            if vtype == 'restricted_resource':
                print(f'    Resource: {a["details"]["resource"]}')
            else:
                print(f'    Action: {a["details"]["action"]}')
