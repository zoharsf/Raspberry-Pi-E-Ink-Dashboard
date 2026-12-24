"""Current weather and a short forecast from Open-Meteo (no API key needed)."""

from dataclasses import dataclass
from datetime import date

import requests

from eink_dashboard.config import Config

API_URL = "https://api.open-meteo.com/v1/forecast"
FORECAST_DAYS = 3

# WMO weather code -> (short description, icon file prefix in assets/weather).
_WMO = {
    0: ("Clear", "01"),
    1: ("Clear", "02"),
    2: ("Clouds", "03"),
    3: ("Clouds", "04"),
    45: ("Fog", "50"),
    48: ("Fog", "50"),
    51: ("Drizzle", "09"),
    53: ("Drizzle", "09"),
    55: ("Drizzle", "09"),
    56: ("Drizzle", "09"),
    57: ("Drizzle", "09"),
    61: ("Rain", "10"),
    63: ("Rain", "10"),
    65: ("Rain", "10"),
    66: ("Rain", "10"),
    67: ("Rain", "10"),
    71: ("Snow", "13"),
    73: ("Snow", "13"),
    75: ("Snow", "13"),
    77: ("Snow", "13"),
    80: ("Rain", "09"),
    81: ("Rain", "09"),
    82: ("Rain", "09"),
    85: ("Snow", "13"),
    86: ("Snow", "13"),
    95: ("Storm", "11"),
    96: ("Storm", "11"),
    99: ("Storm", "11"),
}
_UNKNOWN = ("Unknown", "03")


@dataclass(frozen=True)
class DayForecast:
    day: date
    icon: str
    high: int
    low: int


@dataclass(frozen=True)
class Weather:
    description: str
    icon: str
    temperature: int
    feels_like: int
    humidity: int
    high: int
    low: int
    forecast: tuple[DayForecast, ...]


def describe(code: int) -> str:
    return _WMO.get(code, _UNKNOWN)[0]


def icon_for(code: int, *, is_day: bool = True) -> str:
    prefix = _WMO.get(code, _UNKNOWN)[1]
    return f"weather/{prefix}{'d' if is_day else 'n'}.png"


def parse(payload: dict) -> Weather:
    """Turn an Open-Meteo response into the values the dashboard shows."""
    current = payload["current"]
    daily = payload["daily"]
    days = [
        DayForecast(
            day=date.fromisoformat(day),
            icon=icon_for(code),
            high=round(high),
            low=round(low),
        )
        for day, code, high, low in zip(
            daily["time"],
            daily["weather_code"],
            daily["temperature_2m_max"],
            daily["temperature_2m_min"],
            strict=True,
        )
    ]
    today, *upcoming = days
    return Weather(
        description=describe(current["weather_code"]),
        icon=icon_for(current["weather_code"], is_day=bool(current["is_day"])),
        temperature=round(current["temperature_2m"]),
        feels_like=round(current["apparent_temperature"]),
        humidity=round(current["relative_humidity_2m"]),
        high=today.high,
        low=today.low,
        forecast=tuple(upcoming[:FORECAST_DAYS]),
    )


def fetch(config: Config, *, timeout: float = 20) -> Weather:
    response = requests.get(
        API_URL,
        params={
            "latitude": config.latitude,
            "longitude": config.longitude,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
            "weather_code,is_day",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            "temperature_unit": config.temperature_unit,
            "timezone": "auto",
            "forecast_days": FORECAST_DAYS + 1,
        },
        timeout=timeout,
    )
    response.raise_for_status()
    return parse(response.json())
