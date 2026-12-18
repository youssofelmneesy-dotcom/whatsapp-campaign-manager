import threading
import pandas as pd
from src.config import (
    CONTACTS_FILE,
    RESULTS_FILE,
    FAILED_FILE,
    REJECTED_FILE,
    PROFILES_DIR,
    DEFAULT_MESSAGE,
    SENDER_ACCOUNTS,
    TABS_PER_ACCOUNT,
    BATCH_SIZE,
    RESUME_FROM_RESULTS,
    MIN_DELAY_SECONDS,
    MAX_DELAY_SECONDS,
    BLOCK_HEAVY_ASSETS,
    BROWSER_CHANNEL,
    HEADLESS,
)
from src.phone_validator import normalize_phone
from src.report_manager import export_results
from src.sender import WhatsAppMultiAccountSender


def _load_already_sent_phones(results_path) -> set[str]:
    if not RESULTS_FILE.exists():
        return set()
    try:
        df = pd.read_excel(results_path, dtype=str, keep_default_na=False)
        if "Phone" not in df.columns or "Status" not in df.columns:
            return set()
        sent_df = df[df["Status"].str.upper() == "SENT"]
        return set(sent_df["Phone"].str.strip())
    except Exception:
        return set()


def prepare_contacts_from_excel(file_path):
    df = pd.read_excel(file_path, dtype=str, keep_default_na=False)

    phone_col = None
    for col in df.columns:
        if str(col).strip().lower() in ("phone", "number", "mobile", "whatsapp", "الرقم", "رقم الهاتف"):
            phone_col = col
            break
    if phone_col is None:
        phone_col = df.columns[0]

    msg_col = None
    for col in df.columns:
        if str(col).strip().lower() in ("message", "text", "caption", "الرسالة"):
            msg_col = col
            break

    seen = set()
    valid_contacts = []
    rejected_rows = []

    for _, row in df.iterrows():
        raw_phone = str(row[phone_col]).strip()
        normalized = normalize_phone(raw_phone)

        if not normalized:
            rejected_rows.append({"Original_Phone": raw_phone, "Reason": "INVALID_PHONE"})
            continue

        if normalized in seen:
            rejected_rows.append({"Original_Phone": raw_phone, "Reason": "DUPLICATE"})
            continue

        seen.add(normalized)
        msg_text = str(row[msg_col]).strip() if msg_col else DEFAULT_MESSAGE
        valid_contacts.append({"Phone": normalized, "Message": msg_text})

    return valid_contacts, rejected_rows


def _persist_reports(records_by_phone: dict[str, dict]):
    results_df = pd.DataFrame(list(records_by_phone.values()))
    if results_df.empty:
        return
    export_results(results_df, RESULTS_FILE)
    failed_df = results_df[results_df["Status"] == "FAILED"]
    if not failed_df.empty:
        export_results(failed_df, FAILED_FILE)


def main():
    if not CONTACTS_FILE.exists():
        raise FileNotFoundError(f"ملف الأرقام غير موجود: {CONTACTS_FILE}")

    valid_contacts, rejected_rows = prepare_contacts_from_excel(CONTACTS_FILE)
    print(f"📋 أرقام صالحة وفريدة: {len(valid_contacts)}")
    print(f"🗑️ أرقام مرفوضة / مكررة: {len(rejected_rows)}")

    if rejected_rows:
        export_results(pd.DataFrame(rejected_rows), REJECTED_FILE)
        print(f"📁 تم حفظ المرفوضين في: {REJECTED_FILE}")

    already_sent = _load_already_sent_phones(RESULTS_FILE) if RESUME_FROM_RESULTS else set()
    if already_sent:
        before = len(valid_contacts)
        valid_contacts = [c for c in valid_contacts if c["Phone"] not in already_sent]
        print(f"⏭️ استئناف الحملة: تم تخطي {before - len(valid_contacts)} رقم مرسل مسبقاً.")

    if not valid_contacts:
        print("مفيش أرقام جديدة للإرسال.")
        return

    batch = valid_contacts[:BATCH_SIZE] if BATCH_SIZE and BATCH_SIZE > 0 else valid_contacts
    print(f"📦 دفعة التشغيل الحالية: {len(batch)} رقم (من أصل {len(valid_contacts)} متبقي).")

    records_by_phone: dict[str, dict] = {}
    if RESULTS_FILE.exists() and RESUME_FROM_RESULTS:
        try:
            prev_df = pd.read_excel(RESULTS_FILE, dtype=str, keep_default_na=False)
            for row in prev_df.to_dict(orient="records"):
                if "Phone" in row:
                    records_by_phone[str(row["Phone"]).strip()] = row
        except Exception:
            pass

    lock = threading.Lock()
    checkpoint_counter = 0

    def on_result(row: dict):
        nonlocal checkpoint_counter
        with lock:
            records_by_phone[row["Phone"]] = row
            checkpoint_counter += 1
            if checkpoint_counter % 25 == 0:
                _persist_reports(records_by_phone)

    sender = WhatsAppMultiAccountSender(
        accounts=SENDER_ACCOUNTS,
        profiles_dir=PROFILES_DIR,
        headless=HEADLESS,
        channel=BROWSER_CHANNEL,
        tabs_per_account=TABS_PER_ACCOUNT,
        block_heavy_assets=BLOCK_HEAVY_ASSETS,
    )

    sender.send_text_campaign(
        contacts=batch,
        message=DEFAULT_MESSAGE,
        min_delay=MIN_DELAY_SECONDS,
        max_delay=MAX_DELAY_SECONDS,
        on_result=on_result,
    )

    _persist_reports(records_by_phone)

    results_df = pd.DataFrame(list(records_by_phone.values()))
    sent_count = int((results_df["Status"] == "SENT").sum()) if not results_df.empty else 0
    failed_count = int((results_df["Status"] == "FAILED").sum()) if not results_df.empty else 0
    print(f"\n🏁 انتهت الدفعة! إجمالي الناجح: {sent_count} | إجمالي الفاشل: {failed_count}")
    print(f"📊 التقرير الكامل: {RESULTS_FILE}")
    if failed_count > 0:
        print(f"⚠️ تقرير الفاشلين: {FAILED_FILE}")


if __name__ == "__main__":
    main()
    
    