import random
from app.storage.csv_store import read_all, append_row, write_all, next_id
from app.models.constants import DEFAULT_DAILY_DEMAND_BASE, DEFAULT_FEES_RATE, DAILY_FIXED_EXPENSE
from app.services.event_bus import EventBus


class BusinessEngine:
    def __init__(self):
        self.day = 1
        self.cash_balance = 5000.0
        self.last_profit = 0.0

        self.active_effects = {}
        self.temp_effects = {}

        self.events = EventBus()

        self._load_upgrades()
        self._load_ads()

    # LOAD EFFECTS

    def _load_upgrades(self):
        self.active_effects = {}
        upgrades = read_all("upgrades")
        for u in upgrades:
            try:
                key = u.get("effect_key")
                val = float(u.get("effect_value", 0))
                self.active_effects[key] = val
            except Exception:
                pass

    def _load_ads(self):
        self.temp_effects = {}
        ads = read_all("ads")
        for a in ads:
            try:
                if a.get("status") != "Active":
                    continue
                days_left = int(float(a.get("days_left", 0)))
                if days_left <= 0:
                    continue
                key = a.get("effect_key")
                val = float(a.get("effect_value", 0))
                self.temp_effects[key] = self.temp_effects.get(key, 0.0) + val
            except Exception:
                pass

    # ADD INVENTORY ITEM

    def add_inventory_item(
        self,
        brand,
        model,
        size,
        condition,
        quantity,
        buy_cost,
        target_price,
        listed_price,
        platform,
        status,
    ):
        brand = str(brand).strip()
        model = str(model).strip()
        size = str(size).strip()

        if not brand or not model or not size:
            raise ValueError("Brand, Model, Size are required")

        try:
            quantity = int(quantity)
        except Exception:
            raise ValueError("Quantity must be a number")

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        buy_cost = float(buy_cost)
        target_price = float(target_price)
        listed_price = float(listed_price)

        if buy_cost < 0 or target_price < 0 or listed_price < 0:
            raise ValueError("Prices must be non negative")

        item_id = next_id("inventory", "item_id", "I")

        append_row("inventory", {
            "item_id": item_id,
            "brand": brand,
            "model": model,
            "size": size,
            "condition": condition,
            "quantity": quantity,
            "buy_cost": buy_cost,
            "target_price": target_price,
            "listed_price": listed_price,
            "platform": platform,
            "status": status,
        })

        return item_id

    # UPDATE INVENTORY ITEM (NEW)

    def update_inventory_item(
        self,
        item_id,
        brand,
        model,
        size,
        condition,
        quantity,
        buy_cost,
        target_price,
        listed_price,
        platform,
        status,
    ):
        item_id = str(item_id).strip()
        if not item_id:
            raise ValueError("Missing item_id")

        brand = str(brand).strip()
        model = str(model).strip()
        size = str(size).strip()

        if not brand or not model or not size:
            raise ValueError("Brand, Model, Size are required")

        try:
            quantity = int(quantity)
        except Exception:
            raise ValueError("Quantity must be a number")

        if quantity < 0:
            raise ValueError("Quantity must be 0 or more")

        buy_cost = float(buy_cost)
        target_price = float(target_price)
        listed_price = float(listed_price)

        if buy_cost < 0 or target_price < 0 or listed_price < 0:
            raise ValueError("Prices must be non negative")

        rows = read_all("inventory")
        found = False

        for r in rows:
            if str(r.get("item_id", "")).strip() == item_id:
                found = True
                r["brand"] = brand
                r["model"] = model
                r["size"] = size
                r["condition"] = condition
                r["quantity"] = str(quantity)
                r["buy_cost"] = str(buy_cost)
                r["target_price"] = str(target_price)
                r["listed_price"] = str(listed_price)
                r["platform"] = platform
                r["status"] = status
                break

        if not found:
            raise ValueError("Item not found")

        write_all("inventory", rows)
        return item_id

    # BUY UPGRADE

    def buy_upgrade(self, name, cost, effect_key, effect_value):
        if self.cash_balance < cost:
            raise ValueError("Not enough cash")

        self.cash_balance -= float(cost)

        append_row("upgrades", {
            "upgrade_id": next_id("upgrades", "upgrade_id", "U"),
            "day": self.day,
            "name": name,
            "cost": float(cost),
            "effect_key": effect_key,
            "effect_value": float(effect_value),
        })

        self._load_upgrades()

    # START AD CAMPAIGN

    def start_ad_campaign(self, name, cost, days, effect_key, effect_value):
        if self.cash_balance < cost:
            raise ValueError("Not enough cash")

        if days <= 0:
            raise ValueError("Days must be positive")

        self.cash_balance -= float(cost)

        append_row("ads", {
            "ad_id": next_id("ads", "ad_id", "A"),
            "day_started": self.day,
            "days_left": int(days),
            "name": name,
            "cost": float(cost),
            "effect_key": effect_key,
            "effect_value": float(effect_value),
            "status": "Active",
        })

        self._load_ads()

    # NEXT DAY

    def next_day(self):
        self._tick_ads()
        self._load_ads()

        revenue = self._auto_sell_from_inventory()

        fixed_expenses = DAILY_FIXED_EXPENSE - float(self.active_effects.get("expense_reduction", 0))
        if fixed_expenses < 0:
            fixed_expenses = 0.0

        profit = revenue - fixed_expenses

        self.cash_balance += profit
        self.last_profit = profit

        append_row("daily_summary", {
            "day": self.day,
            "revenue": revenue,
            "expenses": fixed_expenses,
            "profit": profit,
            "cash_balance": self.cash_balance,
            "inventory_value": 0.0,
        })

        self.day += 1

    # AUTO SELL

    def _auto_sell_from_inventory(self):
        inventory = read_all("inventory")
        revenue = 0.0

        base = DEFAULT_DAILY_DEMAND_BASE
        perm = int(self.active_effects.get("extra_demand", 0))
        temp = int(self.temp_effects.get("temp_extra_demand", 0))
        demand = max(0, base + perm + temp)

        for item in inventory:
            try:
                if item.get("status") != "Active":
                    continue

                qty = int(item.get("quantity", 0))
                if qty <= 0:
                    continue

                sell_qty = min(demand, qty)
                if sell_qty <= 0:
                    continue

                sell_price = float(item.get("listed_price", 0))

                fees_rate = float(self.active_effects.get("fees_rate", DEFAULT_FEES_RATE))
                fees_per_unit = sell_price * fees_rate
                shipping_per_unit = 5.0

                net = (sell_price - fees_per_unit - shipping_per_unit) * sell_qty
                revenue += net

                item["quantity"] = str(qty - sell_qty)

                sale_row = {
                    "sale_id": next_id("sales", "sale_id", "S"),
                    "day": self.day,
                    "item_id": item.get("item_id"),
                    "qty": sell_qty,
                    "sell_price": sell_price,
                    "platform": item.get("platform"),
                    "fees": fees_per_unit,
                    "shipping_cost": shipping_per_unit,
                    "status": "Completed",
                }
                append_row("sales", sale_row)

                self.events.emit("purchase", sale_row)

            except Exception:
                pass

        write_all("inventory", inventory)
        return revenue

    # TICK ADS

    def _tick_ads(self):
        ads = read_all("ads")
        changed = False

        for a in ads:
            try:
                if a.get("status") != "Active":
                    continue

                days_left = int(float(a.get("days_left", 0)))
                if days_left <= 0:
                    a["status"] = "Expired"
                    changed = True
                    continue

                days_left -= 1
                a["days_left"] = str(days_left)

                if days_left <= 0:
                    a["status"] = "Expired"

                changed = True
            except Exception:
                pass

        if changed:
            write_all("ads", ads)