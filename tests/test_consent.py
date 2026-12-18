
import pandas as pd
from src.consent_manager import filter_consented_contacts

def test_only_consented_contacts():
    df = pd.DataFrame({
        "Phone": ["1", "2", "3"],
        "Consent": ["Yes", "No", "Yes"]
    })

    result = filter_consented_contacts(df)

    assert len(result) == 2
    assert set(result["Phone"]) == {"1", "3"}
