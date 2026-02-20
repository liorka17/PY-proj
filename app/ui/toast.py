import customtkinter as ctk
from app.ui.theme import Theme


class ToastManager:
    def __init__(self, root: ctk.CTk):
        self.root = root
        self.current = None

    def show(self, title: str, message: str, level: str = "info", ms: int = 3500):
        if self.current is not None:
            try:
                self.current.destroy()
            except:
                pass
            self.current = None

        bg = Theme.CARD2
        accent = Theme.ACCENT

        if level == "success":
            accent = Theme.SUCCESS
        elif level == "danger":
            accent = Theme.DANGER
        elif level == "warn":
            accent = Theme.WARNING   # ← תיקון כאן

        box = ctk.CTkFrame(self.root, fg_color=bg, corner_radius=16)
        self.current = box

        bar = ctk.CTkFrame(box, fg_color=accent, width=6, corner_radius=16)
        bar.pack(side="left", fill="y")

        body = ctk.CTkFrame(box, fg_color=bg, corner_radius=16)
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        t = ctk.CTkLabel(body, text=title, font=("Arial", 13, "bold"), text_color=Theme.TEXT)
        t.pack(anchor="w")

        m = ctk.CTkLabel(body, text=message, font=("Arial", 12), text_color=Theme.MUTED, justify="left")
        m.pack(anchor="w", pady=(2, 0))

        self.root.update_idletasks()

        w = 360
        h = 86
        x = self.root.winfo_x() + self.root.winfo_width() - w - 20
        y = self.root.winfo_y() + 20
        box.place(x=x, y=y, width=w, height=h)

        def close():
            try:
                box.destroy()
            except:
                pass
            self.current = None

        self.root.after(ms, close)