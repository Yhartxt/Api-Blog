"""'Hoy' en la zona del autor. Chiapas es UTC-6 todo el año."""
from datetime import date, datetime, timedelta, timezone

ZONA = timezone(timedelta(hours=-6))


def hoy() -> date:
    return datetime.now(ZONA).date()


def mes_actual() -> str:
    return hoy().strftime("%Y-%m")
