
import json

def load_accounts(file_path):
    with open(file_path, encoding="utf-8") as file:
        data = json.load(file)

    accounts = data.get("accounts", [])

    ids = set()

    for account in accounts:
        account_id = account.get("account_id")
        name = account.get("display_name")

        if not account_id or not name:
            raise ValueError("Invalid account configuration")

        if account_id in ids:
            raise ValueError("Duplicate account ID")

        ids.add(account_id)

    return [
        account for account in accounts
        if account.get("authorized") is True
    ]

