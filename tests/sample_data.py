"""
Synthetic audit log data generator for testing
"""

import pandas as pd
from datetime import datetime, timedelta
import random
from pathlib import Path


# Sample data pools
USERNAMES = ['jdoe', 'asmith', 'bjones', 'cwilliams', 'dgarcia', 'emartinez', 'flopez', 'ganderson']
ACTIONS = ['login', 'logout', 'file_access', 'file_download', 'file_delete', 'database_query', 'config_change', 'export_data']
RESOURCES = [
    '/docs/financial_report_q4.xlsx',
    '/docs/employee_roster.pdf',
    '/database/hr_records',
    '/database/customer_data',
    '/config/security_settings',
    '/files/project_alpha/specs.docx',
    '/files/confidential/merger_plans.pdf',
    '/system/admin_panel'
]


def generate_clean_audit_log(num_records: int = 100, start_date: datetime = None) -> pd.DataFrame:
    """
    Generate clean, valid audit log data.
    
    Args:
        num_records: Number of records to generate
        start_date: Starting datetime (defaults to 7 days ago)
        
    Returns:
        DataFrame with valid audit log records
    """
    if start_date is None:
        start_date = datetime.now() - timedelta(days=7)
    
    records = []
    
    for i in range(num_records):
        timestamp = start_date + timedelta(
            days=random.randint(0, 7),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        
        record = {
            'username': random.choice(USERNAMES),
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'action': random.choice(ACTIONS),
            'resource': random.choice(RESOURCES)
        }
        records.append(record)
    
    return pd.DataFrame(records)


def generate_audit_log_with_variations(num_records: int = 100) -> pd.DataFrame:
    """
    Generate audit log with column name variations.
    
    Args:
        num_records: Number of records to generate
        
    Returns:
        DataFrame with varied column names
    """
    df = generate_clean_audit_log(num_records)
    
    # Rename columns to variations
    df.rename(columns={
        'username': 'user_id',
        'timestamp': 'datetime',
        'action': 'event_type',
        'resource': 'target'
    }, inplace=True)
    
    return df


def generate_audit_log_with_issues(num_valid: int = 50, num_invalid: int = 20) -> pd.DataFrame:
    """
    Generate audit log with both valid and invalid records.
    
    Args:
        num_valid: Number of valid records
        num_invalid: Number of invalid records
        
    Returns:
        DataFrame with mixed valid/invalid records
    """
    # Start with valid records
    valid_df = generate_clean_audit_log(num_valid)
    
    # Generate invalid records
    invalid_records = []
    
    issue_types = ['missing_timestamp', 'invalid_timestamp', 'empty_username', 'empty_action', 'empty_resource']
    
    for _ in range(num_invalid):
        issue = random.choice(issue_types)
        
        if issue == 'missing_timestamp':
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': None,
                'action': random.choice(ACTIONS),
                'resource': random.choice(RESOURCES)
            }
        elif issue == 'invalid_timestamp':
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': 'invalid-date-format',
                'action': random.choice(ACTIONS),
                'resource': random.choice(RESOURCES)
            }
        elif issue == 'empty_username':
            record = {
                'username': '',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'action': random.choice(ACTIONS),
                'resource': random.choice(RESOURCES)
            }
        elif issue == 'empty_action':
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'action': '',
                'resource': random.choice(RESOURCES)
            }
        else:  # empty_resource
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'action': random.choice(ACTIONS),
                'resource': ''
            }
        
        invalid_records.append(record)
    
    invalid_df = pd.DataFrame(invalid_records)
    
    # Combine and shuffle
    combined_df = pd.concat([valid_df, invalid_df], ignore_index=True)
    return combined_df.sample(frac=1).reset_index(drop=True)


def generate_audit_log_missing_columns() -> pd.DataFrame:
    """
    Generate audit log missing required columns.
    
    Returns:
        DataFrame missing 'action' and 'resource' columns
    """
    df = generate_clean_audit_log(50)
    return df[['username', 'timestamp']]  # Missing action and resource


def save_sample_csv_files(output_dir: Path):
    """
    Generate and save sample CSV files for testing.
    
    Args:
        output_dir: Directory to save sample files
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Clean data
    clean_df = generate_clean_audit_log(150)
    clean_df.to_csv(output_dir / 'audit_log_clean.csv', index=False)
    
    # Data with issues
    issues_df = generate_audit_log_with_issues(80, 20)
    issues_df.to_csv(output_dir / 'audit_log_issues.csv', index=False)
    
    # Data with column variations
    variations_df = generate_audit_log_with_variations(100)
    variations_df.to_csv(output_dir / 'audit_log_variations.csv', index=False)
    
    # Empty file
    empty_df = pd.DataFrame()
    empty_df.to_csv(output_dir / 'audit_log_empty.csv', index=False)
    
    print(f"Sample CSV files generated in: {output_dir}")


def generate_unusual_hours_data(num_records: int = 50) -> pd.DataFrame:
    """
    Generate audit log data with activity during unusual hours.
    
    Args:
        num_records: Number of records to generate
        
    Returns:
        DataFrame with unusual hours activity
    """
    records = []
    base_date = datetime.now() - timedelta(days=1)
    
    # Generate events at unusual hours (10 PM to 5 AM)
    unusual_hours = [22, 23, 0, 1, 2, 3, 4]
    
    for i in range(num_records):
        hour = random.choice(unusual_hours)
        timestamp = base_date.replace(
            hour=hour,
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )
        
        record = {
            'username': random.choice(USERNAMES),
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'action': random.choice(ACTIONS),
            'resource': random.choice(RESOURCES)
        }
        records.append(record)
    
    return pd.DataFrame(records)


def generate_bulk_access_data(username: str = 'jdoe', access_count: int = 60, window_minutes: int = 50) -> pd.DataFrame:
    """
    Generate audit log data with bulk file access.
    
    Args:
        username: Username performing bulk access
        access_count: Number of file_access events
        window_minutes: Time span in minutes
        
    Returns:
        DataFrame with bulk access activity
    """
    records = []
    start_time = datetime.now() - timedelta(hours=2)
    
    # Generate access events within the window
    for i in range(access_count):
        offset_minutes = (window_minutes / access_count) * i
        timestamp = start_time + timedelta(minutes=offset_minutes)
        
        record = {
            'username': username,
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'action': 'file_access',
            'resource': random.choice(RESOURCES)
        }
        records.append(record)
    
    return pd.DataFrame(records)


def generate_atypical_downloads_data(username: str = 'asmith', download_count: int = 30, window_minutes: int = 45) -> pd.DataFrame:
    """
    Generate audit log data with atypical downloads.
    
    Args:
        username: Username performing downloads
        download_count: Number of file_download events
        window_minutes: Time span in minutes
        
    Returns:
        DataFrame with download activity
    """
    records = []
    start_time = datetime.now() - timedelta(hours=1)
    
    # Generate download events within the window
    for i in range(download_count):
        offset_minutes = (window_minutes / download_count) * i
        timestamp = start_time + timedelta(minutes=offset_minutes)
        
        record = {
            'username': username,
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'action': 'file_download',
            'resource': random.choice(RESOURCES)
        }
        records.append(record)
    
    return pd.DataFrame(records)


def generate_policy_violation_data(num_records: int = 20) -> pd.DataFrame:
    """
    Generate audit log data with policy violations.
    
    Args:
        num_records: Number of violation records
        
    Returns:
        DataFrame with policy violations
    """
    records = []
    base_time = datetime.now() - timedelta(hours=3)
    
    restricted_resources = [
        '/database/hr_records',
        '/database/customer_data',
        '/files/confidential/salary_data.xlsx',
        '/files/confidential/merger_plans.pdf',
        '/config/security_settings'
    ]
    
    prohibited_actions = ['file_delete', 'config_change', 'export_data']
    
    for i in range(num_records):
        timestamp = base_time + timedelta(minutes=random.randint(0, 180))
        
        # Randomly choose violation type
        if random.random() < 0.5:
            # Restricted resource access
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'action': random.choice(['file_access', 'file_download', 'database_query']),
                'resource': random.choice(restricted_resources)
            }
        else:
            # Prohibited action
            record = {
                'username': random.choice(USERNAMES),
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'action': random.choice(prohibited_actions),
                'resource': random.choice(RESOURCES)
            }
        
        records.append(record)
    
    return pd.DataFrame(records)


def generate_mixed_detection_scenario() -> pd.DataFrame:
    """
    Generate comprehensive detection scenario with multiple rule triggers.
    
    Returns:
        DataFrame with various detection scenarios
    """
    # Normal activity
    normal = generate_clean_audit_log(50)
    
    # Unusual hours
    unusual = generate_unusual_hours_data(10)
    
    # Bulk access
    bulk = generate_bulk_access_data('bjones', 55, 55)
    
    # Atypical downloads
    downloads = generate_atypical_downloads_data('cwilliams', 25, 50)
    
    # Policy violations
    violations = generate_policy_violation_data(15)
    
    # Combine all
    combined = pd.concat([normal, unusual, bulk, downloads, violations], ignore_index=True)
    
    # Sort by timestamp
    combined['timestamp'] = pd.to_datetime(combined['timestamp'])
    combined = combined.sort_values('timestamp').reset_index(drop=True)
    combined['timestamp'] = combined['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    return combined


if __name__ == '__main__':
    # Generate sample files when run directly
    base_dir = Path(__file__).parent.parent / 'data' / 'sample_logs'
    save_sample_csv_files(base_dir)
    
    # Generate detection scenario file
    detection_df = generate_mixed_detection_scenario()
    detection_df.to_csv(base_dir / 'audit_log_detection_scenarios.csv', index=False)
    print(f"Detection scenario file generated: {base_dir / 'audit_log_detection_scenarios.csv'}")
