from datetime import datetime, timezone
from zoneinfo import ZoneInfo



def now_local(tz_name: str = "Asia/Jerusalem") -> datetime:

    return datetime.now(ZoneInfo(tz_name))



def now_utc() -> datetime:

    return datetime.now(timezone.utc)



def now_str(tz_name: str = "Asia/Jerusalem") -> str:

    return now_local(tz_name).strftime("%Y-%m-%d %H:%M:%S")


def now_str_safe(tz_name: str = "Asia/Jerusalem") -> str:

    return now_local(tz_name).strftime("%Y-%m-%d_%H-%M-%S")


def now_iso_utc() -> str:

    return now_utc().isoformat()