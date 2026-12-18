# WhatsApp Campaign Manager

**A Modular Python-Based Contact Pipeline & Campaign Execution Tool**

Automate contact preparation, phone validation, deduplication, consent filtering, campaign execution, and reporting through a modular Python CLI architecture powered by Playwright.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Playwright-Browser_Automation-2EAD33?style=for-the-badge&logo=playwright&logoColor=white" />
  <img src="https://img.shields.io/badge/pandas-Data_Processing-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" />
</p>

---

## Overview

WhatsApp Campaign Manager is a modular Python application designed to transform raw Excel contact lists into structured, validated, and trackable campaign workflows.

The project separates data preparation, contact eligibility, browser automation, execution orchestration, and reporting into independent modules.

**Core capabilities:**

- Excel contact ingestion and normalization.
- International phone number validation using `phonenumbers`.
- Duplicate detection and rejection reporting.
- Consent-based recipient eligibility filtering.
- Persistent browser sessions with isolated account profiles.
- Multi-account campaign orchestration.
- Configurable batching and checkpoint-based execution.
- Resume support using previously recorded results.
- Structured Excel reports for successful and failed attempts.
- Automated unit and integration testing with `pytest`.

> **Disclaimer:** This project uses unofficial WhatsApp Web browser automation for authorized testing and consent-based messaging. It is not an official WhatsApp Business API integration. Users are responsible for obtaining valid consent, complying with applicable laws, and respecting WhatsApp's terms and messaging restrictions. Browser automation does not guarantee message delivery or prevent account restrictions.

---

## Table of Contents

1. [Architecture](#architecture)
2. [Core Features](#core-features)
3. [Execution Workflow](#execution-workflow)
4. [Project Structure](#project-structure)
5. [Configuration](#configuration)
6. [Installation](#installation)
7. [Input Data Format](#input-data-format)
8. [Running the Application](#running-the-application)
9. [Testing](#testing)
10. [Reports & Checkpointing](#reports--checkpointing)
11. [Security & Data Privacy](#security--data-privacy)
12. [Technical Limitations](#technical-limitations)

---

## Architecture

The application follows a modular architecture with clearly separated responsibilities.

| Module | Responsibility |
|---|---|
| `excel_manager.py` | Excel ingestion and schema handling |
| `phone_validator.py` | Phone normalization and E.164 validation |
| `consent_manager.py` | Recipient consent verification |
| `account_manager.py` | Authorized sender account management |
| `campaign_manager.py` | Contact preparation and eligibility pipeline |
| `sender.py` | Playwright browser automation and campaign execution |
| `report_manager.py` | Structured Excel reporting |
| `config.py` | Centralized runtime configuration |
| `main.py` | CLI orchestration and execution entry point |

### Design Decisions

#### 1. Persistent Browser Profiles

Each sender account uses an isolated browser profile through Playwright's `launch_persistent_context`.

```text
data/
└── wa_profiles/
    ├── account_1/
    ├── account_2/
    └── account_3/
```

**Why?**

- Avoids repeated authentication during normal runs.
- Preserves browser session state.
- Isolates cookies and local browser storage between accounts.

#### 2. Multi-Account Orchestration

The application uses `ThreadPoolExecutor` to coordinate independent account workers.

Contacts are distributed across configured accounts, while `TABS_PER_ACCOUNT` controls the number of browser pages allocated to each account.

This design provides bounded concurrency without creating unnecessary browser sessions.

#### 3. Efficient SPA Navigation

The sender uses an internal navigation strategy before falling back to a full page navigation when necessary.

This reduces unnecessary page reloads while retaining a fallback for navigation failures.

#### 4. Text Payload Handling

Campaign messages support:

- Arabic and English text.
- Unicode characters and emojis.
- Multiple lines.
- Configurable default messages.

Text is inserted through Playwright keyboard APIs rather than character-by-character typing.

#### 5. Configurable Execution Pacing

The application supports configurable delays between operations.

This helps control execution pacing and browser workload. It is not a method of bypassing platform restrictions or messaging limits.

#### 6. Checkpoint-Based Execution

Campaign progress is periodically persisted to Excel.

The application can use previous results to exclude numbers already marked `SENT` from subsequent runs.

A thread lock protects shared reporting operations.

#### 7. Optional Resource Blocking

`BLOCK_HEAVY_ASSETS` allows optional blocking of selected media and font resources.

It is disabled by default because blocking resources can interfere with application functionality.

---

## Core Features

| Feature | Description |
|---|---|
| Contact Processing | Import and prepare Excel contact lists |
| Phone Validation | Normalize phone numbers to E.164 |
| Deduplication | Identify and reject duplicate contacts |
| Consent Filtering | Exclude contacts without valid messaging consent |
| Account Isolation | Separate persistent browser profiles |
| Batch Processing | Execute configurable contact batches |
| Checkpointing | Persist execution progress |
| Resume Support | Skip previously recorded successful attempts |
| Error Tracking | Record failed attempts and error reasons |
| Excel Reporting | Export structured execution reports |

---

## Execution Workflow

The complete pipeline follows this sequence:

```mermaid
flowchart TD
    A["Excel Input"] --> B["Contact Ingestion"]
    B --> C["Phone Normalization"]
    C --> D["Duplicate Detection"]
    D --> E["Consent Verification"]
    E --> F["Eligibility Filtering"]
    F --> G["Batch Processing"]
    G --> H["Multi-Account Orchestrator"]
    H --> I["Playwright Browser Workers"]
    I --> J["Execution Results"]
    J --> K["Checkpoint & Reporting"]

    D --> R["Rejected Contacts"]
    K --> L["results.xlsx"]
    K --> M["failed.xlsx"]
```

### Pipeline Stages

1. **Ingestion:** Read contact records from Excel.
2. **Normalization:** Standardize phone numbers using the configured default region.
3. **Validation:** Reject invalid phone numbers and duplicates.
4. **Consent:** Include only eligible recipients with documented permission.
5. **Resume Filtering:** Exclude previously successful records when resume mode is enabled.
6. **Batching:** Divide eligible records into configurable batches.
7. **Execution:** Coordinate browser workers across configured accounts.
8. **Reporting:** Persist results and failure information.

---

## Project Structure

```text
whatsapp-campaign-manager/
│
├── data/
│   ├── input/
│   │   └── contacts.xlsx
│   │
│   ├── wa_profiles/
│   │   ├── account_1/
│   │   ├── account_2/
│   │   └── account_3/
│   │
│   ├── accounts.json
│   ├── results.xlsx
│   ├── failed.xlsx
│   └── rejected.xlsx
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── excel_manager.py
│   ├── phone_validator.py
│   ├── consent_manager.py
│   ├── account_manager.py
│   ├── campaign_manager.py
│   ├── sender.py
│   └── report_manager.py
│
├── tests/
│   ├── test_accounts.py
│   ├── test_campaigns.py
│   ├── test_consent.py
│   ├── test_excel.py
│   ├── test_phones.py
│   └── test_sender.py
│
├── main.py
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Configuration

All runtime settings are centralized in `src/config.py`.

| Setting | Purpose | Default |
|---|---|---|
| `CONTACTS_FILE` | Input workbook | `data/input/contacts.xlsx` |
| `RESULTS_FILE` | Execution report | `data/results.xlsx` |
| `FAILED_FILE` | Failed records | `data/failed.xlsx` |
| `REJECTED_FILE` | Invalid/duplicate records | `data/rejected.xlsx` |
| `PROFILES_DIR` | Browser profile directory | `data/wa_profiles` |
| `DEFAULT_MESSAGE` | Fallback campaign message | Configurable |
| `SENDER_ACCOUNTS` | Sender profile identifiers | 3 accounts |
| `TABS_PER_ACCOUNT` | Pages per account worker | `1` |
| `BATCH_SIZE` | Maximum records per run | `400` |
| `RESUME_FROM_RESULTS` | Resume previous campaigns | `True` |
| `MIN_DELAY_SECONDS` | Minimum operation delay | `0.8` |
| `MAX_DELAY_SECONDS` | Maximum operation delay | `2.2` |
| `BLOCK_HEAVY_ASSETS` | Optional resource blocking | `False` |
| `BROWSER_CHANNEL` | Browser channel | `chrome` |
| `HEADLESS` | Headless browser mode | `False` |

**Note:** Configuration values are project defaults, not guaranteed platform-approved operating limits.

---

## Installation

### Prerequisites

- Python 3.10+
- pip
- Google Chrome (if using the configured Chrome channel)
- macOS, Linux, or Windows

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd whatsapp-campaign-manager
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browser binaries

```bash
playwright install chromium
```

If the application is configured to use the installed Google Chrome channel, make sure Chrome is available on the machine.

---

## Input Data Format

Place your workbook at:

```text
data/input/contacts.xlsx
```

The contact pipeline supports phone number detection using common column names, including:

- `Phone`
- `Number`
- `Mobile`
- `WhatsApp`
- `الرقم`
- `رقم الهاتف`

Optional fields include:

| Column | Purpose |
|---|---|
| `Name` | Recipient name |
| `Consent` | Messaging permission status |
| `Message` | Recipient-specific message |

The campaign pipeline validates eligibility before execution.

Contacts without valid consent must not be included in a campaign.

---

## Running the Application

### 1. Configure the application

Open:

```text
src/config.py
```

Review:

- `DEFAULT_MESSAGE`
- `SENDER_ACCOUNTS`
- `BATCH_SIZE`
- `RESUME_FROM_RESULTS`
- Browser configuration

### 2. Run the application

```bash
python main.py
```

### 3. Initial authentication

On the first authorized use of each browser profile:

1. The browser opens.
2. Authenticate the corresponding WhatsApp account.
3. Allow the application to verify session readiness.

Subsequent runs can reuse the persistent browser profiles while the sessions remain valid.

### 4. Resume execution

Run the application again:

```bash
python main.py
```

When `RESUME_FROM_RESULTS = True`, previously recorded `SENT` contacts are excluded from the eligible input set.

---

## Testing

The project uses `pytest` for automated testing.

Run the complete test suite:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest -v tests/test_phones.py
```

Run with a concise summary:

```bash
pytest -q
```

Tests cover:

- Account validation.
- Campaign preparation.
- Consent filtering.
- Excel ingestion.
- Phone number normalization.
- Sender behavior.

---

## Reports & Checkpointing

The application generates three primary Excel reports.

### 1. Execution Results

`data/results.xlsx`

Contains tracked campaign execution records.

| Column | Description |
|---|---|
| `Phone` | Recipient phone number |
| `Account` | Associated sender account |
| `Status` | `SENT` or `FAILED` |
| `Error` | Failure reason, if applicable |

### 2. Failed Contacts

`data/failed.xlsx`

Contains failed execution records and their associated error information.

Typical recorded failures include browser errors, unavailable sessions, and UI interaction failures.

### 3. Rejected Contacts

`data/rejected.xlsx`

Contains records excluded during contact preparation.

| Column | Description |
|---|---|
| `Original_Phone` | Original input number |
| `Reason` | Validation or deduplication reason |

Possible rejection reasons include:

- `INVALID_PHONE`
- `DUPLICATE`

### Resume Behavior

The resume mechanism uses previous execution results to avoid reprocessing contacts marked `SENT`.

**Important:** `SENT` represents the application's recorded send action, not independently verified recipient delivery or message readership.

---

## Security & Data Privacy

The project handles potentially sensitive recipient information and browser authentication data.

The following files and directories should remain local:

- `data/input/`
- `data/wa_profiles/`
- `data/results.xlsx`
- `data/failed.xlsx`
- `data/rejected.xlsx`
- Any account credentials or authorization data.

The `.gitignore` file excludes local execution artifacts and recipient data.

Never commit:

- Recipient phone numbers without authorization.
- Browser session profiles.
- Authentication tokens.
- Private account information.
- Unprotected credentials.

---

## Technical Limitations

This project relies on browser automation rather than the official WhatsApp Business Platform.

Consequently:

- WhatsApp Web UI changes may break selectors.
- Browser sessions may expire.
- Network interruptions can interrupt execution.
- Browser automation does not guarantee message delivery.
- Concurrent account activity may encounter platform restrictions.
- The application does not replace official business messaging infrastructure.

For production business messaging, consider the official WhatsApp Business Platform and its supported messaging APIs.

---

## License

Add your chosen open-source license before publishing this repository.

---

**Built with Python, Playwright, pandas, and pytest.**
