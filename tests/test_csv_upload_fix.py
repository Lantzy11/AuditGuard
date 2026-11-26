"""
Test CSV upload and validation fix

Verifies that the columns_mapped dictionary is properly converted to a count
for display purposes.
"""

import pytest
import pandas as pd
from src.data import load_audit_log, validate_audit_log
import io


class TestCSVUploadValidation:
    """Test CSV upload and validation handling"""
    
    def test_validation_result_structure(self):
        """Validation result has correct structure"""
        # Sample valid data
        csv_data = """username,timestamp,action,resource
admin,2024-01-01 09:00:00,file_access,/data/report.pdf
analyst,2024-01-01 10:00:00,file_download,/data/data.csv"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        # Check structure
        assert 'valid' in result
        assert 'valid_records' in result
        assert 'invalid_records' in result
        assert 'messages' in result
        assert 'statistics' in result
        
        # Check statistics structure
        stats = result['statistics']
        assert 'total_records' in stats
        assert 'valid_records' in stats
        assert 'invalid_records' in stats
        assert 'columns_mapped' in stats
        
        # Verify columns_mapped is a dict
        assert isinstance(stats['columns_mapped'], dict)
    
    def test_columns_mapped_is_dict(self):
        """columns_mapped in statistics is a dictionary"""
        csv_data = """username,timestamp,action,resource
user1,2024-01-01 09:00:00,login,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        columns_mapped = result['statistics']['columns_mapped']
        assert isinstance(columns_mapped, dict), "columns_mapped should be a dictionary"
    
    def test_columns_mapped_with_no_mapping(self):
        """columns_mapped is empty dict when no columns need mapping"""
        csv_data = """username,timestamp,action,resource
user1,2024-01-01 09:00:00,login,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        columns_mapped = result['statistics']['columns_mapped']
        assert columns_mapped == {}, "No mapping should result in empty dict"
        assert len(columns_mapped) == 0, "Count should be 0"
    
    def test_columns_mapped_with_mapping(self):
        """columns_mapped contains mappings when columns are renamed"""
        # Use 'user' instead of 'username' to trigger mapping
        csv_data = """user,timestamp,action,resource
user1,2024-01-01 09:00:00,login,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        columns_mapped = result['statistics']['columns_mapped']
        assert isinstance(columns_mapped, dict)
        assert 'user' in columns_mapped, "Should map 'user' column"
        assert columns_mapped['user'] == 'username', "Should map to 'username'"
        assert len(columns_mapped) == 1, "Should have 1 mapping"
    
    def test_columns_mapped_multiple_mappings(self):
        """columns_mapped handles multiple column mappings"""
        # Use variations that trigger mapping
        csv_data = """user,time,event,target
user1,2024-01-01 09:00:00,login,/app
user2,2024-01-01 10:00:00,logout,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        columns_mapped = result['statistics']['columns_mapped']
        assert isinstance(columns_mapped, dict)
        assert len(columns_mapped) == 4, "Should map all 4 columns"
        assert columns_mapped.get('user') == 'username'
        assert columns_mapped.get('time') == 'timestamp'
        assert columns_mapped.get('event') == 'action'
        assert columns_mapped.get('target') == 'resource'
    
    def test_load_audit_log_returns_dict(self):
        """load_audit_log returns columns_mapped as dict"""
        csv_data = """user,timestamp,action,resource
user1,2024-01-01 09:00:00,login,/app"""
        
        string_io = io.StringIO(csv_data)
        result = load_audit_log(string_io)
        
        columns_mapped = result['statistics']['columns_mapped']
        assert isinstance(columns_mapped, dict)
        assert len(columns_mapped) == 1
    
    def test_metric_display_value_conversion(self):
        """Verify that len() can be applied to columns_mapped for display"""
        csv_data = """user,time,event,target
user1,2024-01-01 09:00:00,login,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        # This is what the UI should do
        columns_mapped = result['statistics'].get('columns_mapped', {})
        display_value = len(columns_mapped)
        
        assert isinstance(display_value, int), "Display value should be an integer"
        assert display_value == 4, "Should count 4 mapped columns"
    
    def test_empty_columns_mapped_default(self):
        """get() with empty dict default works correctly"""
        csv_data = """username,timestamp,action,resource
user1,2024-01-01 09:00:00,login,/app"""
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        # Simulate UI code
        stats = result['statistics']
        columns_mapped = stats.get('columns_mapped', {})
        
        assert isinstance(columns_mapped, dict)
        assert len(columns_mapped) >= 0, "Length should be non-negative"
    
    def test_large_dataset_validation(self):
        """Validation handles larger dataset correctly"""
        # Create 155 records like the actual file
        rows = []
        for i in range(155):
            rows.append(f"user{i},2024-01-01 {i%24:02d}:00:00,file_access,/data/file{i}.txt")
        
        csv_data = "user,timestamp,action,resource\n" + "\n".join(rows)
        
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        assert result['valid'] is True
        assert result['statistics']['total_records'] == 155
        assert result['statistics']['valid_records'] == 155
        assert result['statistics']['invalid_records'] == 0
        
        columns_mapped = result['statistics']['columns_mapped']
        assert isinstance(columns_mapped, dict)
        assert len(columns_mapped) == 1  # Only 'user' mapped
        
        # Verify UI display value works
        display_count = len(columns_mapped)
        assert display_count == 1


class TestDetectionWorkflow:
    """Test the complete upload -> validate -> detect workflow"""
    
    def test_full_workflow_with_validation(self):
        """Complete workflow from upload to detection"""
        from src.detection import run_detection
        from src.detection.config import get_config
        
        # Create data that will trigger detection rules
        csv_data = """username,timestamp,action,resource
user1,2024-01-01 02:00:00,file_access,/data/report.pdf
user1,2024-01-01 02:01:00,file_access,/data/data.csv
user1,2024-01-01 02:02:00,file_download,/data/secret.txt
user2,2024-01-01 09:00:00,file_access,/data/normal.pdf"""
        
        # Step 1: Validate
        df = pd.read_csv(io.StringIO(csv_data))
        result = validate_audit_log(df)
        
        assert result['valid'] is True
        assert result['statistics']['valid_records'] == 4
        
        # Step 2: Check columns_mapped can be displayed
        columns_mapped = result['statistics'].get('columns_mapped', {})
        display_count = len(columns_mapped)
        assert isinstance(display_count, int)
        
        # Step 3: Run detection
        valid_data = result['valid_records']
        config = get_config()
        alerts = run_detection(valid_data, config)
        
        # Should generate at least one alert (unusual hours)
        assert len(alerts) > 0
        assert all('alert_id' in alert for alert in alerts)
