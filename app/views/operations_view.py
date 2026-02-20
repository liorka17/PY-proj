import os
import customtkinter as ctk
from tkinter import filedialog

from app.ui.theme import Theme
from app.models.upgrade_catalog import UPGRADE_CATALOG
from app.models.ads_catalog import ADS_CATALOG
from app.services.excel_service import ExcelService


class OperationsView(ctk.CTkFrame):
    def __init__(self, master, engine, on_nav):
        super().__init__(master, fg_color=Theme.BG)
        self.engine = engine
        self.on_nav = on_nav
        self.excel = ExcelService()

        header = ctk.CTkFrame(self, fg_color=Theme.BG)
        header.pack(fill="x", pady=(0, 14))

        title = ctk.CTkLabel(header, text="Operations", font=("Arial", 26, "bold"), text_color=Theme.TEXT)
        title.pack(side="left")

        back = ctk.CTkButton(
            header,
            text="Dashboard",
            height=40,
            corner_radius=12,
            command=lambda: self.on_nav("dashboard")
        )
        back.pack(side="right")

        self.msg = ctk.CTkLabel(self, text="", text_color=Theme.MUTED)
        self.msg.pack(anchor="w", pady=(0, 12))

        top_grid = ctk.CTkFrame(self, fg_color=Theme.BG)
        top_grid.pack(fill="x", pady=(0, 12))

        excel_card = ctk.CTkFrame(top_grid, fg_color=Theme.CARD, corner_radius=16)
        excel_card.pack(side="left", fill="x", expand=True, padx=(0, 10))

        report_card = ctk.CTkFrame(top_grid, fg_color=Theme.CARD, corner_radius=16)
        report_card.pack(side="right", fill="x", expand=True, padx=(10, 0))

        ctk.CTkLabel(excel_card, text="Excel Import / Export", font=("Arial", 16, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=14, pady=(14, 6)
        )

        row = ctk.CTkFrame(excel_card, fg_color=Theme.CARD)
        row.pack(fill="x", padx=14, pady=(0, 14))

        self.table_choice = ctk.CTkOptionMenu(row, values=["inventory", "sales", "expenses", "upgrades", "daily_summary"])
        self.table_choice.pack(side="left")

        self.mode_choice = ctk.CTkOptionMenu(row, values=["replace", "merge"])
        self.mode_choice.pack(side="left", padx=10)

        btn_export = ctk.CTkButton(
            row,
            text="Export Excel",
            height=38,
            corner_radius=12,
            fg_color=Theme.CARD2,
            hover_color=Theme.BORDER2,
            command=self.export_excel
        )
        btn_export.pack(side="left", padx=10)

        btn_import = ctk.CTkButton(
            row,
            text="Import Excel",
            height=38,
            corner_radius=12,
            fg_color=Theme.CARD2,
            hover_color=Theme.BORDER2,
            command=self.import_excel
        )
        btn_import.pack(side="left")

        ctk.CTkLabel(report_card, text="Daily Report Bundle", font=("Arial", 16, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=14, pady=(14, 6)
        )

        row2 = ctk.CTkFrame(report_card, fg_color=Theme.CARD)
        row2.pack(fill="x", padx=14, pady=(0, 14))

        self.day_entry = ctk.CTkEntry(row2, placeholder_text="Day number")
        self.day_entry.pack(side="left", fill="x", expand=True)

        btn_bundle = ctk.CTkButton(
            row2,
            text="Export Bundle",
            height=38,
            corner_radius=12,
            fg_color=Theme.ACCENT,
            hover_color=getattr(Theme, "ACCENT2", Theme.ACCENT),
            text_color="#ffffff",
            command=self.export_bundle
        )
        btn_bundle.pack(side="left", padx=10)

        grid = ctk.CTkFrame(self, fg_color=Theme.BG)
        grid.pack(fill="both", expand=True)

        left = ctk.CTkFrame(grid, fg_color=Theme.CARD, corner_radius=16)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right = ctk.CTkFrame(grid, fg_color=Theme.CARD, corner_radius=16)
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))

        ctk.CTkLabel(left, text="Upgrades", font=("Arial", 18, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=14, pady=(14, 6)
        )
        ctk.CTkLabel(right, text="Ads Campaigns", font=("Arial", 18, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=14, pady=(14, 6)
        )

        left_scroll = ctk.CTkScrollableFrame(left, fg_color=Theme.CARD)
        left_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        right_scroll = ctk.CTkScrollableFrame(right, fg_color=Theme.CARD)
        right_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        for u in UPGRADE_CATALOG:
            self._upgrade_card(left_scroll, u)

        for a in ADS_CATALOG:
            self._ad_card(right_scroll, a)

    def export_excel(self):
        table = self.table_choice.get()
        default = f"{table}.xlsx"
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile=default,
            filetypes=[("Excel", "*.xlsx")]
        )
        if not path:
            return
        try:
            out = self.excel.export_table_to_excel(table, path)
            self.msg.configure(text=f"Exported: {out}", text_color=Theme.SUCCESS)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def import_excel(self):
        table = self.table_choice.get()
        mode = self.mode_choice.get()
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        try:
            n = self.excel.import_excel_to_table(table, path, mode=mode)
            self.msg.configure(text=f"Imported {n} rows into {table}", text_color=Theme.SUCCESS)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def export_bundle(self):
        raw = self.day_entry.get().strip()
        try:
            day = int(raw)
        except:
            self.msg.configure(text="Invalid day", text_color=Theme.DANGER)
            return

        folder = filedialog.askdirectory()
        if not folder:
            return

        try:
            out_folder = os.path.join(folder, f"report_day_{day}")
            self.excel.export_daily_report_bundle(day, out_folder)
            self.msg.configure(text=f"Bundle exported: {out_folder}", text_color=Theme.SUCCESS)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def _upgrade_card(self, parent, u):
        card = ctk.CTkFrame(parent, fg_color=Theme.CARD2, corner_radius=14)
        card.pack(fill="x", padx=6, pady=8)

        ctk.CTkLabel(card, text=u["name"], font=("Arial", 15, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=12, pady=(10, 2)
        )
        ctk.CTkLabel(
            card,
            text=u["description"],
            font=("Arial", 12),
            text_color=Theme.MUTED,
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))
        ctk.CTkLabel(card, text=f"Cost: ${u['cost']:.2f}", font=("Arial", 12), text_color=Theme.MUTED).pack(
            anchor="w", padx=12, pady=(0, 10)
        )

        btn = ctk.CTkButton(
            card,
            text="Buy Upgrade",
            height=38,
            corner_radius=12,
            fg_color=Theme.CARD,
            hover_color=Theme.BORDER2,
            command=lambda: self._buy_upgrade(u)
        )
        btn.pack(anchor="e", padx=12, pady=(0, 12))

    def _ad_card(self, parent, a):
        card = ctk.CTkFrame(parent, fg_color=Theme.CARD2, corner_radius=14)
        card.pack(fill="x", padx=6, pady=8)

        ctk.CTkLabel(card, text=a["name"], font=("Arial", 15, "bold"), text_color=Theme.TEXT).pack(
            anchor="w", padx=12, pady=(10, 2)
        )
        ctk.CTkLabel(
            card,
            text=a["description"],
            font=("Arial", 12),
            text_color=Theme.MUTED,
            wraplength=420,
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 8))
        ctk.CTkLabel(
            card,
            text=f"Cost: ${a['cost']:.2f}   Duration: {a['days']} days",
            font=("Arial", 12),
            text_color=Theme.MUTED
        ).pack(anchor="w", padx=12, pady=(0, 10))

        btn = ctk.CTkButton(
            card,
            text="Start Campaign",
            height=38,
            corner_radius=12,
            fg_color=Theme.CARD,
            hover_color=Theme.BORDER2,
            command=lambda: self._start_ad(a)
        )
        btn.pack(anchor="e", padx=12, pady=(0, 12))

    def _buy_upgrade(self, u):
        try:
            self.engine.buy_upgrade(u["name"], u["cost"], u["effect_key"], u["effect_value"])
            self.msg.configure(text=f"Purchased: {u['name']}", text_color=Theme.SUCCESS)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def _start_ad(self, a):
        try:
            self.engine.start_ad_campaign(a["name"], a["cost"], a["days"], a["effect_key"], a["effect_value"])
            self.msg.configure(text=f"Started: {a['name']}", text_color=Theme.SUCCESS)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)