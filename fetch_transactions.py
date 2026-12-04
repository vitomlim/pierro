import os
import requests
from pathlib import Path
import json
from datetime import date, timedelta
import argparse


API = "https://api.pluggy.ai"
BASE_DIR = Path(__file__).resolve().parent


def load_dotenv() -> None:
    env_path = BASE_DIR / ".env"
    for line in env_path.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        os.environ.setdefault(key, value)


def fetch_account_ids(session: requests.Session, item_id: str) -> list:
    ids = []
    response = session.get(f"{API}/accounts", params={"itemId": item_id}).json()
    for account in response["results"]:
        ids.append(account["id"])
    return ids

    
def fetch_account_data(session: requests.Session, account_id: str) -> dict:
    return session.get(f"{API}/accounts/{account_id}").json()


def fetch_account_transactions(session: requests.Session, account_id: str, days: int = 90) -> list[dict]:
    date_from = date.today() - timedelta(days=days)
    date_to = date.today()
    
    response = session.get(f"{API}/v2/transactions", params={"accountId": account_id, "dateFrom": date_from, "dateTo": date_to}).json()
    transactions = response["results"]

    while response["next"]:
        response = session.get(f"{API}/v2/transactions{response['next']}").json()
        transactions.extend(response["results"])
    
    return transactions


def merge_transactions(old_transactions: list, new_transactions: list) -> list:
    merged_transactions = {transaction["id"]: transaction for transaction in old_transactions}
    for transaction in new_transactions:
        merged_transactions[transaction["id"]] = transaction
    return sorted(merged_transactions.values(), key=lambda t: t["date"])


def merge_json(old_json: dict, new_json: dict) -> dict:
    merged_json = dict(old_json)

    for key, new_value in new_json.items():
        old_value = old_json.get(key)

        if isinstance(old_value, dict) and isinstance(new_value, dict):
            merged_json[key] = merge_json(old_value, new_value)
        elif key == "transactions":
            merged_json[key] = merge_transactions(old_value, new_value)
        else:
            merged_json[key] = new_value
        
    return merged_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=90, help="how many days back to fetch (default = 90)")
    args = parser.parse_args()

    load_dotenv()
    client_id = os.environ.get("PLUGGY_CLIENT_ID")
    client_secret = os.environ.get("PLUGGY_CLIENT_SECRET")
    item_id = os.environ.get("PLUGGY_ITEM_ID")

    api_key = requests.post(f"{API}/auth", json={"clientId": client_id, "clientSecret": client_secret}).json()["apiKey"]
    session = requests.Session()
    session.headers.update({"X-API-KEY": api_key, "Content-Type": "application/json"})
    
    for account_id in fetch_account_ids(session, item_id):
        account_path = BASE_DIR / f"{account_id}.json"
        temp_path = BASE_DIR / f"{account_id}.json.temp"

        try:
            with open(account_path, "r", encoding="utf-8") as old_file:
                old_json = json.load(old_file)
        except FileNotFoundError:
            old_json = {}
        
        new_json = fetch_account_data(session, account_id)
        new_json["transactions"] = fetch_account_transactions(session, account_id, args.days)

        merged_json = merge_json(old_json, new_json)

        with open(temp_path, "w", encoding="utf-8") as temp_file:
            json.dump(merged_json, temp_file, indent=4, ensure_ascii=False)
        
        os.replace(temp_path, account_path)

        
if __name__ == "__main__":
    main()