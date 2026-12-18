
import pandas as pd
from src.campaign_manager import prepare_campaign

def test_campaign_filters_duplicates_and_consent():
    df = pd.DataFrame({
        "Phone": [
            "01012345678",
            "01012345678",
            "01112345678"
        ],
        "Name": ["Ahmed", "Ahmed", "Ali"],
        "Consent": ["Yes", "Yes", "No"],
        "Message": ["Hello", "Hello", "Hello"]
    })

    result, stats = prepare_campaign(df)

    assert len(result) == 1
    assert stats["duplicates"] == 1
    assert stats["eligible"] == 1

