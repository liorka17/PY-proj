import customtkinter as ctk


class Theme:
    APP_TITLE = "Resell OS"

    BG = "#060B1A"
    BG2 = "#0A1333"

    CARD = "#0B1226"
    CARD2 = "#101B3A"

    BORDER = "#1C2A55"
    BORDER2 = "#263A73"

    TEXT = "#EAF0FF"
    MUTED = "#9FB0D0"

    ACCENT = "#4F8CFF"
    ACCENT2 = "#7C5CFF"

    SUCCESS = "#22C55E"
    WARNING = "#F59E0B"
    DANGER = "#EF4444"

    SIDEBAR = "#081026"
    SIDEBAR_ITEM = "#0B1633"
    SIDEBAR_ACTIVE = "#122A55"

    BTN_HOVER = "#263A73"

    RADIUS = 18


def apply_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")