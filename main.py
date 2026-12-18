import pandas as pd
from src.config import (
    CONTACTS_FILE,
    IMAGE_FILE,
    RESULTS_FILE,
    REJECTED_FILE,
    PROFILES_DIR,
    DEFAULT_CAPTION,
    SENDER_ACCOUNTS,
    DELAY_BETWEEN_MESSAGES,
    BROWSER_CHANNEL,
    HEADLESS,
    TABS_PER_ACCOUNT,
)
from src.phone_validator import normalize_phone
from src.report_manager import export_results
from src.sender import WhatsAppMultiAccountSender


def prepare_contacts_from_excel(file_path):
    df = pd.read_excel(file_path, dtype=str, keep_default_na=False)

    # اكتشاف عمود الرقم تلقائياً
    phone_col = None
    for col in df.columns:
        if str(col).strip().lower() in ("phone", "number", "mobile", "whatsapp", "الرقم", "رقم الهاتف"):
            phone_col = col
            break
    if phone_col is None:
        phone_col = df.columns[0]

    # اكتشاف عمود الرسالة لو موجود (اختياري)
    msg_col = None
    for col in df.columns:
        if str(col).strip().lower() in ("message", "caption", "text", "الرسالة"):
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
        message_text = str(row[msg_col]).strip() if msg_col else DEFAULT_CAPTION
        valid_contacts.append({"Phone": normalized, "Message": message_text})

    return valid_contacts, rejected_rows


def main():
    if not CONTACTS_FILE.exists():
        raise FileNotFoundError(f"ملف الأرقام غير موجود: {CONTACTS_FILE}")
    if not IMAGE_FILE.exists():
        raise FileNotFoundError(f"ملف الصورة غير موجود: {IMAGE_FILE}")

    valid_contacts, rejected_rows = prepare_contacts_from_excel(CONTACTS_FILE)

    print(f"📋 أرقام صالحة وفريدة: {len(valid_contacts)}")
    print(f"🗑️ أرقام مرفوضة / مكررة: {len(rejected_rows)}")

    if rejected_rows:
        export_results(pd.DataFrame(rejected_rows), REJECTED_FILE)
        print(f"📁 تم حفظ المرفوضين في: {REJECTED_FILE}")

    if not valid_contacts:
        print("مفيش أرقام صالحة للإرسال.")
        return

    sender = WhatsAppMultiAccountSender(
        accounts=SENDER_ACCOUNTS,
        profiles_dir=PROFILES_DIR,
        headless=HEADLESS,
        channel=BROWSER_CHANNEL,
        tabs_per_account=TABS_PER_ACCOUNT,
    )

    results = sender.send_campaign(
        contacts=valid_contacts,
        image_path=IMAGE_FILE,
        caption=DEFAULT_CAPTION,
        delay_between_messages=DELAY_BETWEEN_MESSAGES,
    )

    results_df = pd.DataFrame(results)
    export_results(results_df, RESULTS_FILE)

    sent_count = int((results_df["Status"] == "SENT").sum()) if not results_df.empty else 0
    failed_count = int((results_df["Status"] == "FAILED").sum()) if not results_df.empty else 0
    print(f"\n🏁 انتهت الحملة! نجح: {sent_count} | فشل: {failed_count}")
    print(f"📊 التقرير النهائي: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
    
    