"""
CSV validation logic for audit log data
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Any


# Canonical schema
REQUIRED_FIELDS = ['username', 'timestamp', 'action', 'resource']

# Field mapping for column name variations
FIELD_MAPPINGS = {
    'username': ['user', 'user_id', 'userid', 'employee_id', 'username'],
    'timestamp': ['datetime', 'time', 'event_time', 'date', 'timestamp'],
    'action': ['event', 'activity', 'event_type', 'action_type', 'action'],
    'resource': ['target', 'object', 'resource_accessed', 'file', 'resource']
}


def _map_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, Dict[str, str]]:
    """
    Map column names to canonical schema.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Tuple of (mapped DataFrame, mapping dictionary)
    """
    df_mapped = df.copy()
    columns_mapped = {}
    
    # Convert all column names to lowercase for case-insensitive matching
    df_mapped.columns = df_mapped.columns.str.strip().str.lower()
    
    for canonical_name, variations in FIELD_MAPPINGS.items():
        for variation in variations:
            if variation in df_mapped.columns and canonical_name not in df_mapped.columns:
                df_mapped.rename(columns={variation: canonical_name}, inplace=True)
                if variation != canonical_name:
                    columns_mapped[variation] = canonical_name
                break
    
    return df_mapped, columns_mapped


def _validate_required_columns(df: pd.DataFrame) -> List[Dict[str, str]]:
    """
    Check if all required columns are present.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        List of error messages
    """
    messages = []
    missing_columns = [col for col in REQUIRED_FIELDS if col not in df.columns]
    
    if missing_columns:
        for col in missing_columns:
            messages.append({
                'level': 'error',
                'message': f"Missing required column: '{col}'"
            })
    
    return messages


def _validate_timestamps(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, List[Dict[str, str]]]:
    """
    Validate and parse timestamp column.
    
    Args:
        df: DataFrame with timestamp column
        
    Returns:
        Tuple of (valid records, invalid records, messages)
    """
    messages = []
    invalid_records = []
    
    # Try to parse timestamps
    df_copy = df.copy()
    df_copy['_parsed_timestamp'] = pd.to_datetime(df_copy['timestamp'], errors='coerce')
    
    # Identify invalid timestamps
    invalid_mask = df_copy['_parsed_timestamp'].isna()
    
    if invalid_mask.any():
        invalid_count = invalid_mask.sum()
        invalid_records_df = df_copy[invalid_mask].copy()
        invalid_records_df['rejection_reason'] = 'Invalid or missing timestamp'
        invalid_records.append(invalid_records_df.drop(columns=['_parsed_timestamp']))
        
        messages.append({
            'level': 'warning',
            'message': f"{invalid_count} record(s) with invalid timestamps removed"
        })
    
    # Keep only valid records
    valid_df = df_copy[~invalid_mask].copy()
    valid_df['timestamp'] = valid_df['_parsed_timestamp']
    valid_df.drop(columns=['_parsed_timestamp'], inplace=True)
    
    return valid_df, pd.concat(invalid_records) if invalid_records else pd.DataFrame(), messages


def _validate_non_empty_fields(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, List[Dict[str, str]]]:
    """
    Validate that required string fields are non-empty.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        Tuple of (valid records, invalid records, messages)
    """
    messages = []
    invalid_records = []
    
    string_fields = ['username', 'action', 'resource']
    
    for field in string_fields:
        if field in df.columns:
            # Check for null or empty strings after stripping whitespace
            df[field] = df[field].astype(str).str.strip()
            invalid_mask = (df[field].isna()) | (df[field] == '') | (df[field] == 'nan')
            
            if invalid_mask.any():
                invalid_count = invalid_mask.sum()
                invalid_records_df = df[invalid_mask].copy()
                invalid_records_df['rejection_reason'] = f"Empty or missing '{field}'"
                invalid_records.append(invalid_records_df)
                
                messages.append({
                    'level': 'warning',
                    'message': f"{invalid_count} record(s) with empty '{field}' removed"
                })
                
                # Remove invalid records
                df = df[~invalid_mask].copy()
    
    return df, pd.concat(invalid_records) if invalid_records else pd.DataFrame(), messages


def validate_audit_log(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate audit log DataFrame against required schema.
    
    Args:
        df: Input DataFrame from CSV
        
    Returns:
        Dictionary containing validation results:
        - valid: bool indicating overall validation success
        - valid_records: DataFrame with only valid records
        - invalid_records: DataFrame with rejected records and reasons
        - messages: List of validation messages
        - statistics: Dictionary with validation statistics
    """
    messages = []
    all_invalid_records = []
    
    # Check if DataFrame is empty
    if df.empty:
        return {
            'valid': False,
            'valid_records': pd.DataFrame(),
            'invalid_records': pd.DataFrame(),
            'messages': [{'level': 'error', 'message': 'CSV file is empty'}],
            'statistics': {
                'total_records': 0,
                'valid_records': 0,
                'invalid_records': 0,
                'columns_mapped': {}
            }
        }
    
    total_records = len(df)
    
    # Step 1: Map column names
    df_mapped, columns_mapped = _map_columns(df)
    
    if columns_mapped:
        mapping_msg = ', '.join([f"'{k}' → '{v}'" for k, v in columns_mapped.items()])
        messages.append({
            'level': 'info',
            'message': f"Mapped columns: {mapping_msg}"
        })
    
    # Step 2: Check required columns
    column_errors = _validate_required_columns(df_mapped)
    messages.extend(column_errors)
    
    if column_errors:
        # Critical error - cannot proceed
        return {
            'valid': False,
            'valid_records': pd.DataFrame(),
            'invalid_records': df.copy(),
            'messages': messages,
            'statistics': {
                'total_records': total_records,
                'valid_records': 0,
                'invalid_records': total_records,
                'columns_mapped': columns_mapped
            }
        }
    
    # Step 3: Validate timestamps
    valid_df, invalid_ts, ts_messages = _validate_timestamps(df_mapped)
    messages.extend(ts_messages)
    if not invalid_ts.empty:
        all_invalid_records.append(invalid_ts)
    
    # Step 4: Validate non-empty fields
    if not valid_df.empty:
        valid_df, invalid_fields, field_messages = _validate_non_empty_fields(valid_df)
        messages.extend(field_messages)
        if not invalid_fields.empty:
            all_invalid_records.append(invalid_fields)
    
    # Combine all invalid records
    invalid_records_df = pd.concat(all_invalid_records) if all_invalid_records else pd.DataFrame()
    
    # Statistics
    valid_count = len(valid_df)
    invalid_count = len(invalid_records_df)
    
    if valid_count > 0:
        messages.append({
            'level': 'info',
            'message': f"{valid_count} valid record(s) loaded successfully"
        })
    
    validation_success = valid_count > 0
    
    return {
        'valid': validation_success,
        'valid_records': valid_df,
        'invalid_records': invalid_records_df,
        'messages': messages,
        'statistics': {
            'total_records': total_records,
            'valid_records': valid_count,
            'invalid_records': invalid_count,
            'columns_mapped': columns_mapped
        }
    }
