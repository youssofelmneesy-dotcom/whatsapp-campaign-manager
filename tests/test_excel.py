
import pandas as pd
import pytest
from src.excel_manager import load_contacts

def test_load_contacts(tmp_path):
    path = tmp_path / "contacts.xlsx"

    df = pd.DataFrame({
        "Phone": ["01012345678"],
        "Name": ["Ahmed"],
        "Consent": ["Yes"],
        "Message": ["Hello"]
    })

    df.to_excel(path, index=False)

    result = load_contacts(path)

    assert len(result) == 1
    assert "Phone" in result.columns

def test_missing_column(tmp_path):
    path = tmp_path / "bad.xlsx"

    pd.DataFrame({
        "Phone": ["01012345678"]
    }).to_excel(path, index=False)

    with pytest.raises(ValueError):
        load_contacts(path)

