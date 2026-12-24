"""Settings read from the environment or a `.env` file."""

import os
from dataclasses import dataclass

from dotenv import find_dotenv, load_dotenv

# The original version of this dashboard used OpenWeatherMap's names for units.
_UNIT_ALIASES = {
    "fahrenheit": "fahrenheit",
    "imperial": "fahrenheit",
    "f": "fahrenheit",
    "celsius": "celsius",
    "metric": "celsius",
    "c": "celsius",
}


class ConfigError(ValueError):
    """A setting is missing or cannot be used."""


@dataclass(frozen=True)
class Config:
    latitude: float
    longitude: float
    temperature_unit: str = "fahrenheit"
    speed_test_command: tuple[str, ...] = ("speed-test", "-j")

    @property
    def unit_letter(self) -> str:
        return "F" if self.temperature_unit == "fahrenheit" else "C"


def _coordinate(name: str, limit: float) -> float:
    raw = os.environ.get(name) or os.environ.get(name.upper())
    if not raw:
        raise ConfigError(f"`{name}` is not set. Copy .env.example to .env and fill it in.")
    try:
        value = float(raw)
    except ValueError:
        raise ConfigError(f"`{name}` must be a number in decimal degrees, got {raw!r}.") from None
    if abs(value) > limit:
        raise ConfigError(f"`{name}` must be between {-limit:g} and {limit:g}, got {value:g}.")
    return value


def load_config() -> Config:
    # Look for .env from the folder the command is run in, not from where the package is installed.
    load_dotenv(find_dotenv(usecwd=True))
    raw_unit = (os.environ.get("units") or os.environ.get("UNITS") or "fahrenheit").lower()
    if raw_unit not in _UNIT_ALIASES:
        raise ConfigError(f"`units` must be fahrenheit or celsius, got {raw_unit!r}.")
    return Config(
        latitude=_coordinate("lat", 90),
        longitude=_coordinate("lon", 180),
        temperature_unit=_UNIT_ALIASES[raw_unit],
    )
