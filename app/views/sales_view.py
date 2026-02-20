import customtkinter as ctk
from app.storage.csv_store import read_all
from app.ui.theme import Theme
from app.ui.modern_table import ModernTable


class SalesView(ctk.CTkFrame):
    def __init__(self, master, engine, on_nav):
        super().__init__(master, fg_color=Theme.BG)
        self.engine = engine
        self.on_nav = on_nav

        header = ctk.CTkFrame(self, fg_color=Theme.BG)
        header.pack(fill="x", pady=(0, 12))

        title = ctk.CTkLabel(header, text="Sales", font=("Arial", 26, "bold"), text_color=Theme.TEXT)
        title.pack(side="left")

        back = ctk.CTkButton(
            header,
            text="Dashboard",
            height=40,
            corner_radius=12,
            command=lambda: self.on_nav("dashboard")
        )
        back.pack(side="right")

        display_cols = ["Sale ID", "Day", "Item ID", "Qty", "Price", "Platform", "Fees", "Shipping", "Status"]
        widths = [130, 70, 110, 60, 90, 120, 80, 90, 110]

        self.table = ModernTable(self, columns=display_cols, column_widths=widths)
        self.table.pack(fill="both", expand=True)

        self.refresh_table()

    def refresh_table(self):
        rows = read_all("sales") or []

        try:
            rows = sorted(
                rows,
                key=lambda x: int(float(x.get("day", 0) or 0)),
                reverse=True
            )
        except:
            pass

        mapped = []

        for r in rows:
            try:
                price = float(r.get("sell_price", 0))
                fees = float(r.get("fees", 0))
                shipping = float(r.get("shipping_cost", 0))
            except:
                price = fees = shipping = 0

            mapped.append([
                r.get("sale_id", ""),
                r.get("day", ""),
                r.get("item_id", ""),
                r.get("qty", ""),
                f"${price:,.2f}",
                r.get("platform", ""),
                f"${fees:,.2f}",
                f"${shipping:,.2f}",
                r.get("status", "")
            ])

        self.table.set_rows(mapped)