from datetime import date

import requests

from eink_dashboard import cli, speed
from eink_dashboard.canvas import HEIGHT, WIDTH
from eink_dashboard.config import Config

TODAY = date(2026, 12, 24)
CONFIG = Config(latitude=0, longitude=0)

DATE_ROW = (0, 0, WIDTH, 30)
WEATHER_ROW = (0, 30, WIDTH, 78)
FORECAST_ROW = (0, 78, WIDTH, 126)
SPEED_ROW = (0, 126, WIDTH, HEIGHT)


def ink(image, box):
    """Number of inked pixels inside a box of a one-bit layer."""
    return image.crop(box).histogram()[0]


def test_render_draws_every_row_on_both_layers():
    canvas = cli.render(
        CONFIG,
        today=TODAY,
        get_weather=lambda: cli.demo_weather(TODAY),
        get_speed=lambda: speed.Speed(download=94.2, upload=18.7, ping=11),
    )

    assert canvas.black.size == canvas.red.size == (WIDTH, HEIGHT)
    for name, box in {"date": DATE_ROW, "weather": WEATHER_ROW, "speed": SPEED_ROW}.items():
        assert ink(canvas.black, box) > 0, f"nothing black in the {name} row"
        assert ink(canvas.red, box) > 0, f"nothing red in the {name} row"
    assert ink(canvas.black, FORECAST_ROW) > 0, "no forecast row"


def test_render_survives_a_weather_failure_and_a_missing_speed_test():
    def failing_weather():
        raise requests.ConnectionError("no network")

    canvas = cli.render(CONFIG, today=TODAY, get_weather=failing_weather, get_speed=lambda: None)

    assert ink(canvas.black, WEATHER_ROW) > 0  # the "Weather unavailable" notice
    assert ink(canvas.black, FORECAST_ROW) == 0  # no forecast without weather
    assert ink(canvas.black, SPEED_ROW) > 0  # speed row still drawn, with n/a


def test_demo_preview_writes_an_image(tmp_path):
    target = tmp_path / "preview.png"

    assert cli.main(["--demo", "--preview", str(target)]) == 0
    assert target.stat().st_size > 0
