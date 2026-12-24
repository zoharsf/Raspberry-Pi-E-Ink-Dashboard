"""Second row: current conditions. Third row: the next three days."""

from eink_dashboard.canvas import Canvas
from eink_dashboard.weather import Weather

_FORECAST_COLUMNS = (2, 90, 178)


def draw(canvas: Canvas, weather: Weather, unit_letter: str) -> None:
    canvas.icon_red(weather.icon, 45, (2, 32))
    canvas.text_red((50, 32), f"{weather.temperature}º{unit_letter}", canvas.medium)
    canvas.text_red((50, 52), weather.description, canvas.medium)
    canvas.text_black(
        (112, 32),
        f"Feels like {weather.feels_like}º\nHumidity {weather.humidity}%",
        canvas.small,
    )
    canvas.text_black((202, 32), f"Day {weather.high}º\nNight {weather.low}º", canvas.small)

    for x, day in zip(_FORECAST_COLUMNS, weather.forecast, strict=False):
        canvas.icon_black(day.icon, 28, (x, 88))
        canvas.text_red((x + 32, 82), day.day.strftime("%a"), canvas.small)
        canvas.text_black((x + 32, 100), f"{day.high}º/{day.low}º", canvas.small)


def draw_unavailable(canvas: Canvas) -> None:
    canvas.text_black((2, 50), "Weather unavailable", canvas.medium)
