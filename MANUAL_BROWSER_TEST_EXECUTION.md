# Manual Browser Test Execution Log

**Test Date:** 2024
**Application URL:** http://localhost:8501
**Browser:** Chrome/Edge (Windows)
**Tester:** Manual Verification Process

---

## Test Environment Verification

✅ **Application Status:**
- Streamlit server running (PID: 21084)
- URL accessible: http://localhost:8501
- HTTP 200 OK response confirmed

✅ **Sample Data Available:**
- File: `data/sample_logs/audit_log_detection_scenarios.csv`
- Located and ready for upload

---

## Test Execution - Administrator Role

**Account:** admin / admin123

### Login and Logout
- [ ] Navigate to http://localhost:8501
- [ ] Enter username: admin
- [ ] Enter password: admin123
- [ ] Click Login button
- [ ] Verify successful login
- [ ] Verify redirect to Dashboard
- [ ] Click Logout button
- [ ] Verify redirect to login page
- [ ] **Status:** 

### Module Access Verification
- [ ] Login as admin
- [ ] Verify sidebar shows all navigation items:
  - [ ] Dashboard
  - [ ] Alert Management
  - [ ] Audit Log Explorer
  - [ ] Detection Configuration
  - [ ] User Management
  - [ ] Reports & Export
- [ ] Navigate to each module and verify no errors
- [ ] **Status:**

### Add User
- [ ] Navigate to User Management
- [ ] Click "Add User" tab
- [ ] Enter username: testuser
- [ ] Enter password: test123
- [ ] Select role: Analyst
- [ ] Enter full name: Test User
- [ ] Enter email: test@test.com
- [ ] Click "Add User" button
- [ ] Verify success message
- [ ] Verify user appears in user list with Status: ✅ Active
- [ ] **Status:**

### Change User Role
- [ ] Navigate to User Management → User List tab
- [ ] Select testuser from dropdown
- [ ] Change role to: Viewer
- [ ] Click "Update Role" button
- [ ] Verify success message
- [ ] Verify role updated in user list
- [ ] **Status:**

### Deactivate User
- [ ] Select testuser from dropdown
- [ ] Scroll to "Account Status" section
- [ ] Verify status shows "active"
- [ ] Click "Deactivate Account" button
- [ ] Verify success message
- [ ] Verify status changes to: ❌ Inactive
- [ ] **Status:**

### Reactivate User
- [ ] Select testuser (should show as inactive)
- [ ] Click "Activate Account" button
- [ ] Verify success message
- [ ] Verify status changes to: ✅ Active
- [ ] **Status:**

### Attempt to Deactivate Last Administrator
- [ ] Ensure only one active administrator exists
- [ ] Select admin from dropdown
- [ ] Click "Deactivate Account" button
- [ ] Verify error message: "Cannot deactivate the last active administrator"
- [ ] Verify admin remains active
- [ ] **Status:**

### Modify Detection Configuration
- [ ] Navigate to Detection Configuration
- [ ] Go to "Unusual Hours" tab
- [ ] Change start hour from 22 to 23 using slider
- [ ] Verify slider updates
- [ ] Click "Save Configuration" button
- [ ] Verify success message
- [ ] **Status:**

### Export Reports
- [ ] Navigate to Reports & Export
- [ ] Select "Alert Export" option
- [ ] Check "Include Events" checkbox
- [ ] Click "Export Alerts to CSV" button
- [ ] Verify file downloads
- [ ] **Status:**

**Administrator Test Results:**
- Total Tests: 8
- Passed: 
- Failed:
- Not Performed:

---

## Test Execution - Security Analyst Role

**Account:** analyst / analyst123

### Login and Logout
- [ ] Logout if currently logged in
- [ ] Navigate to http://localhost:8501
- [ ] Enter username: analyst
- [ ] Enter password: analyst123
- [ ] Click Login button
- [ ] Verify successful login
- [ ] Click Logout button
- [ ] Verify redirect to login page
- [ ] **Status:**

### Upload CSV File
- [ ] Login as analyst
- [ ] Navigate to Audit Log Explorer
- [ ] Click "Browse files" in file uploader
- [ ] Select: `data/sample_logs/audit_log_detection_scenarios.csv`
- [ ] Wait for upload and validation
- [ ] **Status:**

### Inspect Validation Results
- [ ] Verify "Validation Results" section appears
- [ ] Check "Valid Records" count is > 0
- [ ] Check "Invalid Records" count is shown
- [ ] Check "Columns Mapped" count is shown
- [ ] Expand "Preview Valid Records" if available
- [ ] Verify data table displays
- [ ] Check for "Invalid Records" expander if any exist
- [ ] **Status:**

### Run Detection
- [ ] Scroll to "Run Threat Detection" section
- [ ] Verify enabled rules are listed
- [ ] Click "Run Detection" button
- [ ] Wait for detection to complete
- [ ] Verify "Detection complete!" message with alert count
- [ ] Verify detection summary shows counts by severity
- [ ] **Status:**

### Verify Alerts in Dashboard
- [ ] Navigate to Dashboard
- [ ] Verify metrics display (not "No alerts" message)
- [ ] Check "Total Alerts" metric matches detection count
- [ ] Check "High/Medium/Low Severity" metrics
- [ ] Verify charts display (not empty)
- [ ] Check "Recent Alerts" table shows alerts
- [ ] **Status:**

### Verify Alerts in Alert Management
- [ ] Navigate to Alert Management
- [ ] Verify alert list displays
- [ ] Check alert count matches dashboard
- [ ] Verify table shows: ID, Time, User, Rule, Severity, Status, Events
- [ ] **Status:**

### Search Alerts
- [ ] In "Search and Filter" section
- [ ] Enter search term in "Search" field (e.g., username from alerts)
- [ ] Verify filtered results display
- [ ] Clear search
- [ ] Verify full list returns
- [ ] **Status:**

### Filter Alerts
- [ ] Select severity: "high" from Severity dropdown
- [ ] Verify only high-severity alerts shown
- [ ] Select status: "new" from Status dropdown
- [ ] Verify only new alerts shown
- [ ] Reset filters to "All"
- [ ] **Status:**

### Inspect Alert Details
- [ ] Select an alert from dropdown at bottom
- [ ] Click "View Details" button
- [ ] Verify redirect to alert detail page
- [ ] Verify alert ID, severity badge, status badge display
- [ ] Verify "Basic Information" section shows username, rule, severity, status
- [ ] Verify "Timestamps" section shows times
- [ ] Verify "Description" displays
- [ ] Verify "Supporting Events" table displays with events
- [ ] **Status:**

### Update Alert Status
- [ ] On alert detail page, scroll to "Update Alert Status"
- [ ] Change status to: "Under Review" from dropdown
- [ ] Verify "Reviewed By" field shows "analyst"
- [ ] Click "Update Status" button
- [ ] Verify success message
- [ ] Verify status badge updates to "Under Review"
- [ ] **Status:**

### Verify Reviewer Attribution
- [ ] Check "Reviewed By" field in Timestamps section
- [ ] Verify it shows: analyst
- [ ] **Status:**

### Export Alerts
- [ ] Click "Back to Alert List" button
- [ ] Navigate to Reports & Export
- [ ] Select export type
- [ ] Check "Include Events"
- [ ] Click export button
- [ ] Verify CSV file downloads
- [ ] Open CSV and verify content includes alert data
- [ ] **Status:**

### Attempt Administrator-Only Functions

#### Attempt User Management Access
- [ ] Try to navigate to User Management
- [ ] **Expected:** Navigation item absent OR permission error shown
- [ ] **Status:**

#### Attempt Detection Configuration Access
- [ ] Try to navigate to Detection Configuration
- [ ] **Expected:** Navigation item absent OR permission error shown
- [ ] **Status:**

**Security Analyst Test Results:**
- Total Tests: 14
- Passed:
- Failed:
- Not Performed:

---

## Test Execution - Viewer Role

**Account:** viewer / viewer123

### Login and Logout
- [ ] Logout if currently logged in
- [ ] Navigate to http://localhost:8501
- [ ] Enter username: viewer
- [ ] Enter password: viewer123
- [ ] Click Login button
- [ ] Verify successful login
- [ ] Click Logout button
- [ ] Verify redirect to login page
- [ ] **Status:**

### View Dashboard
- [ ] Login as viewer
- [ ] Navigate to Dashboard
- [ ] Verify metrics and charts visible
- [ ] Verify no action buttons present
- [ ] **Status:**

### View Alerts
- [ ] Navigate to Alert Management
- [ ] Verify alert list visible
- [ ] Verify can open alert details
- [ ] **Status:**

### View Reports
- [ ] Navigate to Reports & Export
- [ ] Verify reports page visible
- [ ] **Status:**

### Attempt Prohibited Actions

#### Attempt Upload
- [ ] Try to access Audit Log Explorer
- [ ] **Expected:** Page not accessible OR upload controls absent
- [ ] **Status:**

#### Attempt Detection Execution
- [ ] If Audit Log Explorer accessible
- [ ] **Expected:** "Run Detection" button absent or disabled
- [ ] **Status:**

#### Attempt Status Update
- [ ] Navigate to Alert Management
- [ ] Open an alert detail
- [ ] Check for "Update Alert Status" section
- [ ] **Expected:** Section absent or controls disabled
- [ ] **Status:**

#### Attempt Configuration Changes
- [ ] Try to access Detection Configuration
- [ ] If accessible, verify all controls are disabled
- [ ] Verify no "Save" button present
- [ ] **Status:**

#### Attempt User Management
- [ ] Try to access User Management
- [ ] **Expected:** Navigation item absent OR permission error
- [ ] **Status:**

#### Attempt Export
- [ ] Navigate to Reports & Export
- [ ] Try to export alerts
- [ ] **Expected:** Export buttons absent or disabled
- [ ] **Status:**

**Viewer Test Results:**
- Total Tests: 10
- Passed:
- Failed:
- Not Performed:

---

## Session State Testing

### Upload and Navigate Test

**Prerequisites:** Logout, clear any existing session

- [ ] Login as analyst
- [ ] Navigate to Audit Log Explorer
- [ ] Upload: `data/sample_logs/audit_log_detection_scenarios.csv`
- [ ] Verify validation results display
- [ ] Note: Valid record count = ___
- [ ] Navigate to Dashboard
- [ ] Navigate back to Audit Log Explorer
- [ ] **Verify:** Uploaded data still present (validation results visible)
- [ ] **Status:**

### Detection Persistence Test

- [ ] On Audit Log Explorer with uploaded data
- [ ] Run Detection
- [ ] Note: Alert count = ___
- [ ] Navigate to Alert Management
- [ ] Verify alert count matches = ___
- [ ] Navigate to Dashboard
- [ ] Verify metrics reflect same alert count
- [ ] **Status:**

### Rerun Persistence Test

- [ ] On any page with data loaded
- [ ] Change a filter or trigger a Streamlit rerun (interact with any widget)
- [ ] Verify data remains loaded
- [ ] Navigate between pages
- [ ] Verify data persists
- [ ] **Status:**

### Logout Clears Session

- [ ] With data and alerts loaded
- [ ] Click Logout
- [ ] Verify redirect to login page
- [ ] Login again as analyst
- [ ] Navigate to Audit Log Explorer
- [ ] **Verify:** No previous data present (fresh session)
- [ ] Navigate to Dashboard
- [ ] **Verify:** No alerts shown (empty state)
- [ ] **Status:**

### Deactivated Account Login Test

**Prerequisites:** Admin must have deactivated testuser

- [ ] Logout
- [ ] Try to login with: testuser / test123
- [ ] **Expected:** Login fails (account inactive)
- [ ] **Status:**

**Session State Test Results:**
- Total Tests: 5
- Passed:
- Failed:
- Not Performed:

---

## Summary

**Total Manual Tests:** 37

| Test Category | Total | Passed | Failed | Not Performed |
|---------------|-------|--------|--------|---------------|
| Administrator | 8 | | | |
| Security Analyst | 14 | | | |
| Viewer | 10 | | | |
| Session State | 5 | | | |
| **TOTAL** | **37** | | | |

---

## Issues Found

**List any defects, errors, or unexpected behavior:**

1. 
2. 
3. 

**If none:** No issues found during manual testing.

---

## Browser Test Completion Status

**Date Completed:** ________________
**Completed By:** ________________
**Overall Result:** [ ] ALL PASS [ ] SOME FAIL [ ] NOT COMPLETED

**Notes:**
________________________________________________________________
________________________________________________________________
________________________________________________________________

---

## Automated vs Manual Testing Summary

**Automated Tests (Completed):**
- 193/193 tests passing
- 100% repeatability
- Covers: Authentication, permissions, integration, data processing

**Manual Browser Tests (Status):**
- **To Be Performed:** 37 manual interactive tests
- **Covers:** UI rendering, widget interaction, session state, role enforcement
- **Reason Required:** Streamlit's interactive nature requires human verification

