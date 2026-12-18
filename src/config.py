from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CONTACTS_FILE = BASE_DIR / "data" / "input" / "contacts.xlsx"
IMAGE_FILE = BASE_DIR / "data" / "campaign_image.jpg"
RESULTS_FILE = BASE_DIR / "data" / "results.xlsx"
REJECTED_FILE = BASE_DIR / "data" / "rejected.xlsx"
PROFILES_DIR = BASE_DIR / "data" / "wa_profiles"

DEFAULT_CAPTION = ""

SENDER_ACCOUNTS = [
    "account_1",
    "account_2",
    "account_3",
]

TABS_PER_ACCOUNT = 2
DELAY_BETWEEN_MESSAGES = 1.5
BROWSER_CHANNEL = "chrome"
HEADLESS = False

