"""
Launch script for AuditGuard application

This script launches the Streamlit dashboard.
"""

import sys
import subprocess
from pathlib import Path


def main():
    """Launch Streamlit application"""
    
    # Get application path
    app_path = Path(__file__).parent / "app" / "main.py"
    
    if not app_path.exists():
        print(f"Error: Application file not found at {app_path}")
        sys.exit(1)
    
    print("=" * 70)
    print("🛡️ AuditGuard - Insider Threat Detection System")
    print("=" * 70)
    print()
    print("Starting Streamlit application...")
    print()
    print("Demo Accounts:")
    print("  Administrator: admin / admin123")
    print("  Security Analyst: analyst / analyst123")
    print("  Viewer: viewer / viewer123")
    print()
    print("=" * 70)
    print()
    
    # Launch Streamlit
    try:
        subprocess.run([
            "streamlit", "run",
            str(app_path),
            "--server.port=8501",
            "--server.headless=true",
            "--browser.gatherUsageStats=false"
        ])
    except KeyboardInterrupt:
        print("\n\nShutting down AuditGuard...")
    except Exception as e:
        print(f"\nError launching application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
