
from src.phone_validator import normalize_phone
from src.consent_manager import filter_consented_contacts

def prepare_campaign(df):
    df = df.copy()

    df["Phone"] = df["Phone"].apply(normalize_phone)

    invalid_count = int(df["Phone"].isna().sum())

    df = df.dropna(subset=["Phone"])

    duplicate_count = int(
        df.duplicated(subset=["Phone"]).sum()
    )

    df = df.drop_duplicates(
        subset=["Phone"],
        keep="first"
    )

    eligible = filter_consented_contacts(df)

    eligible = eligible[
        eligible["Message"].astype(str).str.strip() != ""
    ].copy()

    eligible["Status"] = "READY_FOR_APPROVED_SENDER"

    return eligible, {
        "invalid": invalid_count,
        "duplicates": duplicate_count,
        "eligible": len(eligible)
    }


