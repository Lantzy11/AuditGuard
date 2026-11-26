"""
Unit tests for data validation
"""

import pytest
import pandas as pd
from datetime import datetime

from src.data.validator import (
    validate_audit_log,
    _map_columns,
    _validate_required_columns,
    _validate_timestamps,
    _validate_non_empty_fields,
    REQUIRED_FIELDS
)


class TestColumnMapping:
    """Test column name mapping functionality"""
    
    def test_map_standard_columns(self):
        """Test that standard column names are preserved"""
        df = pd.DataFrame({
            'username': ['user1'],
            'timestamp': ['2024-01-15 10:00:00'],
            'action': ['login'],
            'resource': ['/system']
        })
        
        mapped_df, mappings = _map_columns(df)
        
        assert 'username' in mapped_df.columns
        assert 'timestamp' in mapped_df.columns
        assert 'action' in mapped_df.columns
        assert 'resource' in mapped_df.columns
        assert len(mappings) == 0  # No mappings needed
    
    def test_map_column_variations(self):
        """Test mapping of column name variations"""
        df = pd.DataFrame({
            'user_id': ['user1'],
            'datetime': ['2024-01-15 10:00:00'],
            'event_type': ['login'],
            'target': ['/system']
        })
        
        mapped_df, mappings = _map_columns(df)
        
        assert 'username' in mapped_df.columns
        assert 'timestamp' in mapped_df.columns
        assert 'action' in mapped_df.columns
        assert 'resource' in mapped_df.columns
        assert mappings['user_id'] == 'username'
        assert mappings['datetime'] == 'timestamp'
        assert mappings['event_type'] == 'action'
        assert mappings['target'] == 'resource'
    
    def test_map_case_insensitive(self):
        """Test case-insensitive column mapping"""
        df = pd.DataFrame({
            'USERNAME': ['user1'],
            'TimeStamp': ['2024-01-15 10:00:00'],
            'ACTION': ['login'],
            'Resource': ['/system']
        })
        
        mapped_df, mappings = _map_columns(df)
        
        assert 'username' in mapped_df.columns
        assert 'timestamp' in mapped_df.columns
        assert 'action' in mapped_df.columns
        assert 'resource' in mapped_df.columns


class TestRequiredColumns:
    """Test required column validation"""
    
    def test_all_columns_present(self):
        """Test validation passes when all required columns present"""
        df = pd.DataFrame({
            'username': ['user1'],
            'timestamp': ['2024-01-15 10:00:00'],
            'action': ['login'],
            'resource': ['/system']
        })
        
        messages = _validate_required_columns(df)
        
        assert len(messages) == 0
    
    def test_missing_single_column(self):
        """Test validation fails when one column is missing"""
        df = pd.DataFrame({
            'username': ['user1'],
            'timestamp': ['2024-01-15 10:00:00'],
            'action': ['login']
            # Missing 'resource'
        })
        
        messages = _validate_required_columns(df)
        
        assert len(messages) == 1
        assert messages[0]['level'] == 'error'
        assert 'resource' in messages[0]['message']
    
    def test_missing_multiple_columns(self):
        """Test validation fails when multiple columns are missing"""
        df = pd.DataFrame({
            'username': ['user1'],
            'timestamp': ['2024-01-15 10:00:00']
            # Missing 'action' and 'resource'
        })
        
        messages = _validate_required_columns(df)
        
        assert len(messages) == 2
        assert all(msg['level'] == 'error' for msg in messages)


class TestTimestampValidation:
    """Test timestamp validation and parsing"""
    
    def test_valid_timestamps(self):
        """Test that valid timestamps are parsed correctly"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-16 14:30:00'],
            'action': ['login', 'logout'],
            'resource': ['/system', '/system']
        })
        
        valid_df, invalid_df, messages = _validate_timestamps(df)
        
        assert len(valid_df) == 2
        assert len(invalid_df) == 0
        assert len(messages) == 0
        assert pd.api.types.is_datetime64_any_dtype(valid_df['timestamp'])
    
    def test_invalid_timestamp_format(self):
        """Test that invalid timestamp formats are rejected"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': ['2024-01-15 10:00:00', 'invalid-date'],
            'action': ['login', 'logout'],
            'resource': ['/system', '/system']
        })
        
        valid_df, invalid_df, messages = _validate_timestamps(df)
        
        assert len(valid_df) == 1
        assert len(invalid_df) == 1
        assert len(messages) == 1
        assert messages[0]['level'] == 'warning'
        assert 'invalid timestamps' in messages[0]['message'].lower()
    
    def test_missing_timestamps(self):
        """Test that missing timestamps are rejected"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': ['2024-01-15 10:00:00', None],
            'action': ['login', 'logout'],
            'resource': ['/system', '/system']
        })
        
        valid_df, invalid_df, messages = _validate_timestamps(df)
        
        assert len(valid_df) == 1
        assert len(invalid_df) == 1


class TestNonEmptyFields:
    """Test non-empty field validation"""
    
    def test_all_fields_valid(self):
        """Test that records with all non-empty fields pass"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': [datetime(2024, 1, 15, 10, 0), datetime(2024, 1, 16, 14, 0)],
            'action': ['login', 'logout'],
            'resource': ['/system', '/app']
        })
        
        valid_df, invalid_df, messages = _validate_non_empty_fields(df)
        
        assert len(valid_df) == 2
        assert len(invalid_df) == 0
        assert len(messages) == 0
    
    def test_empty_username(self):
        """Test that empty usernames are rejected"""
        df = pd.DataFrame({
            'username': ['user1', ''],
            'timestamp': [datetime(2024, 1, 15, 10, 0), datetime(2024, 1, 16, 14, 0)],
            'action': ['login', 'logout'],
            'resource': ['/system', '/app']
        })
        
        valid_df, invalid_df, messages = _validate_non_empty_fields(df)
        
        assert len(valid_df) == 1
        assert len(invalid_df) == 1
        assert any('username' in msg['message'].lower() for msg in messages)
    
    def test_empty_action(self):
        """Test that empty actions are rejected"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': [datetime(2024, 1, 15, 10, 0), datetime(2024, 1, 16, 14, 0)],
            'action': ['login', ''],
            'resource': ['/system', '/app']
        })
        
        valid_df, invalid_df, messages = _validate_non_empty_fields(df)
        
        assert len(valid_df) == 1
        assert len(invalid_df) == 1
        assert any('action' in msg['message'].lower() for msg in messages)
    
    def test_whitespace_only_fields(self):
        """Test that whitespace-only fields are treated as empty"""
        df = pd.DataFrame({
            'username': ['user1', '   '],
            'timestamp': [datetime(2024, 1, 15, 10, 0), datetime(2024, 1, 16, 14, 0)],
            'action': ['login', 'logout'],
            'resource': ['/system', '/app']
        })
        
        valid_df, invalid_df, messages = _validate_non_empty_fields(df)
        
        assert len(valid_df) == 1
        assert len(invalid_df) == 1


class TestFullValidation:
    """Test end-to-end validation workflow"""
    
    def test_validate_clean_data(self):
        """Test validation of completely clean data"""
        df = pd.DataFrame({
            'username': ['user1', 'user2', 'user3'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-15 11:00:00', '2024-01-15 12:00:00'],
            'action': ['login', 'file_access', 'logout'],
            'resource': ['/system', '/docs/file.pdf', '/system']
        })
        
        result = validate_audit_log(df)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 3
        assert len(result['invalid_records']) == 0
        assert result['statistics']['valid_records'] == 3
        assert result['statistics']['invalid_records'] == 0
    
    def test_validate_empty_dataframe(self):
        """Test validation of empty DataFrame"""
        df = pd.DataFrame()
        
        result = validate_audit_log(df)
        
        assert result['valid'] is False
        assert len(result['valid_records']) == 0
        assert any('empty' in msg['message'].lower() for msg in result['messages'])
    
    def test_validate_missing_columns(self):
        """Test validation when required columns are missing"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-15 11:00:00']
            # Missing 'action' and 'resource'
        })
        
        result = validate_audit_log(df)
        
        assert result['valid'] is False
        assert len(result['valid_records']) == 0
        assert result['statistics']['valid_records'] == 0
        assert any(msg['level'] == 'error' for msg in result['messages'])
    
    def test_validate_mixed_valid_invalid(self):
        """Test validation with mixed valid and invalid records"""
        df = pd.DataFrame({
            'username': ['user1', '', 'user3', 'user4'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-15 11:00:00', 'invalid', '2024-01-15 13:00:00'],
            'action': ['login', 'logout', 'file_access', 'download'],
            'resource': ['/system', '/system', '/docs/file.pdf', '']
        })
        
        result = validate_audit_log(df)
        
        assert result['valid'] is True  # At least one valid record
        assert len(result['valid_records']) == 1  # Only user1 is fully valid
        assert len(result['invalid_records']) == 3
        assert result['statistics']['valid_records'] == 1
        assert result['statistics']['invalid_records'] == 3
    
    def test_validate_with_column_mapping(self):
        """Test validation works with column name variations"""
        df = pd.DataFrame({
            'user_id': ['user1', 'user2'],
            'datetime': ['2024-01-15 10:00:00', '2024-01-15 11:00:00'],
            'event_type': ['login', 'logout'],
            'target': ['/system', '/app']
        })
        
        result = validate_audit_log(df)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 2
        assert 'user_id' in result['statistics']['columns_mapped']
        assert result['statistics']['columns_mapped']['user_id'] == 'username'
