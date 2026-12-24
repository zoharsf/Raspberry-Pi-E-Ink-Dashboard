"""Command line entry point: gather the data, draw it, send it to the display."""

import argparse
import logging
import time
from collections.abc import Callable
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

import requests

from eink_dashboard import display, speed, weather
from eink_dashboard.canvas import Canvas
from eink_dashboard.config import Config, ConfigError, load_config
from eink_dashboard.panels import date as date_panel
from eink_dashboard.panels import speed as speed_panel
from eink_dashboard.panels import weather as weather_panel

log = logging.getLogger("eink_dashboard")


@contextmanager
def timed(step: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        log.info("%s took %.1f seconds", step, time.perf_counter() - start)


def demo_weather(today: date) -> weather.Weather:
    """Fixed sample values, so the layout can be tried with no network and no display."""
    icons = ("weather/10d.png", "weather/03d.png", "weather/01d.png")
    return weather.Weather(
        description="Clouds",
        icon="weather/04d.png",
        temperature=68,
        feels_like=66,
        humidity=54,
        high=72,
        low=59,
        forecast=tuple(
            weather.DayForecast(today + timedelta(days=n + 1), icon, 70 - 3 * n, 57 - 2 * n)
            for n, icon in enumerate(icons)
        ),
    )


def render(
    config: Config,
    *,
    today: date,
    get_weather: Callable[[], weather.Weather],
    get_speed: Callable[[], speed.Speed | None],
) -> Canvas:
    canvas = Canvas()
    date_panel.draw(canvas, today)

    with timed("Weather"):
        try:
            weather_panel.draw(canvas, get_weather(), config.unit_letter)
        except (requests.RequestException, KeyError, ValueError) as error:
            log.warning("Weather could not be loaded: %s", error)
            weather_panel.draw_unavailable(canvas)

    with timed("Speed test"):
        speed_panel.draw(canvas, get_speed())

    return canvas


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eink-dashboard",
        description="Draw the date, weather and internet speed on a Waveshare 2.7 inch "
        "tri-colour e-ink display.",
    )
    parser.add_argument(
        "--preview",
        type=Path,
        metavar="FILE",
        help="write the dashboard to an image file and leave the display alone",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="use built-in sample data: no network, no speed test, no .env needed",
    )
    parser.add_argument("--no-speed", action="store_true", help="skip the speed test")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    today = date.today()

    if args.demo:
        config = Config(latitude=0, longitude=0)
        canvas = render(
            config,
            today=today,
            get_weather=lambda: demo_weather(today),
            get_speed=lambda: speed.Speed(download=94.2, upload=18.7, ping=11),
        )
    else:
        try:
            config = load_config()
        except ConfigError as error:
            log.error("%s", error)
            return 2
        canvas = render(
            config,
            today=today,
            get_weather=lambda: weather.fetch(config),
            get_speed=lambda: None if args.no_speed else speed.measure(config.speed_test_command),
        )

    if args.preview:
        canvas.preview().save(args.preview)
        log.info("Wrote %s", args.preview)
        return 0

    with timed("Display refresh"):
        display.show(canvas)
    return 0
