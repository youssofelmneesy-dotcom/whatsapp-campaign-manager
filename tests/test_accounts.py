
import json
from src.account_manager import load_accounts

def test_load_authorized_accounts(tmp_path):
    path = tmp_path / "accounts.json"

    path.write_text(json.dumps({
        "accounts": [
            {
                "account_id": "a1",
                "display_name": "Account 1",
                "authorized": True
            },
            {
                "account_id": "a2",
                "display_name": "Account 2",
                "authorized": False
            }
        ]
    }))

    result = load_accounts(path)

    assert len(result) == 1
    assert result[0]["account_id"] == "a1"

