# AuditGuard Quick Start Guide

## Launch the Application

```bash
python run_app.py
```

Or directly:
```bash
streamlit run app/main.py
```

The application will open in your default browser at: `http://localhost:8501`

---

## Demo Accounts

### Administrator (Full Access)
```
Username: admin
Password: admin123
```

### Security Analyst
```
Username: analyst
Password: analyst123
```

### Viewer (Read-Only)
```
Username: viewer
Password: viewer123
```

---

## Getting Started

### 1. Login
- Open `http://localhost:8501`
- Select a demo account from the list
- Enter username and password
- Click "Login"

### 2. Upload Audit Logs
- Click "📂 Audit Log Explorer" in sidebar
- Click "Choose a CSV file"
- Upload a CSV file with columns: `username`, `timestamp`, `action`, `resource`
- Review validation results

**Sample File Location**: `data/sample_logs/audit_log_detection_scenarios.csv`

### 3. Run Detection
- After successful upload, scroll to "Run Threat Detection" section
- Click "▶️ Run Detection"
- Wait for detection to complete
- Review summary of generated alerts

### 4. View Dashboard
- Click "📊 Dashboard" in sidebar
- Review metrics and visualizations
- Check recent alerts table

### 5. Investigate Alerts
- Click "🚨 Alert Management" in sidebar
- Use search and filters to find alerts
- Select an alert to view details
- Update status if you have permission

### 6. Export Reports (Admin/Analyst only)
- Click "📄 Reports & Export" in sidebar
- Choose export type (Alerts, Audit Log, Summary)
- Configure export options
- Click export button
- Files saved to `output/` directory

---

## CSV Format Requirements

Your audit log CSV must have these columns (case-insensitive):

**Required Columns**:
- `username` (or `user`, `user_name`)
- `timestamp` (or `time`, `datetime`)
- `action` (or `event`, `event_type`)
- `resource` (or `file`, `object`, `target`)

**Timestamp Format**: `YYYY-MM-DD HH:MM:SS`

**Example**:
```csv
username,timestamp,action,resource
jdoe,2024-01-15 10:30:00,file_access,/database/hr_records
asmith,2024-01-15 10:31:00,file_download,/reports/financial_data.xlsx
```

---

## Common Tasks

### Configure Detection Rules (Admin only)
1. Navigate to "⚙️ Detection Configuration"
2. Select rule tab (Unusual Hours, Bulk Access, etc.)
3. Enable/disable rule
4. Adjust thresholds and parameters
5. Click "💾 Save Configuration"
6. Re-run detection to apply changes

### Add New User (Admin only)
1. Navigate to "👥 User Management"
2. Click "➕ Add User" tab
3. Fill in username, password, full name, email
4. Select role
5. Click "Add User"

### Update Alert Status
1. Navigate to "🚨 Alert Management"
2. Select an alert from the list
3. Click "View Details"
4. Scroll to "Update Alert Status" section
5. Select new status
6. Enter reviewer name (defaults to your username)
7. Click "Update Status"

### Search Alerts
1. Navigate to "🚨 Alert Management"
2. Expand "🔍 Search and Filter"
3. Enter search term (searches all fields)
4. Use dropdown filters for specific criteria
5. Apply filters

---

## Troubleshooting

### "No alerts found"
- Upload audit logs first
- Run detection engine
- Check that detection rules are enabled in Configuration

### "No audit data loaded"
- Navigate to Audit Log Explorer
- Upload a CSV file
- Ensure CSV has required columns
- Check validation messages for errors

### "Permission denied"
- Check your role (shown in sidebar)
- Some features require Admin or Analyst role
- Viewer role is read-only

### "Files not found in output/"
- Ensure you have permission to export
- Check that output directory exists (created automatically)
- Look for timestamped files (e.g., `alerts_export_20241124_153045.csv`)

---

## Tips

1. **Start with Sample Data**: Use the provided sample files in `data/sample_logs/`

2. **Configure Before Detection**: Set up detection rules before running detection for the first time

3. **Filter for Efficiency**: Use filters in Alert Management to focus on specific types of alerts

4. **Export Regularly**: Export reports for documentation and offline analysis

5. **Test with Different Roles**: Try logging in with different accounts to see permission differences

---

## Keyboard Shortcuts (Streamlit)

- `Ctrl + R` / `Cmd + R`: Refresh application
- `Ctrl + K`: Clear cache
- `Ctrl + C` (in terminal): Stop application

---

## Need Help?

- 📖 See `docs/PHASE4_COMPLETE.md` for detailed documentation
- 🔍 Check `docs/` directory for phase-specific guides
- ⚠️ Remember: This is a prototype authentication system for demonstration only

---

## Security Reminder

⚠️ **This is NOT a production-ready system**

- Passwords stored in plain text
- No encryption
- No persistent storage
- For demonstration and testing only
- Do not use with real sensitive data

For production deployment, implement:
- Secure password hashing
- Database backend
- HTTPS
- Enterprise authentication
- Audit logging
- Access controls

---

**Version**: 1.0.0  
**Last Updated**: November 24, 2024
