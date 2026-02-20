# app/ui/app_window.py

import customtkinter as ctk
from app.ui.theme import Theme, apply_theme
from app.storage.csv_store import ensure_all_csv_files
from app.services.business_engine import BusinessEngine

from app.views.dashboard_view import DashboardView
from app.views.inventory_view import InventoryView
from app.views.sales_view import SalesView
from app.views.analytics_view import AnalyticsView
from app.views.operations_view import OperationsView

from app.ui.toast import ToastManager
from app.ui.tutorial_window import TutorialWindow


class AppWindow:
    def __init__(self):
        apply_theme()
        ensure_all_csv_files()

        self.engine = BusinessEngine()

        self.root = ctk.CTk()
        self.root.title(Theme.APP_TITLE)
        self.root.geometry("1280x720")
        self.root.minsize(1100, 650)

        self.layout = ctk.CTkFrame(self.root, fg_color=Theme.BG)
        self.layout.pack(fill="both", expand=True)

        self.sidebar = ctk.CTkFrame(
            self.layout,
            width=260,
            fg_color=getattr(Theme, "SIDEBAR", Theme.CARD)
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = ctk.CTkFrame(self.layout, fg_color=Theme.BG)
        self.content.pack(side="right", fill="both", expand=True)

        self.toast = ToastManager(self.root)

        if hasattr(self.engine, "events"):
            try:
                self.engine.events.subscribe("purchase", self._on_purchase_event)
            except Exception:
                pass

        self.nav_btns = {}
        self.views = {}
        self.current = None
        self.tutorial = None

        self._build_sidebar()

        self._show_tutorial_first()

    # TUTORIAL GATE

    def _show_tutorial_first(self):
        # נועל את הסיידבר עד אישור
        self._set_sidebar_enabled(False)

        # מציג טוטוריאל בתוך content
        self.tutorial = TutorialWindow(self.content, on_accept=self._tutorial_accepted)
        self.tutorial.pack(fill="both", expand=True, padx=18, pady=18)

    def _tutorial_accepted(self):
        if self.tutorial is not None:
            try:
                self.tutorial.destroy()
            except Exception:
                pass
            self.tutorial = None

        self._build_views()

        self._set_sidebar_enabled(True)

        self.show_view("dashboard")

    def _set_sidebar_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        for btn in self.nav_btns.values():
            try:
                btn.configure(state=state)
            except Exception:
                pass

    # SIDEBAR + VIEWS

    def _build_sidebar(self):
        brand = ctk.CTkLabel(
            self.sidebar,
            text="Resell OS",
            font=("Arial", 22, "bold"),
            text_color=Theme.TEXT
        )
        brand.pack(anchor="w", padx=18, pady=(18, 6))

        sub = ctk.CTkLabel(
            self.sidebar,
            text="Sneaker & Streetwear Resell Suite",
            font=("Arial", 12),
            text_color=Theme.MUTED
        )
        sub.pack(anchor="w", padx=18, pady=(0, 18))

        self.nav_btns["dashboard"] = self._nav_button("Dashboard", "dashboard")
        self.nav_btns["inventory"] = self._nav_button("Inventory", "inventory")
        self.nav_btns["sales"] = self._nav_button("Sales", "sales")
        self.nav_btns["analytics"] = self._nav_button("Analytics", "analytics")
        self.nav_btns["operations"] = self._nav_button("Operations", "operations")

        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color=Theme.CARD2,
            corner_radius=getattr(Theme, "RADIUS", 16)
        )
        footer.pack(side="bottom", fill="x", padx=12, pady=12)

        self.status_label = ctk.CTkLabel(
            footer,
            text="",
            font=("Arial", 12),
            text_color=Theme.MUTED,
            justify="left"
        )
        self.status_label.pack(anchor="w", padx=12, pady=10)

        self._refresh_sidebar_status()

    def _nav_button(self, title: str, name: str):
        btn = ctk.CTkButton(
            self.sidebar,
            text=title,
            height=44,
            corner_radius=14,
            fg_color=Theme.CARD2,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT,
            command=lambda: self.show_view(name),
        )
        btn.pack(fill="x", padx=16, pady=6)
        return btn

    def _build_views(self):
        self.views = {
            "dashboard": DashboardView(self.content, self.engine, self.show_view),
            "inventory": InventoryView(self.content, self.engine, self.show_view),
            "sales": SalesView(self.content, self.engine, self.show_view),
            "analytics": AnalyticsView(self.content, self.engine, self.show_view),
            "operations": OperationsView(self.content, self.engine, self.show_view),
        }

    def _refresh_sidebar_status(self):
        self.status_label.configure(
            text=f"Day: {self.engine.day}\n"
                 f"Cash: ${self.engine.cash_balance:,.2f}\n"
                 f"Last Profit: ${self.engine.last_profit:,.2f}"
        )

    def _set_active_nav(self, active_name: str):
        for name, btn in self.nav_btns.items():
            if name == active_name:
                btn.configure(
                    fg_color=Theme.ACCENT,
                    hover_color=getattr(Theme, "BTN_HOVER", Theme.BORDER)
                )
            else:
                btn.configure(
                    fg_color=Theme.CARD2,
                    hover_color=Theme.BORDER
                )

    # EVENTS

    def _on_purchase_event(self, payload):
        msg = "New purchase recorded"

        try:
            item_id = str((payload or {}).get("item_id", ""))
            qty = str((payload or {}).get("qty", ""))
            price = float((payload or {}).get("sell_price", 0))
            msg = f"Item {item_id} | Qty {qty} | ${price:,.2f}"
        except Exception:
            pass

        self.toast.show("Purchase", msg, level="success", ms=4500)

        try:
            from plyer import notification
            notification.notify(
                title="Resell OS Purchase",
                message=msg,
                app_name="Resell OS",
                timeout=5
            )
        except Exception:
            pass

    # NAVIGATION

    def show_view(self, name: str):

        if self.tutorial is not None:
            return

        if name not in self.views:
            return

        if self.current is not None:
            try:
                self.current.pack_forget()
            except Exception:
                pass

        self._set_active_nav(name)

        self.current = self.views[name]
        self.current.pack(fill="both", expand=True, padx=18, pady=18)

        if hasattr(self.current, "refresh"):
            self.current.refresh()
        if hasattr(self.current, "refresh_table"):
            self.current.refresh_table()

        self._refresh_sidebar_status()

    def run(self):
        self.root.mainloop()