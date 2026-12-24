from datetime import date

import pytest

from eink_dashboard import weather

# A trimmed response from https://api.open-meteo.com/v1/forecast
PAYLOAD = {
    "current": {
        "temperature_2m": 60.5,
        "apparent_temperature": 50.0,
        "relative_humidity_2m": 92,
        "weather_code": 61,
        "is_day": 0,
    },
    "daily": {
        "time": ["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27"],
        "temperature_2m_max": [62.4, 52.4, 45.7, 45.7],
        "temperature_2m_min": [52.4, 32.0, 33.4, 36.4],
        "weather_code": [65, 75, 3, 73],
    },
}


def test_parse_current_conditions():
    result = weather.parse(PAYLOAD)

    assert result.description == "Rain"
    assert result.icon == "weather/10n.png"
    assert result.temperature == 60
    assert result.feels_like == 50
    assert result.humidity == 92
    assert (result.high, result.low) == (62, 52)


def test_parse_forecast_skips_today():
    result = weather.parse(PAYLOAD)

    assert [day.day for day in result.forecast] == [
        date(2026, 12, 25),
        date(2026, 12, 26),
        date(2026, 12, 27),
    ]
    assert result.forecast[0] == weather.DayForecast(
        day=date(2026, 12, 25), icon="weather/13d.png", high=52, low=32
    )


def test_parse_rejects_a_response_with_missing_fields():
    with pytest.raises(KeyError):
        weather.parse({"current": {}, "daily": {}})


def test_unknown_code_falls_back():
    assert weather.describe(1234) == "Unknown"
    assert weather.icon_for(1234) == "weather/03d.png"


def test_every_mapped_icon_exists():
    from eink_dashboard.canvas import ASSETS

    for code in weather._WMO:
        for is_day in (True, False):
            assert (ASSETS / weather.icon_for(code, is_day=is_day)).is_file()
