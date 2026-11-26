"""
Phase 1 Demo: Data Validation and Import
"""

from pathlib import Path
from src.data.loader import load_audit_log


def print_separator():
    print("\n" + "=" * 80 + "\n")


def demo_clean_data():
    """Demonstrate loading clean, valid data"""
    print("DEMO 1: Loading Clean Audit Log Data")
    print("-" * 40)
    
    csv_path = Path("data/sample_logs/audit_log_clean.csv")
    result = load_audit_log(csv_path)
    
    print(f"Validation Status: {'✓ PASSED' if result['valid'] else '✗ FAILED'}")
    print(f"\nStatistics:")
    print(f"  Total Records:   {result['statistics']['total_records']}")
    print(f"  Valid Records:   {result['statistics']['valid_records']}")
    print(f"  Invalid Records: {result['statistics']['invalid_records']}")
    
    print(f"\nMessages:")
    for msg in result['messages']:
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "❌"}.get(msg['level'], "")
        print(f"  {emoji} [{msg['level'].upper()}] {msg['message']}")
    
    print(f"\nSample of Valid Records (first 5):")
    print(result['valid_records'].head().to_string(index=False))


def demo_variations():
    """Demonstrate handling of column name variations"""
    print("DEMO 2: Handling Column Name Variations")
    print("-" * 40)
    
    csv_path = Path("data/sample_logs/audit_log_variations.csv")
    result = load_audit_log(csv_path)
    
    print(f"Validation Status: {'✓ PASSED' if result['valid'] else '✗ FAILED'}")
    
    print(f"\nColumn Mappings:")
    if result['statistics']['columns_mapped']:
        for original, canonical in result['statistics']['columns_mapped'].items():
            print(f"  '{original}' → '{canonical}'")
    else:
        print("  No mappings needed")
    
    print(f"\nStatistics:")
    print(f"  Total Records:   {result['statistics']['total_records']}")
    print(f"  Valid Records:   {result['statistics']['valid_records']}")
    
    print(f"\nSample of Valid Records (first 3):")
    print(result['valid_records'].head(3).to_string(index=False))


def demo_mixed_data():
    """Demonstrate handling of mixed valid/invalid data"""
    print("DEMO 3: Handling Mixed Valid and Invalid Data")
    print("-" * 40)
    
    csv_path = Path("data/sample_logs/audit_log_issues.csv")
    result = load_audit_log(csv_path)
    
    print(f"Validation Status: {'✓ PASSED' if result['valid'] else '✗ FAILED'}")
    print(f"  (Valid if at least one record passes)")
    
    print(f"\nStatistics:")
    print(f"  Total Records:   {result['statistics']['total_records']}")
    print(f"  Valid Records:   {result['statistics']['valid_records']}")
    print(f"  Invalid Records: {result['statistics']['invalid_records']}")
    
    print(f"\nValidation Messages:")
    for msg in result['messages']:
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "❌"}.get(msg['level'], "")
        print(f"  {emoji} [{msg['level'].upper()}] {msg['message']}")
    
    if not result['invalid_records'].empty:
        print(f"\nSample of Rejected Records (first 5):")
        invalid_sample = result['invalid_records'].head()
        for idx, row in invalid_sample.iterrows():
            print(f"  Row {idx}: {row.get('rejection_reason', 'Unknown reason')}")
            print(f"    Username: {row.get('username', 'N/A')}, "
                  f"Timestamp: {row.get('timestamp', 'N/A')}, "
                  f"Action: {row.get('action', 'N/A')}")


def demo_empty_file():
    """Demonstrate handling of empty file"""
    print("DEMO 4: Handling Empty CSV File")
    print("-" * 40)
    
    csv_path = Path("data/sample_logs/audit_log_empty.csv")
    result = load_audit_log(csv_path)
    
    print(f"Validation Status: {'✗ FAILED' if not result['valid'] else '✓ PASSED'}")
    
    print(f"\nError Messages:")
    for msg in result['messages']:
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "❌"}.get(msg['level'], "")
        print(f"  {emoji} [{msg['level'].upper()}] {msg['message']}")


def demo_missing_file():
    """Demonstrate handling of missing file"""
    print("DEMO 5: Handling Missing File")
    print("-" * 40)
    
    csv_path = Path("data/sample_logs/nonexistent.csv")
    result = load_audit_log(csv_path)
    
    print(f"Validation Status: {'✗ FAILED' if not result['valid'] else '✓ PASSED'}")
    
    print(f"\nError Messages:")
    for msg in result['messages']:
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "❌"}.get(msg['level'], "")
        print(f"  {emoji} [{msg['level'].upper()}] {msg['message']}")


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print(" AuditGuard - Phase 1 Demonstration")
    print(" Data Validation and Import")
    print("=" * 80)
    
    demo_clean_data()
    print_separator()
    
    demo_variations()
    print_separator()
    
    demo_mixed_data()
    print_separator()
    
    demo_empty_file()
    print_separator()
    
    demo_missing_file()
    print_separator()
    
    print("✅ Phase 1 demonstration complete!")
    print("\nPhase 1 successfully implements:")
    print("  ✓ CSV file importing using Pandas")
    print("  ✓ Required field validation (username, timestamp, action, resource)")
    print("  ✓ Column name variation mapping")
    print("  ✓ Timestamp parsing and validation")
    print("  ✓ Empty field detection")
    print("  ✓ Comprehensive error handling")
    print("  ✓ Detailed validation reporting")
    print("  ✓ Separation of valid and invalid records")
    print("\n" + "=" * 80 + "\n")
