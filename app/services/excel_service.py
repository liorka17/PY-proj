import os
import pandas as pd
from app.storage.csv_store import read_all, write_all
from app.utils.date_utils import now_str


class ExcelService:
    def export_table_to_excel(self, table_name: str, out_path: str) -> str:
        rows = read_all(table_name)
        df = pd.DataFrame(rows)

        base = os.path.dirname(out_path)
        if base:
            os.makedirs(base, exist_ok=True)

        df.to_excel(out_path, index=False)
        return out_path

    def import_excel_to_table(self, table_name: str, in_path: str, mode: str = "replace") -> int:
        df = pd.read_excel(in_path)
        if df is None or df.empty:
            if mode == "replace":
                write_all(table_name, [])
            return 0

        df = df.fillna("")
        rows = df.to_dict(orient="records")

        if mode == "replace":
            write_all(table_name, rows)
            return len(rows)

        existing = read_all(table_name)
        combined = existing + rows
        write_all(table_name, combined)
        return len(rows)

    def export_daily_report_bundle(self, day: int, out_folder: str) -> str:
        os.makedirs(out_folder, exist_ok=True)
        stamp = now_str().replace(":", "").replace(" ", "_")

        tables = ["inventory", "sales", "expenses", "upgrades", "daily_summary", "ads"]
        for t in tables:
            p = os.path.join(out_folder, f"{t}_{stamp}.xlsx")
            self.export_table_to_excel(t, p)

        return out_folder