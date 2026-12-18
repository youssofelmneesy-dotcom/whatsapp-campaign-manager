# WhatsApp Campaign Manager

An automated Python campaign runner and contact pipeline built with **Playwright**, **pandas**, **phonenumbers**, and **pytest**. It normalizes phone numbers, removes duplicates, filters consented contacts, exports reports, and sends image campaigns across multiple WhatsApp Web sessions with persistent browser profiles.

> **Note:** This project automates WhatsApp Web via browser automation for educational, testing, and consented messaging workflows. Use responsibly and in accordance with applicable platform terms and local regulations.

---

## Key Features

- **Contact Ingestion & Validation:** Reads Excel contact sheets (`Phone`, `Name`, `Consent`, `Message`, or flexible phone columns) and normalizes numbers (defaulting to Egyptian numbers via `phonenumbers`).
- **Deduplication & Filtering:** Removes duplicate phone numbers, separates invalid/duplicate rows into `data/rejected.xlsx`, and supports consent filtering (`consent_manager.py`) and campaign preparation (`campaign_manager.py`).
- **Multi-Account Persistent Sessions:** Launches persistent browser profiles per account under `data/wa_profiles/` so QR code scanning is only required once per profile.
- **Parallel & Multi-Tab Execution:** Distributes contacts across configured sender accounts and tabs using `ThreadPoolExecutor` with Playwright.
- **Campaign Reporting:** Exports delivery outcomes (`SENT` / `FAILED`) to `data/results.xlsx`.
- **Unit Test Suite:** Includes `pytest` tests covering Excel loading, phone normalization, consent filtering, account loading, and campaign preparation.

---

## Project Structure

```text
whatsapp-campaign-manager/
├── data/
│   ├── input/
│   │   └── contacts.xlsx          # Input contact sheet (gitignored)
│   ├── wa_profiles/               # Persistent browser sessions per account (gitignored)
│   ├── campaign_image.jpg         # Campaign image asset (gitignored)
│   ├── results.xlsx               # Delivery report (gitignored)
│   └── rejected.xlsx              # Invalid or duplicate contacts (gitignored)
├── src/
│   ├── __init__.py
│   ├── config.py                  # Paths, sender accounts, concurrency & timing settings
│   ├── excel_manager.py           # Excel contact loader & schema validation
│   ├── phone_validator.py         # Phone parsing & E.164 normalization
│   ├── consent_manager.py         # Recipient consent filtering
│   ├── account_manager.py         # Authorized account loader & validation
│   ├── campaign_manager.py        # Deduplication, validation & eligibility pipeline
│   ├── sender.py                  # Playwright multi-account / multi-tab image sender
│   └── report_manager.py          # Excel report exporter
├── tests/
│   ├── test_excel.py
│   ├── test_phones.py
│   ├── test_consent.py
│   ├── test_accounts.py
│   ├── test_campaigns.py
│   └── test_sender.py
├── main.py                        # Main CLI entry point
├── pytest.ini                     # Pytest configuration
├── requirements.txt               # Python dependencies
├── .gitignore
└── README.md
