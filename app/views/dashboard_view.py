

import customtkinter as ctk
from app.ui.theme import Theme
from app.storage.csv_store import read_all


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, engine, on_nav):
        super().__init__(master, fg_color=Theme.BG)
        self.engine = engine
        self.on_nav = on_nav

        top = ctk.CTkFrame(self, fg_color=Theme.BG)
        top.pack(fill="x", pady=(0, 16))

        title = ctk.CTkLabel(top, text="Dashboard", font=("Arial", 26, "bold"), text_color=Theme.TEXT)
        title.pack(side="left")

        self.next_day_btn = ctk.CTkButton(top, text="Next Day", height=42, corner_radius=12, command=self.on_next_day)
        self.next_day_btn.pack(side="right")

        self.kpi_grid = ctk.CTkFrame(self, fg_color=Theme.BG)
        self.kpi_grid.pack(fill="x", pady=(0, 16))

        self.kpi_cards = {}
        self._make_kpi_cards()

        nav = ctk.CTkFrame(self, fg_color=Theme.BG)
        nav.pack(fill="x", pady=(0, 16))

        ctk.CTkButton(nav, text="Inventory", height=42, corner_radius=12, command=lambda: self.on_nav("inventory")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(nav, text="Sales", height=42, corner_radius=12, command=lambda: self.on_nav("sales")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(nav, text="Analytics", height=42, corner_radius=12, command=lambda: self.on_nav("analytics")).pack(side="left")

        self.msg = ctk.CTkLabel(self, text="", text_color=Theme.MUTED, font=("Arial", 13))
        self.msg.pack(anchor="w", pady=(6, 0))

        self.refresh()

    def _to_float(self, v, default=0.0):
        try:
            if v is None:
                return default
            s = str(v).strip()
            if s == "":
                return default
            return float(s)
        except Exception:
            return default

    def _to_int(self, v, default=0):
        try:
            if v is None:
                return default
            s = str(v).strip()
            if s == "":
                return default
            return int(float(s))
        except Exception:
            return default

    def _kpi_card(self, parent, title_text):
        card = ctk.CTkFrame(parent, fg_color=Theme.CARD, corner_radius=16)
        card.pack(side="left", fill="both", expand=True, padx=8)

        t = ctk.CTkLabel(card, text=title_text, font=("Arial", 12), text_color=Theme.MUTED)
        t.pack(anchor="w", padx=14, pady=(12, 0))

        v = ctk.CTkLabel(card, text="—", font=("Arial", 22, "bold"), text_color=Theme.TEXT)
        v.pack(anchor="w", padx=14, pady=(6, 12))

        return v

    def _make_kpi_cards(self):
        self.kpi_cards["cash"] = self._kpi_card(self.kpi_grid, "Cash Balance")
        self.kpi_cards["profit"] = self._kpi_card(self.kpi_grid, "Last Profit")
        self.kpi_cards["revenue"] = self._kpi_card(self.kpi_grid, "Total Revenue")
        self.kpi_cards["best"] = self._kpi_card(self.kpi_grid, "Best Selling Item")

    def refresh(self):
        self.kpi_cards["cash"].configure(text=f"${self.engine.cash_balance:,.2f}")
        self.kpi_cards["profit"].configure(text=f"${self.engine.last_profit:,.2f}")

        daily_rows = read_all("daily_summary")
        total_rev = 0.0
        for r in daily_rows:
            total_rev += self._to_float(r.get("revenue", 0), 0.0)

        sales_rows = read_all("sales")
        totals_by_item = {}
        for r in sales_rows:
            item_id = str(r.get("item_id", "")).strip()
            if item_id == "":
                continue
            qty = self._to_float(r.get("qty", 0), 0.0)
            totals_by_item[item_id] = totals_by_item.get(item_id, 0.0) + qty

        best_item = "—"
        if totals_by_item:
            best_item = max(totals_by_item.items(), key=lambda kv: kv[1])[0]

        self.kpi_cards["revenue"].configure(text=f"${total_rev:,.2f}")
        self.kpi_cards["best"].configure(text=best_item)

        self.msg.configure(text=f"Business: Resell OS   Day: {self.engine.day}")

    def on_next_day(self):
        self.engine.next_day()
        self.refresh()