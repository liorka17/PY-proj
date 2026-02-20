import os
import csv
from app.storage.csv_store import read_all
from app.services.analytics_service import AnalyticsService
from app.utils.date_utils import now_str

class ReportService:
    def __init__(self):
        self.analytics = AnalyticsService()

    def export_daily_report(self, day: int) -> str:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        reports_dir = os.path.join(base_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)

        stamp = now_str().replace(":", "").replace(" ", "_")
        folder = os.path.join(reports_dir, f"day_{day}_{stamp}")
        os.makedirs(folder, exist_ok=True)

        summary_rows = read_all("daily_summary")
        row = None
        for r in summary_rows:
            try:
                if int(float(r.get("day", 0))) == int(day):
                    row = r
                    break
            except:
                pass

        csv_path = os.path.join(folder, "daily_report.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["field", "value"])
            if row:
                for k, v in row.items():
                    w.writerow([k, v])
            else:
                w.writerow(["note", "no daily summary row found for this day"])

        txt_path = os.path.join(folder, "readme.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("Resell OS Daily Report\n")
            f.write(f"Day: {day}\n")
            f.write(f"Generated: {now_str()}\n\n")
            if row:
                f.write(f"Revenue: {row.get('revenue','')}\n")
                f.write(f"Expenses: {row.get('expenses','')}\n")
                f.write(f"Profit: {row.get('profit','')}\n")
                f.write(f"Cash Balance: {row.get('cash_balance','')}\n")
                f.write(f"Inventory Value: {row.get('inventory_value','')}\n")
            else:
                f.write("No summary data for this day.\n")

        chart_paths = self.analytics.generate_3_charts_png()
        for key, p in chart_paths.items():
            if os.path.exists(p):
                name = os.path.basename(p)
                dest = os.path.join(folder, name)
                try:
                    with open(p, "rb") as src, open(dest, "wb") as dst:
                        dst.write(src.read())
                except:
                    pass

        return folder
