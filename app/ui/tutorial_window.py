import customtkinter as ctk
from app.ui.theme import Theme


class TutorialWindow(ctk.CTkFrame):
    def __init__(self, master, on_accept):
        super().__init__(master, fg_color=Theme.BG)
        self.on_accept = on_accept
        self.remaining = 10

        wrap = ctk.CTkFrame(self, fg_color=Theme.CARD, corner_radius=18)
        wrap.pack(fill="both", expand=True, padx=22, pady=22)

        title = ctk.CTkLabel(
            wrap,
            text="Welcome Liz",
            font=("Arial", 26, "bold"),
            text_color=Theme.TEXT
        )
        title.pack(anchor="w", padx=18, pady=(18, 6))

        subtitle = ctk.CTkLabel(
            wrap,
            text="Opening screen and brief instructions before entering the app",
            font=("Arial", 13),
            text_color=Theme.MUTED
        )
        subtitle.pack(anchor="w", padx=18, pady=(0, 14))

        body = (
            "Hello Liz,\n\n"
            "Resell OS is a management system for a sneakers and streetwear resell business.\n"
            "Its goal is to centralize inventory, sales, analytics, and daily operations in one place.\n\n"
            "What you can do here:\n"
            "• Inventory: Add, edit, and manage inventory items\n"
            "• Sales: Log sales and view history\n"
            "• Analytics: Charts and insights based on your data\n"
            "• Operations: Import/export Excel files and reports\n\n"
            "To enter the app, click the Confirm & Continue button.\n"
            "The button will activate automatically after 10 seconds."
        )

        text = ctk.CTkTextbox(wrap, height=320, corner_radius=14)
        text.pack(fill="both", expand=False, padx=18, pady=(0, 16))
        text.insert("1.0", body)
        text.configure(state="disabled")

        bottom = ctk.CTkFrame(wrap, fg_color=Theme.CARD)
        bottom.pack(fill="x", padx=18, pady=(0, 18))

        self.timer_label = ctk.CTkLabel(
            bottom,
            text="You can continue in 10 seconds…",
            font=("Arial", 12),
            text_color=Theme.MUTED
        )
        self.timer_label.pack(side="left")

        self.accept_btn = ctk.CTkButton(
            bottom,
            text="Confirm & Continue",
            height=40,
            corner_radius=12,
            fg_color=Theme.CARD2,
            hover_color=Theme.BORDER,
            text_color=Theme.MUTED,
            state="disabled",
            command=self._accept
        )
        self.accept_btn.pack(side="right")

        self._tick()

    def _tick(self):
        if self.remaining <= 0:
            self.timer_label.configure(text="You can continue now ✅", text_color=Theme.SUCCESS)
            self.accept_btn.configure(
                state="normal",
                fg_color=Theme.ACCENT,
                hover_color=getattr(Theme, "ACCENT2", Theme.ACCENT),
                text_color="#ffffff"
            )
            return

        self.timer_label.configure(text=f"You can continue in {self.remaining} seconds…", text_color=Theme.MUTED)
        self.remaining -= 1
        self.after(1000, self._tick)

    def _accept(self):
        if callable(self.on_accept):
            self.on_accept()