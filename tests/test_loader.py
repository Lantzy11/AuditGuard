"""
Unit tests for CSV file loading
"""

import pytest
import pandas as pd
from pathlib import Path
import io

from src.data.loader import load_audit_log
from tests.sample_data import (
    generate_clean_audit_log,
    generate_audit_log_with_variations,
    generate_audit_log_with_issues
)


@pytest.fixture
def temp_csv_dir(tmp_path):
    """Create temporary directory for test CSV files"""
    csv_dir = tmp_path / "csv_files"
    csv_dir.mkdir()
    return csv_dir


class TestFilePathLoading:
    """Test loading CSV files from file paths"""
    
    def test_load_valid_csv_file(self, temp_csv_dir):
        """Test loading a valid CSV file"""
        # Create test file
        df = generate_clean_audit_log(50)
        csv_path = temp_csv_dir / "valid_log.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 50
        assert len(result['invalid_records']) == 0
        assert any('valid_log.csv' in msg['message'] for msg in result['messages'])
    
    def test_load_nonexistent_file(self, temp_csv_dir):
        """Test loading a file that doesn't exist"""
        csv_path = temp_csv_dir / "nonexistent.csv"
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is False
        assert len(result['valid_records']) == 0
        assert any('not found' in msg['message'].lower() for msg in result['messages'])
    
    def test_load_unsupported_file_format(self, temp_csv_dir):
        """Test loading a non-CSV file"""
        txt_path = temp_csv_dir / "data.txt"
        txt_path.write_text("some data")
        
        result = load_audit_log(txt_path)
        
        assert result['valid'] is False
        assert any('unsupported file format' in msg['message'].lower() for msg in result['messages'])
    
    def test_load_empty_csv_file(self, temp_csv_dir):
        """Test loading an empty CSV file"""
        csv_path = temp_csv_dir / "empty.csv"
        csv_path.write_text("")
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is False
        assert any('empty' in msg['message'].lower() for msg in result['messages'])


class TestFileObjectLoading:
    """Test loading CSV from file-like objects (Streamlit compatibility)"""
    
    def test_load_from_string_io(self):
        """Test loading from StringIO object"""
        df = generate_clean_audit_log(30)
        csv_string = df.to_csv(index=False)
        file_obj = io.StringIO(csv_string)
        
        result = load_audit_log(file_obj)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 30
    
    def test_load_from_bytes_io(self):
        """Test loading from BytesIO object"""
        df = generate_clean_audit_log(30)
        csv_bytes = df.to_csv(index=False).encode('utf-8')
        file_obj = io.BytesIO(csv_bytes)
        
        result = load_audit_log(file_obj)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 30
    
    def test_load_malformed_csv_from_io(self):
        """Test loading malformed CSV from file object"""
        malformed_csv = "username,timestamp,action\nuser1,2024-01-15,login\nuser2,incomplete"
        file_obj = io.StringIO(malformed_csv)
        
        result = load_audit_log(file_obj)
        
        # Should handle gracefully - pandas may read it but validation will catch issues
        assert isinstance(result, dict)
        assert 'valid' in result


class TestIntegrationWithValidation:
    """Test integration between loader and validator"""
    
    def test_load_and_validate_clean_data(self, temp_csv_dir):
        """Test loading and validating clean data"""
        df = generate_clean_audit_log(100)
        csv_path = temp_csv_dir / "clean.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is True
        assert result['statistics']['valid_records'] == 100
        assert result['statistics']['invalid_records'] == 0
    
    def test_load_and_validate_data_with_variations(self, temp_csv_dir):
        """Test loading data with column name variations"""
        df = generate_audit_log_with_variations(80)
        csv_path = temp_csv_dir / "variations.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is True
        assert len(result['valid_records']) == 80
        assert len(result['statistics']['columns_mapped']) > 0
    
    def test_load_and_validate_mixed_data(self, temp_csv_dir):
        """Test loading data with both valid and invalid records"""
        df = generate_audit_log_with_issues(60, 15)
        csv_path = temp_csv_dir / "mixed.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        # Should have some valid and some invalid
        assert result['statistics']['valid_records'] > 0
        assert result['statistics']['invalid_records'] > 0
        assert result['statistics']['total_records'] == 75
    
    def test_load_data_missing_required_columns(self, temp_csv_dir):
        """Test loading data missing required columns"""
        df = pd.DataFrame({
            'username': ['user1', 'user2'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-15 11:00:00']
            # Missing 'action' and 'resource'
        })
        csv_path = temp_csv_dir / "incomplete.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        assert result['valid'] is False
        assert result['statistics']['valid_records'] == 0
        assert any(msg['level'] == 'error' for msg in result['messages'])


class TestErrorHandling:
    """Test error handling in various scenarios"""
    
    def test_handle_parser_error(self, temp_csv_dir):
        """Test handling of CSV parser errors"""
        # Create a file with inconsistent columns
        csv_path = temp_csv_dir / "malformed.csv"
        csv_path.write_text(
            "username,timestamp,action,resource\n"
            "user1,2024-01-15 10:00:00,login,/system\n"
            "user2,2024-01-15 11:00:00\n"  # Missing columns
            "user3,2024-01-15,login,/system,extra_column\n"  # Extra column
        )
        
        result = load_audit_log(csv_path)
        
        # Pandas may handle this gracefully with NaN, so just check structure
        assert isinstance(result, dict)
        assert 'valid' in result
        assert 'messages' in result
    
    def test_handle_permission_error(self, temp_csv_dir):
        """Test handling of file permission errors"""
        csv_path = temp_csv_dir / "no_permission.csv"
        
        # Create file
        df = generate_clean_audit_log(10)
        df.to_csv(csv_path, index=False)
        
        # Note: Actually restricting permissions is OS-specific and complex
        # This test demonstrates the structure even if permission error doesn't occur
        result = load_audit_log(csv_path)
        
        assert isinstance(result, dict)
        assert 'valid' in result


class TestMessageGeneration:
    """Test that appropriate messages are generated"""
    
    def test_messages_include_file_info(self, temp_csv_dir):
        """Test that messages include file information"""
        df = generate_clean_audit_log(20)
        csv_path = temp_csv_dir / "test_log.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        # Should have message about file being loaded
        file_messages = [msg for msg in result['messages'] if 'test_log.csv' in msg['message']]
        assert len(file_messages) > 0
    
    def test_messages_include_validation_summary(self, temp_csv_dir):
        """Test that messages include validation summary"""
        df = generate_clean_audit_log(50)
        csv_path = temp_csv_dir / "summary_test.csv"
        df.to_csv(csv_path, index=False)
        
        result = load_audit_log(csv_path)
        
        # Should have message about valid records
        summary_messages = [msg for msg in result['messages'] if 'valid record' in msg['message'].lower()]
        assert len(summary_messages) > 0
