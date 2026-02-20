import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from app.ui.theme import Theme


class ModernTable(ctk.CTkFrame):
    def __init__(self, master, columns, column_widths=None, height=18):
        super().__init__(master, fg_color=Theme.CARD, corner_radius=16)
        self.columns = columns

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Modern.Treeview",
            background=Theme.CARD2,
            fieldbackground=Theme.CARD2,
            foreground=Theme.TEXT,
            rowheight=30,
            borderwidth=0,
            relief="flat",
        )

        style.configure(
            "Modern.Treeview.Heading",
            background=Theme.CARD,
            foreground=Theme.TEXT,
            relief="flat",
            padding=(10, 10),
        )

        style.map(
            "Modern.Treeview.Heading",
            background=[("active", Theme.BORDER)],
            foreground=[("active", Theme.TEXT)],
        )

        style.map(
            "Modern.Treeview",
            background=[("selected", Theme.ACCENT)],
            foreground=[("selected", Theme.TEXT)],
        )

        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            height=height,
            style="Modern.Treeview",
            selectmode="browse",
        )

        for i, col in enumerate(columns):
            w = 120
            if column_widths and i < len(column_widths):
                w = int(column_widths[i])
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w", stretch=True)

        self.tree.tag_configure("odd", background=Theme.CARD2, foreground=Theme.TEXT)
        self.tree.tag_configure("even", background=Theme.CARD, foreground=Theme.TEXT)

        yscroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(14, 0), pady=14)
        yscroll.grid(row=0, column=1, sticky="ns", padx=(0, 14), pady=14)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree.bind("<Button-1>", self._on_click)

    def _on_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region == "heading":
            return
        return

    def set_rows(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for idx, r in enumerate(rows):
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree.insert("", "end", values=r, tags=(tag,))

    def bind_select(self, callback):
        def _on_select(_evt):
            values = self.get_selected_values()
            if values is None:
                return
            callback(values)

        self.tree.bind("<<TreeviewSelect>>", _on_select)

    def get_selected_values(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0], "values")