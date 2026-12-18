
def filter_consented_contacts(df):
    consent = (
        df["Consent"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    return df[
        consent.isin(["yes", "true", "1"])
    ].copy()

