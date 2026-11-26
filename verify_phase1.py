"""
Final verification script for Phase 1
"""

from src.data.loader import load_audit_log
from pathlib import Path


def verify_clean_csv():
    """Verify audit_log_clean.csv loads successfully"""
    print("=" * 80)
    print("VERIFICATION 1: audit_log_clean.csv")
    print("=" * 80)
    
    result = load_audit_log('data/sample_logs/audit_log_clean.csv')
    
    print(f"✓ Valid: {result['valid']}")
    print(f"✓ Total Records: {result['statistics']['total_records']}")
    print(f"✓ Valid Records: {result['statistics']['valid_records']}")
    print(f"✓ Invalid Records: {result['statistics']['invalid_records']}")
    print(f"✓ Columns: {list(result['valid_records'].columns)}")
    print(f"\nFirst 3 records:")
    print(result['valid_records'].head(3).to_string(index=False))
    print(f"\nLast 3 records:")
    print(result['valid_records'].tail(3).to_string(index=False))
    return result


def verify_issues_csv():
    """Verify audit_log_issues.csv correctly separates records"""
    print("\n" + "=" * 80)
    print("VERIFICATION 2: audit_log_issues.csv (Mixed Valid/Invalid)")
    print("=" * 80)
    
    result = load_audit_log('data/sample_logs/audit_log_issues.csv')
    
    print(f"✓ Valid: {result['valid']}")
    print(f"✓ Total Records: {result['statistics']['total_records']}")
    print(f"✓ Valid Records: {result['statistics']['valid_records']}")
    print(f"✓ Invalid Records: {result['statistics']['invalid_records']}")
    
    print("\nValidation Messages:")
    for msg in result['messages']:
        print(f"  [{msg['level'].upper()}] {msg['message']}")
    
    print(f"\nRejection Reason Breakdown:")
    if not result['invalid_records'].empty:
        rejection_counts = result['invalid_records']['rejection_reason'].value_counts()
        for reason, count in rejection_counts.items():
            print(f"  - {reason}: {count} records")
    
    print(f"\nSample Invalid Records (first 3):")
    for idx, row in result['invalid_records'].head(3).iterrows():
        print(f"  Row {idx}: {row.get('rejection_reason', 'Unknown')}")
        print(f"    username={row.get('username', 'N/A')}, timestamp={row.get('timestamp', 'N/A')}, "
              f"action={row.get('action', 'N/A')}, resource={row.get('resource', 'N/A')}")
    
    return result


def verify_variations_csv():
    """Verify audit_log_variations.csv correctly maps columns"""
    print("\n" + "=" * 80)
    print("VERIFICATION 3: audit_log_variations.csv (Column Mapping)")
    print("=" * 80)
    
    result = load_audit_log('data/sample_logs/audit_log_variations.csv')
    
    print(f"✓ Valid: {result['valid']}")
    print(f"✓ Total Records: {result['statistics']['total_records']}")
    print(f"✓ Valid Records: {result['statistics']['valid_records']}")
    
    print("\nColumn Mappings Applied:")
    if result['statistics']['columns_mapped']:
        for original, canonical in result['statistics']['columns_mapped'].items():
            print(f"  '{original}' → '{canonical}'")
    else:
        print("  (No mappings needed)")
    
    print(f"\nFinal Columns: {list(result['valid_records'].columns)}")
    print(f"\nSample Records (first 3):")
    print(result['valid_records'].head(3).to_string(index=False))
    
    return result


def check_timestamps():
    """Check timestamp patterns and date ranges"""
    print("\n" + "=" * 80)
    print("VERIFICATION 4: Timestamp Analysis")
    print("=" * 80)
    
    result = load_audit_log('data/sample_logs/audit_log_clean.csv')
    
    timestamps = result['valid_records']['timestamp']
    
    print(f"✓ Earliest timestamp: {timestamps.min()}")
    print(f"✓ Latest timestamp: {timestamps.max()}")
    print(f"✓ Date range: {(timestamps.max() - timestamps.min()).days} days")
    
    # Check if dates are in the future
    from datetime import datetime
    now = datetime.now()
    future_dates = timestamps[timestamps > now]
    
    print(f"\nTimestamp Patterns:")
    print(f"  Current date: {now.strftime('%Y-%m-%d')}")
    print(f"  Future dates: {len(future_dates)} out of {len(timestamps)}")
    
    if len(future_dates) > 0:
        print(f"\n⚠️  NOTE: Synthetic data contains future dates (2026)")
        print(f"     This is intentional for testing purposes")
        print(f"     In production, use current/past dates")
    
    return result


def verify_all_statistics():
    """Compile statistics from all test files"""
    print("\n" + "=" * 80)
    print("VERIFICATION 5: Complete Statistics Summary")
    print("=" * 80)
    
    files = [
        'data/sample_logs/audit_log_clean.csv',
        'data/sample_logs/audit_log_variations.csv',
        'data/sample_logs/audit_log_issues.csv'
    ]
    
    total_loaded = 0
    total_valid = 0
    total_invalid = 0
    
    for file in files:
        result = load_audit_log(file)
        total_loaded += result['statistics']['total_records']
        total_valid += result['statistics']['valid_records']
        total_invalid += result['statistics']['invalid_records']
    
    print(f"Across all test files:")
    print(f"  Total records loaded: {total_loaded}")
    print(f"  Total valid records: {total_valid}")
    print(f"  Total invalid records: {total_invalid}")
    print(f"  Overall validation rate: {(total_valid/total_loaded)*100:.1f}%")


if __name__ == '__main__':
    print("\n" + "█" * 80)
    print("  PHASE 1 FINAL VERIFICATION")
    print("█" * 80)
    
    verify_clean_csv()
    verify_issues_csv()
    verify_variations_csv()
    check_timestamps()
    verify_all_statistics()
    
    print("\n" + "█" * 80)
    print("  ✅ PHASE 1 VERIFICATION COMPLETE")
    print("█" * 80 + "\n")
