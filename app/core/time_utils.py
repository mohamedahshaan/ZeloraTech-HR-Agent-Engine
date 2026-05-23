# Time helper: keeps all saved timestamps in Sri Lanka local time for clear UI display.
from datetime import date, datetime
from zoneinfo import ZoneInfo

SRI_LANKA_TZ = ZoneInfo("Asia/Colombo")


def local_timestamp() -> str:
    """Return current Sri Lanka date and time for database records."""
    return datetime.now(SRI_LANKA_TZ).strftime("%Y-%m-%d %H:%M:%S")


def local_today() -> date:
    """Return today's date using Sri Lanka timezone."""
    return datetime.now(SRI_LANKA_TZ).date()
