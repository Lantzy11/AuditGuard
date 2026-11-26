"""
CSV file loading and import functionality
"""

import pandas as pd
from pathlib import Path
from typing import Dict, Any, Union
import io

from .validator import validate_audit_log


SUPPORTED_EXTENSIONS = ['.csv']


def load_audit_log(file_input: Union[str, Path, io.BytesIO, io.StringIO]) -> Dict[str, Any]:
    """
    Load and validate audit log from CSV file.
    
    Args:
        file_input: File path (string or Path) or file-like object (for Streamlit uploads)
        
    Returns:
        Dictionary containing:
        - valid: bool indicating success
        - valid_records: DataFrame with validated records
        - invalid_records: DataFrame with rejected records
        - messages: List of validation messages
        - statistics: Validation statistics
    """
    messages = []
    
    try:
        # Handle file path vs file-like object
        if isinstance(file_input, (str, Path)):
            file_path = Path(file_input)
            
            # Check if file exists
            if not file_path.exists():
                return {
                    'valid': False,
                    'valid_records': pd.DataFrame(),
                    'invalid_records': pd.DataFrame(),
                    'messages': [{'level': 'error', 'message': f"File not found: {file_path}"}],
                    'statistics': {
                        'total_records': 0,
                        'valid_records': 0,
                        'invalid_records': 0,
                        'columns_mapped': {}
                    }
                }
            
            # Check file extension
            if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                return {
                    'valid': False,
                    'valid_records': pd.DataFrame(),
                    'invalid_records': pd.DataFrame(),
                    'messages': [{'level': 'error', 'message': f"Unsupported file format: {file_path.suffix}. Only CSV files are supported."}],
                    'statistics': {
                        'total_records': 0,
                        'valid_records': 0,
                        'invalid_records': 0,
                        'columns_mapped': {}
                    }
                }
            
            # Read CSV file
            df = pd.read_csv(file_path)
            messages.append({
                'level': 'info',
                'message': f"Loaded file: {file_path.name}"
            })
        
        else:
            # File-like object (from Streamlit upload)
            df = pd.read_csv(file_input)
            messages.append({
                'level': 'info',
                'message': "Loaded uploaded file"
            })
        
        # Validate the loaded data
        validation_result = validate_audit_log(df)
        
        # Prepend file loading messages
        validation_result['messages'] = messages + validation_result['messages']
        
        return validation_result
    
    except pd.errors.EmptyDataError:
        return {
            'valid': False,
            'valid_records': pd.DataFrame(),
            'invalid_records': pd.DataFrame(),
            'messages': [{'level': 'error', 'message': 'CSV file is empty or malformed'}],
            'statistics': {
                'total_records': 0,
                'valid_records': 0,
                'invalid_records': 0,
                'columns_mapped': {}
            }
        }
    
    except pd.errors.ParserError as e:
        return {
            'valid': False,
            'valid_records': pd.DataFrame(),
            'invalid_records': pd.DataFrame(),
            'messages': [{'level': 'error', 'message': f'CSV parsing error: {str(e)}'}],
            'statistics': {
                'total_records': 0,
                'valid_records': 0,
                'invalid_records': 0,
                'columns_mapped': {}
            }
        }
    
    except Exception as e:
        return {
            'valid': False,
            'valid_records': pd.DataFrame(),
            'invalid_records': pd.DataFrame(),
            'messages': [{'level': 'error', 'message': f'Error loading file: {str(e)}'}],
            'statistics': {
                'total_records': 0,
                'valid_records': 0,
                'invalid_records': 0,
                'columns_mapped': {}
            }
        }
