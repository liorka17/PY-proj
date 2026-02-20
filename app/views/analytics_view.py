import os
import customtkinter as ctk
from PIL import Image

from app.ui.theme import Theme
from app.services.analytics_service import AnalyticsService


class AnalyticsView(ctk.CTkFrame):
    def __init__(self, master, engine, on_nav):
        super().__init__(master, fg_color=Theme.BG)
        self.engine = engine
        self.on_nav = on_nav
        self.analytics = AnalyticsService()

        self._img_refs = {}

        header = ctk.CTkFrame(self, fg_color=Theme.BG)
        header.pack(fill="x", pady=(0, 14))

        title = ctk.CTkLabel(header, text="Analytics",
                             font=("Arial", 26, "bold"),
                             text_color=Theme.TEXT)
        title.pack(side="left")

        right = ctk.CTkFrame(header, fg_color=Theme.BG)
        right.pack(side="right")

        self.btn_generate = ctk.CTkButton(
            right,
            text="Generate Charts",
            height=40,
            corner_radius=12,
            command=self.generate_and_show
        )
        self.btn_generate.pack(side="left", padx=(0, 10))

        back = ctk.CTkButton(
            right,
            text="Dashboard",
            height=40,
            corner_radius=12,
            fg_color=Theme.CARD2,
            hover_color=getattr(Theme, "BORDER2", Theme.BORDER),
            command=lambda: self.on_nav("dashboard")
        )
        back.pack(side="left")

        self.status = ctk.CTkLabel(self, text="", text_color=Theme.MUTED)
        self.status.pack(anchor="w", pady=(0, 8))

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=Theme.BG)
        self.scroll.pack(fill="both", expand=True)

        self.cards = {}
        self._build_cards()

    def _build_cards(self):
        self.cards["profit"] = self._card(self.scroll, "Daily Profit Over Time")
        self.cards["expenses"] = self._card(self.scroll, "Expense Breakdown")
        self.cards["top_items"] = self._card(self.scroll, "Top Items By Units Sold")

    def _card(self, parent, title):
        card = ctk.CTkFrame(parent, fg_color=Theme.CARD, corner_radius=18)
        card.pack(fill="x", pady=10, padx=4)

        head = ctk.CTkFrame(card, fg_color=Theme.CARD)
        head.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(head, text=title,
                     font=("Arial", 14, "bold"),
                     text_color=Theme.TEXT).pack(side="left")

        img_wrap = ctk.CTkFrame(card, fg_color=Theme.CARD2, corner_radius=14)
        img_wrap.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        img_label = ctk.CTkLabel(img_wrap,
                                 text="No chart yet",
                                 text_color=Theme.MUTED)
        img_label.pack(padx=18, pady=18)

        return {"img_label": img_label}

    def refresh(self):
        self.status.configure(text="Generate charts after you have sales / expenses data.")

    def generate_and_show(self):
        self.status.configure(text="Generating charts...")
        paths = self.analytics.generate_3_charts_png()

        for key in ["profit", "expenses", "top_items"]:
            self._set_card_image(key, paths.get(key))

        self.status.configure(text="Charts generated ✓")

    def _set_card_image(self, key, path):
        if not path or not os.path.exists(path):
            self.cards[key]["img_label"].configure(
                text="Chart file not found",
                text_color=Theme.DANGER
            )
            return

        img = Image.open(path)
        target_w = 980
        scale = target_w / img.size[0]
        target_h = int(img.size[1] * scale)

        img = img.resize((target_w, target_h))

        cimg = ctk.CTkImage(
            light_image=img,
            dark_image=img,
            size=(target_w, target_h)
        )

        self._img_refs[key] = cimg
        self.cards[key]["img_label"].configure(image=cimg, text="")