import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.storage.csv_store import read_all
from app.ui.theme import Theme


class AnalyticsService:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.exports_dir = os.path.join(base_dir, "exports")
        os.makedirs(self.exports_dir, exist_ok=True)

    # -------------------------
    # SAFE NUMERIC
    # -------------------------

    def _num(self, x):
        try:
            return float(x)
        except:
            return 0.0

    def _df(self, name: str):
        rows = read_all(name)
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)

    # -------------------------
    # STYLE
    # -------------------------

    def _style(self, fig, ax, title):
        fig.patch.set_alpha(0.0)
        ax.set_facecolor(Theme.CARD)

        ax.set_title(title, color=Theme.TEXT, fontsize=14, fontweight="bold")
        ax.tick_params(colors=Theme.MUTED)

        for spine in ax.spines.values():
            spine.set_color(Theme.BORDER)

        ax.grid(True, alpha=0.15)
        ax.set_axisbelow(True)

    def _save(self, fig, filename):
        path = os.path.join(self.exports_dir, filename)
        fig.savefig(path, dpi=160, bbox_inches="tight", transparent=True)
        plt.close(fig)
        return path

    # -------------------------
    # MAIN
    # -------------------------

    def generate_3_charts_png(self):
        return {
            "profit": self._chart_profit(),
            "expenses": self._chart_expenses(),
            "top_items": self._chart_top_items()
        }

    # -------------------------
    # PROFIT OVER TIME
    # -------------------------

    def _chart_profit(self):
        df = self._df("daily_summary")
        fig, ax = plt.subplots(figsize=(10, 4))
        self._style(fig, ax, "Daily Profit Over Time")

        if df.empty or "day" not in df.columns or "profit" not in df.columns:
            ax.text(0.5, 0.5, "No daily summary data",
                    ha="center", va="center", color=Theme.MUTED)
            ax.set_xticks([])
            ax.set_yticks([])
            return self._save(fig, "chart_profit.png")

        df["day"] = df["day"].apply(self._num)
        df["profit"] = df["profit"].apply(self._num)
        df = df.sort_values("day")

        ax.plot(df["day"], df["profit"], linewidth=2.5)
        ax.fill_between(df["day"], df["profit"], 0, alpha=0.1)

        ax.set_xlabel("Day", color=Theme.MUTED)
        ax.set_ylabel("Profit", color=Theme.MUTED)

        return self._save(fig, "chart_profit.png")

    # -------------------------
    # EXPENSE BREAKDOWN
    # -------------------------

    def _chart_expenses(self):
        expenses_df = self._df("expenses")
        sales_df = self._df("sales")

        fixed = 0
        fees = 0
        shipping = 0

        if not expenses_df.empty and "amount" in expenses_df.columns:
            fixed = expenses_df["amount"].apply(self._num).sum()

        if not sales_df.empty:
            if "fees" in sales_df.columns:
                fees = sales_df["fees"].apply(self._num).sum()
            if "shipping_cost" in sales_df.columns:
                shipping = sales_df["shipping_cost"].apply(self._num).sum()

        labels = []
        values = []

        if fixed > 0:
            labels.append("Fixed")
            values.append(fixed)
        if fees > 0:
            labels.append("Fees")
            values.append(fees)
        if shipping > 0:
            labels.append("Shipping")
            values.append(shipping)

        fig, ax = plt.subplots(figsize=(6, 4))
        self._style(fig, ax, "Expense Breakdown")

        if not values:
            ax.text(0.5, 0.5, "No expense data",
                    ha="center", va="center", color=Theme.MUTED)
            ax.set_xticks([])
            ax.set_yticks([])
            return self._save(fig, "chart_expenses.png")

        ax.pie(values, startangle=90)
        ax.legend(labels, loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)

        return self._save(fig, "chart_expenses.png")

    # -------------------------
    # TOP ITEMS
    # -------------------------

    def _chart_top_items(self):
        df = self._df("sales")

        fig, ax = plt.subplots(figsize=(10, 4))
        self._style(fig, ax, "Top Items By Units Sold")

        if df.empty or "item_id" not in df.columns or "qty" not in df.columns:
            ax.text(0.5, 0.5, "No sales data",
                    ha="center", va="center", color=Theme.MUTED)
            ax.set_xticks([])
            ax.set_yticks([])
            return self._save(fig, "chart_top_items.png")

        df["qty"] = df["qty"].apply(self._num)
        grp = df.groupby("item_id")["qty"].sum().sort_values(ascending=False).head(8)

        ax.bar(grp.index.astype(str), grp.values)
        ax.set_xlabel("Item ID", color=Theme.MUTED)
        ax.set_ylabel("Units", color=Theme.MUTED)

        return self._save(fig, "chart_top_items.png")