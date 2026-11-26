# AuditGuard

**Rule-Based Insider Threat Detection and Monitoring System Using Audit Logs**

🛡️ Professional enterprise-style security monitoring dashboard

---

## Project Status

**Current Phase: Phase 4 Complete ✅**

AuditGuard is a complete Python application with a professional Streamlit dashboard for identifying potentially suspicious authorized-user activities using configurable detection rules applied to audit log data.

**All Core Phases Complete**: Data Validation (Phase 1) ✓ | Detection Rules (Phase 2) ✓ | Alert Management (Phase 3) ✓ | Dashboard (Phase 4) ✅

**Test Status**: 193/193 tests passing (100%)

---

## Features Implemented

### Phase 1: Data Validation and Import ✅
- CSV file import with Pandas
- Field validation (username, timestamp, action, resource)
- Automatic column mapping (case-insensitive, variations)
- Timestamp parsing and validation
- Data cleaning and error handling
- Validation reporting with statistics
- **35 tests passing**

### Phase 2: Detection Rules ✅
- **Unusual Hours**: Activity outside business hours
- **Bulk Access**: High-volume file access detection
- **Atypical Downloads**: Excessive download detection
- **Policy Violations**: Restricted resource and prohibited action detection
- Configurable thresholds and time windows
- Rolling window analysis
- Deterministic alert IDs
- **61 tests passing**

### Phase 3: Alert Management ✅
- AlertManager with status tracking (New, Under Review, Resolved)
- Filtering by severity, rule, username, resource, status
- Full-text search across alerts and events
- Sorting by multiple criteria
- CSV export with full event preservation
- Idempotent operations with management field preservation
- **44 tests passing**

### Phase 4: Streamlit Dashboard ✅
- **Professional enterprise-style interface**
- Role-based authentication (Admin, Analyst, Viewer)
- **SHA-256 password hashing (prototype-grade)**
- **User account management with activation/deactivation**
- **Last administrator protection**
- Interactive dashboard with metrics and visualizations
- Complete alert management interface
- Audit log upload and validation
- Detection configuration UI
- User management interface
- Report generation and export
- **49 Phase 4 tests passing**
- **Full application ready for demonstration**

---

## Quick Start

### Launch the Dashboard

```bash
python run_app.py
```

Or use Streamlit directly:
```bash
streamlit run app/main.py
```

Access at: **http://localhost:8501**

### Demo Accounts

| Role | Username | Password | Access Level |
|------|----------|----------|-------------|
| **Administrator** | `admin` | `admin123` | Full access |
| **Security Analyst** | `analyst` | `analyst123` | Alert management |
| **Viewer** | `viewer` | `viewer123` | Read-only |

### First Steps

1. **Login** with a demo account
2. **Upload audit logs** (Audit Log Explorer)
3. **Run detection** to generate alerts
4. **View dashboard** for overview
5. **Investigate alerts** (Alert Management)
6. **Export reports** (Reports & Export)

📖 See [QUICKSTART.md](QUICKSTART.md) for detailed instructions

---

## Application Features

### 🔐 Authentication & Authorization
- Role-based access control
- Three permission levels
- Session management
- ⚠️ **Prototype only - not for production**

### 📊 Dashboard
- Real-time metrics and statistics
- Interactive charts (Plotly)
- Alerts by severity, status, rule
- Activity timeline
- Recent alerts table

### 🚨 Alert Management
- Searchable alert list
- Multi-criteria filtering
- Detailed alert views
- Status updates (New → Under Review → Resolved)
- Reviewer attribution
- Supporting events display

### 📂 Audit Log Explorer
- CSV file upload
- Real-time validation
- Data statistics
- Search and filter
- One-click detection execution

### ⚙️ Detection Configuration
- Configure all 4 detection rules
- Enable/disable rules
- Adjust thresholds and windows
- Restricted resources management
- Save/reset functionality

### 👥 User Management (Admin)
- Add/edit/delete users
- Role assignment
- Permission matrix

### 📄 Reports & Export
- Alert export to CSV
- Audit log export
- Summary reports
- Filtering options
- Event limits

---

## Project Structure

```
AuditGuard/
├── run_app.py                  # Launch script ✅
├── requirements.txt            # Dependencies ✅
├── README.md                   # This file
├── QUICKSTART.md               # Quick start guide ✅
│
├── app/                        # Phase 4: Dashboard ✅
│   ├── main.py                 # Application entry point
│   ├── components/             # UI components
│   │   └── sidebar.py          # Navigation
│   ├── pages/                  # Application pages
│   │   ├── login.py            # Authentication
│   │   ├── dashboard.py        # Main dashboard
│   │   ├── alert_management.py # Alert investigation
│   │   ├── audit_explorer.py   # Audit log upload
│   │   ├── detection_config.py # Rule configuration
│   │   ├── user_management.py  # User admin
│   │   └── reports.py          # Export reports
│   └── utils/                  # Utilities
│       ├── auth.py             # Authentication
│       ├── session.py          # Session management
│       └── styling.py          # CSS styling
│
├── src/                        # Core modules
│   ├── data/                   # Phase 1: Validation ✅
│   │   ├── validator.py        # CSV validation
│   │   └── loader.py           # Data import
│   │
│   ├── detection/              # Phase 2: Rules ✅
│   │   ├── rules.py            # Detection rules
│   │   ├── engine.py           # Detection engine
│   │   └── config.py           # Configuration
│   │
│   └── alerts/                 # Phase 3: Management ✅
│       ├── manager.py          # AlertManager
│       ├── filters.py          # Search/filter
│       └── exporter.py         # CSV export
│
├── data/
│   └── sample_logs/            # Sample audit logs ✅
│
├── tests/                      # 140 tests ✅
│   ├── test_validator.py       # Phase 1 tests (20)
│   ├── test_loader.py          # Phase 1 tests (15)
│   ├── test_rules.py           # Phase 2 tests (61)
│   └── test_alerts.py          # Phase 3 tests (44)
│
├── docs/                       # Documentation
│   ├── PHASE1_SUMMARY.md       # Phase 1 details
│   ├── PHASE2_SUMMARY.md       # Phase 2 details
│   ├── PHASE3_SUMMARY.md       # Phase 3 details
│   └── PHASE4_COMPLETE.md      # Phase 4 details ✅
│
└── output/                     # Export directory
```

---

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Install Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
- `streamlit>=1.28.0` - Web dashboard
- `pandas>=2.0.0` - Data processing
- `plotly>=5.17.0` - Visualizations
- `pytest>=7.4.0` - Testing

---

## Testing

### Automated Tests: ✅ COMPLETE

**Run All Tests:**
```bash
pytest tests/ -v
```

**Test Status: 193/193 passing (100%)**

| Phase | Tests | Status | Coverage |
|-------|-------|--------|----------|
| Phase 1 | 15 | ✅ | Data validation & loading |
| Phase 2 | 61 | ✅ | Detection rules & engine |
| Phase 3 | 44 | ✅ | Alert management |
| Phase 4 | 73 | ✅ | Authentication, UI integration |
| **Total** | **193** | **✅** | **Full system** |

**What is Tested:**
- ✅ CSV validation and data loading
- ✅ All 4 detection rules with various scenarios
- ✅ Alert creation, filtering, search, sort, export
- ✅ Password hashing and authentication
- ✅ Role-based permissions (all 3 roles)
- ✅ User management (add, deactivate, activate)
- ✅ Last administrator protection
- ✅ Configuration validation
- ✅ Full workflow integration (Phase 1 → 2 → 3 → 4)

**Test Repeatability:** Verified with 3 consecutive runs (100% pass rate)

### Browser Testing: ⚠️ REQUIRES MANUAL VERIFICATION

**Application Status:**
- ✅ Streamlit server runs without errors
- ✅ Application accessible at http://localhost:8501
- ✅ HTTP 200 OK response confirmed
- ⚠️ Interactive browser testing requires human verification

**Why Manual Testing is Needed:**
Streamlit applications require actual browser interaction for:
- File upload through browser dialogs
- Widget interactions (sliders, dropdowns, buttons)
- Visual verification of charts and UI
- Session state across page navigation
- Complete user workflows

**Manual Test Plan Provided:**
- Document: `MANUAL_BROWSER_TEST_EXECUTION.md`
- 37 comprehensive test scenarios
- Covers all 3 roles and session state
- Step-by-step procedures

**For User Acceptance Testing:**
1. Launch application: `python run_app.py`
2. Follow manual test checklist
3. Test all three demo roles
4. Verify session persistence
5. Document any issues found

### Test Coverage Report
```bash
pytest tests/ --cov=src --cov-report=html
```

### Individual Test Files
```bash
pytest tests/test_validator.py -v  # Validation tests
pytest tests/test_loader.py -v     # Loader tests
pytest tests/test_rules.py -v      # Detection tests
pytest tests/test_alerts.py -v     # Alert management tests
```

---

## Development & Demos

### Generate Sample Data
```bash
python tests/sample_data.py
```

### Run Phase Demos
```bash
python demo_phase1.py  # Data validation demo
python demo_phase2.py  # Detection rules demo
python demo_phase3.py  # Alert management demo
```

### Verification Scripts
```bash
python verify_idempotency.py          # Alert manager idempotency
python verify_identical_events.py     # Event preservation
python verify_status_handling.py      # Status management
```

---

## CSV Format Requirements

### Required Columns

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| **username** | string | User identifier | `jdoe`, `asmith` |
| **timestamp** | datetime | Event time | `2024-01-15 14:23:45` |
| **action** | string | Action performed | `login`, `file_access` |
| **resource** | string | Target resource | `/docs/report.xlsx` |

### Supported Variations

The validator automatically maps these column name variations:

- **username**: `user`, `user_id`, `userid`, `employee_id`
- **timestamp**: `datetime`, `time`, `event_time`, `date`
- **action**: `event`, `activity`, `event_type`, `action_type`
- **resource**: `target`, `object`, `resource_accessed`, `file`

Column names are **case-insensitive**.

---

## Detection Rules

### 1. Unusual Hours
Detects activity outside configured business hours.
- **Config**: Start hour, end hour, severity
- **Default**: 22:00 to 05:00 (outside business hours)

### 2. Bulk Access
Detects high-volume file access in short time periods.
- **Config**: Threshold, time window, severity
- **Default**: >50 accesses in 60 minutes

### 3. Atypical Downloads
Detects excessive download operations.
- **Config**: Threshold, time window, severity
- **Default**: >20 downloads in 30 minutes

### 4. Policy Violations
Detects access to restricted resources or prohibited actions.
- **Config**: Restricted resources (with wildcards), prohibited actions, severity
- **Default**: `/database/*`, `/confidential/*`, `file_delete`, `account_disable`

---

## Architecture

### Data Flow
```
CSV Upload → Validation (Phase 1) → Detection (Phase 2) → 
Alerts (Phase 3) → Dashboard (Phase 4)
```

### Module Interaction
- **Phase 1** validates and cleans audit data
- **Phase 2** runs detection rules on validated data
- **Phase 3** manages alerts with status tracking
- **Phase 4** provides web interface for all operations

### Session Management
- Uses Streamlit session state for persistence
- Data persists for browser session duration
- Independent sessions for concurrent users

---

## Security & Limitations

### ⚠️ PROTOTYPE ONLY - NOT PRODUCTION-READY

This application is a **demonstration prototype** with the following limitations:

**Authentication (Prototype-Grade):**
- ✅ SHA-256 password hashing (acceptable for demo)
- ❌ No session timeout
- ❌ No rate limiting or account lockout
- ❌ No password reset capability
- ❌ No multi-factor authentication
- ❌ No audit logging of authentication events

**Production Requirements:**
- Use bcrypt or argon2 for password hashing
- Implement secure session management with tokens
- Add rate limiting and account lockout
- Integrate with enterprise SSO/LDAP/Active Directory
- Implement comprehensive audit logging
- Add multi-factor authentication

**Data Persistence (In-Memory Only):**
- ✅ Session state persists during active session
- ❌ All data lost on application restart
- ❌ No database backing
- ❌ Single-user session model
- ❌ No data persistence between sessions

**Production Requirements:**
- Database backend (PostgreSQL, MySQL, MongoDB)
- Persistent storage for alerts and audit logs
- Multi-user concurrent access support
- State management across server restarts

**Scalability:**
- Suitable for demonstration and testing
- Not designed for production scale
- No horizontal scaling
- Limited to single server instance

**Security:**
- Uses prototype authentication only
- Not suitable for handling sensitive data
- No encryption at rest or in transit
- No compliance certifications

### What This Application IS

✅ **Demonstration of detection rule capabilities**
✅ **Prototype for concept validation**
✅ **Educational tool for insider threat detection**
✅ **Fully functional for testing and demos**
✅ **Comprehensive automated test coverage**

### What This Application IS NOT

❌ **NOT production-ready**
❌ **NOT for use with real sensitive data**
❌ **NOT compliant with security standards**
❌ **NOT designed for enterprise deployment**

---

## Technical Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Language** | Python | 3.10+ |
| **Web Framework** | Streamlit | 1.55.0 |
| **Data Processing** | Pandas | 2.3.3 |
| **Visualizations** | Plotly | 7.1.0 |
| **Testing** | pytest | 7.4.0 |

**No machine learning, AI, or external services required.**

---

## Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide with common tasks
- **[docs/PHASE1_SUMMARY.md](docs/PHASE1_SUMMARY.md)** - Data validation details
- **[docs/PHASE2_SUMMARY.md](docs/PHASE2_SUMMARY.md)** - Detection rules details
- **[docs/PHASE3_SUMMARY.md](docs/PHASE3_SUMMARY.md)** - Alert management details
- **[docs/PHASE4_COMPLETE.md](docs/PHASE4_COMPLETE.md)** - Dashboard implementation details

---

## License

This is an academic prototype developed for educational purposes.

---

## Notes

- This is a **rule-based system** - no machine learning or AI
- Uses **synthetic data** for testing and demonstration
- Does **not** make determinations about employee misconduct
- Designed for **academic and learning purposes**
- **Not intended for production use** without significant security enhancements

---

**Last Updated**: Phase 4 Complete (November 24, 2024)  
**Version**: 1.0.0  
**Status**: ✅ All phases complete and tested
