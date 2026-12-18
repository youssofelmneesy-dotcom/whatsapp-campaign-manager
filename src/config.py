from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# مسارات الملفات
CONTACTS_FILE = BASE_DIR / "data" / "input" / "contacts.xlsx"
RESULTS_FILE = BASE_DIR / "data" / "results.xlsx"
FAILED_FILE = BASE_DIR / "data" / "failed.xlsx"
REJECTED_FILE = BASE_DIR / "data" / "rejected.xlsx"
PROFILES_DIR = BASE_DIR / "data" / "wa_profiles"

DEFAULT_MESSAGE = """🔥 موعدنا يوم 19/12/2026.. صوتك يصنع الفارق! 🔥
كلنا على قلب رجل واحد لدعم الاستاذ فؤاد فاروق أبو السعود 💪
مرشح فوق السن – رقم ٧ ❤️
معًا نحو النجاح.. ثقتكم دعمنا وقوتنا! 💪"""

SENDER_ACCOUNTS = [
    "account_1",
    "account_2",
    "account_3",
]

# 1 Tab لكل حساب هو الأكثر استقراراً لتجنب race conditions على نفس الـ session
TABS_PER_ACCOUNT = 2

# تقسيم الحملة لـ Batches (0 أو None لتشغيل الكل دفعة واحدة)
BATCH_SIZE = 400

# استئناف تلقائي من results.xlsx وتجاهل الأرقام اللي اتبعتت بنجاح قبل كده
RESUME_FROM_RESULTS = True

# تأخير عشوائي (Jitter) بين الرسائل على نفس الحساب بالثواني
MIN_DELAY_SECONDS = 0.8
MAX_DELAY_SECONDS = 2.2

# حجب موارد ثقيلة غير ضرورية (اختياري - جرب False أولاً لو واجهت مشاكل تحميل)
BLOCK_HEAVY_ASSETS = False

BROWSER_CHANNEL = "chrome"
HEADLESS = False

