import customtkinter as ctk
from app.models.constants import PLATFORMS, CONDITIONS, ITEM_STATUS
from app.storage.csv_store import read_all
from app.ui.theme import Theme
from app.ui.modern_table import ModernTable


class InventoryView(ctk.CTkFrame):
    def __init__(self, master, engine, on_nav):
        super().__init__(master, fg_color=Theme.BG)
        self.engine = engine
        self.on_nav = on_nav

        self.selected_item_id = None

        header = ctk.CTkFrame(self, fg_color=Theme.BG)
        header.pack(fill="x", pady=(0, 12))

        title = ctk.CTkLabel(header, text="Inventory", font=("Arial", 26, "bold"), text_color=Theme.TEXT)
        title.pack(side="left")

        back = ctk.CTkButton(
            header,
            text="Dashboard",
            height=40,
            corner_radius=12,
            command=lambda: self.on_nav("dashboard")
        )
        back.pack(side="right")

        form = ctk.CTkFrame(self, fg_color=Theme.CARD, corner_radius=16)
        form.pack(fill="x", pady=(0, 12))

        self.brand = ctk.CTkEntry(form, placeholder_text="Brand")
        self.model = ctk.CTkEntry(form, placeholder_text="Model")
        self.size = ctk.CTkEntry(form, placeholder_text="Size")
        self.qty = ctk.CTkEntry(form, placeholder_text="Quantity")
        self.buy_cost = ctk.CTkEntry(form, placeholder_text="Buy Cost")
        self.target_price = ctk.CTkEntry(form, placeholder_text="Target Price")
        self.listed_price = ctk.CTkEntry(form, placeholder_text="Listed Price")

        self.condition = ctk.CTkOptionMenu(form, values=CONDITIONS)
        self.platform = ctk.CTkOptionMenu(form, values=PLATFORMS)
        self.status = ctk.CTkOptionMenu(form, values=ITEM_STATUS)

        self.brand.grid(row=0, column=0, padx=10, pady=(14, 8), sticky="ew")
        self.model.grid(row=0, column=1, padx=10, pady=(14, 8), sticky="ew")
        self.size.grid(row=0, column=2, padx=10, pady=(14, 8), sticky="ew")
        self.qty.grid(row=0, column=3, padx=10, pady=(14, 8), sticky="ew")

        self.buy_cost.grid(row=1, column=0, padx=10, pady=(0, 8), sticky="ew")
        self.target_price.grid(row=1, column=1, padx=10, pady=(0, 8), sticky="ew")
        self.listed_price.grid(row=1, column=2, padx=10, pady=(0, 8), sticky="ew")
        self.condition.grid(row=1, column=3, padx=10, pady=(0, 8), sticky="ew")

        self.platform.grid(row=2, column=0, padx=10, pady=(0, 14), sticky="ew")
        self.status.grid(row=2, column=1, padx=10, pady=(0, 14), sticky="ew")

        self.save_btn = ctk.CTkButton(
            form,
            text="Add Item",
            height=40,
            corner_radius=12,
            command=self.on_save
        )
        self.save_btn.grid(row=2, column=2, padx=10, pady=(0, 14), sticky="ew")

        self.clear_btn = ctk.CTkButton(
            form,
            text="Clear",
            height=40,
            corner_radius=12,
            fg_color=Theme.CARD2,
            hover_color=Theme.BORDER,
            command=self.clear_form
        )
        self.clear_btn.grid(row=2, column=3, padx=10, pady=(0, 14), sticky="ew")

        for i in range(4):
            form.grid_columnconfigure(i, weight=1)

        self.msg = ctk.CTkLabel(self, text="", text_color=Theme.MUTED)
        self.msg.pack(anchor="w", pady=(0, 8))

        display_cols = ["ID", "Brand", "Model", "Size", "Condition", "Qty", "Listed", "Platform", "Status"]
        widths = [110, 140, 180, 80, 120, 70, 90, 120, 90]

        self.table = ModernTable(self, columns=display_cols, column_widths=widths)
        self.table.pack(fill="both", expand=True)

        self.table.bind_select(self.on_row_selected)

        self.refresh_table()

    def refresh_table(self):
        rows = read_all("inventory")
        mapped = []
        for r in rows:
            mapped.append([
                r.get("item_id", ""),
                r.get("brand", ""),
                r.get("model", ""),
                r.get("size", ""),
                r.get("condition", ""),
                r.get("quantity", ""),
                r.get("listed_price", ""),
                r.get("platform", ""),
                r.get("status", "")
            ])
        self.table.set_rows(mapped)

    def on_row_selected(self, values):
        try:
            self.selected_item_id = str(values[0])

            self._set_entry(self.brand, values[1])
            self._set_entry(self.model, values[2])
            self._set_entry(self.size, values[3])

            self.condition.set(str(values[4]))
            self._set_entry(self.qty, values[5])

            self._set_entry(self.listed_price, values[6])

            self.platform.set(str(values[7]))
            self.status.set(str(values[8]))

            self.save_btn.configure(text="Save Changes")
            self.msg.configure(text=f"Editing: {self.selected_item_id}", text_color=Theme.MUTED)
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def on_save(self):
        try:
            brand = self.brand.get().strip()
            model = self.model.get().strip()
            size = self.size.get().strip()

            if not brand or not model or not size:
                raise ValueError("Brand, Model, Size are required")

            quantity = int(self.qty.get())
            buy_cost = float(self.buy_cost.get() or 0)
            target_price = float(self.target_price.get() or 0)
            listed_price = float(self.listed_price.get())

            if quantity < 0:
                raise ValueError("Quantity must be 0 or more")
            if buy_cost < 0 or target_price < 0 or listed_price < 0:
                raise ValueError("Prices must be non negative")

            if self.selected_item_id:
                self.engine.update_inventory_item(
                    item_id=self.selected_item_id,
                    brand=brand,
                    model=model,
                    size=size,
                    condition=self.condition.get(),
                    quantity=quantity,
                    buy_cost=buy_cost,
                    target_price=target_price,
                    listed_price=listed_price,
                    platform=self.platform.get(),
                    status=self.status.get(),
                )
                self.msg.configure(text=f"Saved: {self.selected_item_id}", text_color=Theme.SUCCESS)
            else:
                item_id = self.engine.add_inventory_item(
                    brand=brand,
                    model=model,
                    size=size,
                    condition=self.condition.get(),
                    quantity=quantity,
                    buy_cost=buy_cost,
                    target_price=target_price,
                    listed_price=listed_price,
                    platform=self.platform.get(),
                    status=self.status.get(),
                )
                self.msg.configure(text=f"Added {item_id}", text_color=Theme.SUCCESS)

            self.refresh_table()
            self.clear_form()
        except Exception as e:
            self.msg.configure(text=str(e), text_color=Theme.DANGER)

    def clear_form(self):
        self.selected_item_id = None

        self._set_entry(self.brand, "")
        self._set_entry(self.model, "")
        self._set_entry(self.size, "")
        self._set_entry(self.qty, "")
        self._set_entry(self.buy_cost, "")
        self._set_entry(self.target_price, "")
        self._set_entry(self.listed_price, "")

        if CONDITIONS:
            self.condition.set(CONDITIONS[0])
        if PLATFORMS:
            self.platform.set(PLATFORMS[0])
        if ITEM_STATUS:
            self.status.set(ITEM_STATUS[0])

        self.save_btn.configure(text="Add Item")
        self.msg.configure(text="", text_color=Theme.MUTED)

    def _set_entry(self, entry: ctk.CTkEntry, value):
        entry.delete(0, "end")
        entry.insert(0, str(value))