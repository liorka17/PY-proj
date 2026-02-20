import os
import csv
from app.utils.date_utils import now_str

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

CSV_DEFS = {
    "inventory": {
        "filename": "inventory.csv",
        "headers": ["item_id", "brand", "model", "size", "condition", "quantity", "buy_cost", "target_price", "listed_price", "platform", "status", "created_at"],
    },
    "sales": {
        "filename": "sales.csv",
        "headers": ["sale_id", "day", "item_id", "qty", "sell_price", "platform", "fees", "shipping_cost", "status", "created_at"],
    },
    "expenses": {
        "filename": "expenses.csv",
        "headers": ["expense_id", "day", "category", "amount", "note", "created_at"],
    },
    "upgrades": {
        "filename": "upgrades.csv",
        "headers": ["upgrade_id", "day", "name", "cost", "effect_key", "effect_value", "created_at"],
    },
    "daily_summary": {
        "filename": "daily_summary.csv",
        "headers": ["day", "revenue", "expenses", "profit", "cash_balance", "inventory_value", "created_at"],
    },
    "ads": {
        "filename": "ads.csv",
        "headers": ["ad_id", "day_started", "days_left", "name", "cost", "effect_key", "effect_value", "status", "created_at"],
    },
}

def ensure_all_csv_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for meta in CSV_DEFS.values():
        path = os.path.join(DATA_DIR, meta["filename"])
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(meta["headers"])

def _path(file_key: str) -> str:
    return os.path.join(DATA_DIR, CSV_DEFS[file_key]["filename"])

def read_all(file_key: str) -> list[dict]:
    ensure_all_csv_files()
    with open(_path(file_key), "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def write_all(file_key: str, rows: list[dict]):
    ensure_all_csv_files()
    headers = CSV_DEFS[file_key]["headers"]
    with open(_path(file_key), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in rows:
            writer.writerow({h: r.get(h, "") for h in headers})

def append_row(file_key: str, row: dict):
    ensure_all_csv_files()
    headers = CSV_DEFS[file_key]["headers"]
    row2 = dict(row)
    if "created_at" in headers:
        row2["created_at"] = now_str()
    ordered = [row2.get(h, "") for h in headers]
    with open(_path(file_key), "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(ordered)

def next_id(file_key: str, id_field: str, prefix: str) -> str:
    rows = read_all(file_key)
    max_n = 0
    for r in rows:
        v = r.get(id_field, "")
        if isinstance(v, str) and v.startswith(prefix):
            tail = v[len(prefix):]
            if tail.isdigit():
                max_n = max(max_n, int(tail))
    return f"{prefix}{max_n + 1:06d}"

def get_csv_path(file_key: str) -> str:
    ensure_all_csv_files()
    return _path(file_key)
