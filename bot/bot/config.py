import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    timezone: str = os.getenv("TIMEZONE", "UTC")

    broker: str = "FxPro"
    platform: str = "MT5"

    symbols: tuple = (
        "EURUSD",
        "GBPUSD",
        "USDJPY",
        "AUDUSD",
        "USDCAD",
        "USDCHF",
        "NZDUSD",
        "XAUUSD",
        "XAGUSD",
        "XPTUSD",
        "XPDUSD",
        "NATGAS",
        "USOIL",
        "UKOIL",
    )

    timeframes: tuple = ("H4", "H1", "M15", "M5")

    risk_percent: float = 1.0
    max_risk_percent: float = 2.0
    min_risk_reward: float = 2.0

    scan_interval_seconds: int = 300
    candle_limit: int = 500


settings = Settings()


def validate_settings():
    if not settings.bot_token:
        raise ValueError("Не задан BOT_TOKEN")

    if settings.risk_percent > settings.max_risk_percent:
        raise ValueError("Риск превышает установленный предел")
