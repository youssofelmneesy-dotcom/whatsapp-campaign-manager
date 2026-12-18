
import pandas as pd

REQUIRED_COLUMNS = ["Phone", "Name", "Consent", "Message"]

def load_contacts(file_path):
    df = pd.read_excel(
        file_path,
        dtype=str,
        keep_default_na=False
    )

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    return df[REQUIRED_COLUMNS].copy()

