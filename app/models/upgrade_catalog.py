UPGRADE_CATALOG = [
    {"name": "Marketing Boost", "cost": 500.0, "effect_key": "extra_demand", "effect_value": 1.0, "description": "Increase daily demand by 1 permanently."},
    {"name": "Premium Seller Plan", "cost": 800.0, "effect_key": "fees_rate", "effect_value": 0.05, "description": "Reduce platform fees rate to 5 percent permanently."},
    {"name": "Operations Optimization", "cost": 600.0, "effect_key": "expense_reduction", "effect_value": 20.0, "description": "Reduce daily fixed expense by 20 permanently."},
]
import customtkinter as ctk
from app.ui.theme import Theme


class ModernTable(ctk.CTkFrame):
    def __init__(self, master, columns, column_widths=None, height=520):
        super().__init__(master, fg_color=Theme.CARD, corner_radius=Theme.RADIUS)

        self.columns = columns
        self.column_widths = column_widths or [140] * len(columns)

        # Header
        self.header = ctk.CTkFrame(self, fg_color=Theme.CARD2, corner_radius=Theme.RADIUS)
        self.header.pack(fill="x", padx=14, pady=(14, 10))

        for i, col in enumerate(columns):
            w = self.column_widths[i] if i < len(self.column_widths) else 140
            lbl = ctk.CTkLabel(
                self.header,
                text=col,
                text_color=Theme.MUTED,
                font=("Segoe UI", 11, "bold"),
                anchor="w"
            )
            lbl.grid(row=0, column=i, sticky="w", padx=(12 if i == 0 else 8, 8), pady=10)
            self.header.grid_columnconfigure(i, minsize=w, weight=1)

        # Body
        self.body_wrap = ctk.CTkFrame(self, fg_color=Theme.CARD, corner_radius=Theme.RADIUS)
        self.body_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.body = ctk.CTkScrollableFrame(self.body_wrap, fg_color=Theme.CARD)
        self.body.pack(fill="both", expand=True)

        self.empty_label = ctk.CTkLabel(
            self.body,
            text="No data yet.",
            text_color=Theme.MUTED,
            font=("Segoe UI", 12)
        )
        self.empty_label.pack(pady=30)

        self.configure(height=height)

    def set_rows(self, rows):
        for child in self.body.winfo_children():
            child.destroy()

        if not rows:
            self.empty_label = ctk.CTkLabel(
                self.body,
                text="No data yet.",
                text_color=Theme.MUTED,
                font=("Segoe UI", 12)
            )
            self.empty_label.pack(pady=30)
            return

        for r_i, row in enumerate(rows):
            bg = Theme.CARD2 if r_i % 2 == 0 else Theme.CARD

            item = ctk.CTkFrame(self.body, fg_color=bg, corner_radius=14)
            item.pack(fill="x", padx=4, pady=4)

            for c_i, val in enumerate(row):
                w = self.column_widths[c_i] if c_i < len(self.column_widths) else 140

                cell = ctk.CTkLabel(
                    item,
                    text=str(val),
                    text_color=Theme.TEXT,
                    font=("Segoe UI", 11),
                    anchor="w"
                )
                cell.grid(row=0, column=c_i, sticky="w", padx=(12 if c_i == 0 else 8, 8), pady=10)
                item.grid_columnconfigure(c_i, minsize=w, weight=1)
