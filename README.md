# Raspberry Pi E-Ink Dashboard

A tri-colour e-ink desk dashboard for a Raspberry Pi, written in Python.

<img src="docs/preview.png" alt="The dashboard layout: date, current weather, a three-day forecast and internet speed" width="528"/>

<img src="docs/desk.jpeg" alt="The dashboard on a desk" height="300"/>

> The desk photo is from 2020 and shows the Covid-19 panel that the forecast row has since replaced.

## What does it do?

The dashboard shows information that is easy to read at a glance:

- **Date**: day of the week, month, day of the month and year
- **Weather**: icon, current temperature, description, what it feels like, humidity and the range for the day
- **Forecast**: icon, high and low for the next three days
- **Internet speed**: current download and upload speeds

## Data sources

- **Weather and forecast**: [Open-Meteo](https://open-meteo.com/), which needs no account and no API key
- **Internet speed**: the [speed-test](https://github.com/sindresorhus/speed-test) command line tool, run locally
- **Date**: the local machine

## Hardware

- A Raspberry Pi. The dashboard was built on a Raspberry Pi 3 Model B.
- A [Waveshare 2.7inch e-Paper HAT (B)](https://www.waveshare.com/2.7inch-e-paper-hat-b.htm), the tri-colour version

## Software

- Python 3.11 or newer
- [Node.js](https://nodejs.org/) and the speed-test package (`npm install --global speed-test`). Without it the dashboard still runs and shows `n/a` for speed.
- SPI enabled on the Pi (`sudo raspi-config`, then Interface Options, then SPI)

The Rubik font and the Waveshare driver files (`epd2in7b.py` and `epdconfig.py`) are included in the repository, so neither needs installing.

## Install

```bash
git clone https://github.com/zoharsf/Raspberry-Pi-E-Ink-Dashboard.git
cd Raspberry-Pi-E-Ink-Dashboard
python3 -m venv .venv
.venv/bin/pip install ".[pi]"
cp .env.example .env
```

Then edit `.env`:

- `lat` and `lon`: your location in decimal degrees, used for the weather
- `units` (optional): `fahrenheit`, the default, or `celsius`

## Run

```bash
.venv/bin/eink-dashboard
```

The picture stays on the display even when the Raspberry Pi is shut down or unplugged.

To refresh it on a schedule, use crontab:

1. Run `crontab -e`
2. Add the line `*/30 * * * * cd /absolute/path/to/Raspberry-Pi-E-Ink-Dashboard && .venv/bin/eink-dashboard`
3. Save and close the editor

> `*/30 * * * *` means "run on the hour and at 30 minutes past". More examples are at [crontab.guru](https://crontab.guru/examples.html).

> The speed test takes about a minute and the display takes about 30 seconds to clear and redraw, and it flickers while it does. Refreshing more often than every few minutes is not useful.

## Try it without the hardware

`--preview` writes the dashboard to an image file and leaves the display alone, so it works on any computer:

```bash
pip install .
eink-dashboard --demo --preview preview.png      # built-in sample data
eink-dashboard --no-speed --preview preview.png  # real weather from your .env
```

## Changing it

Each row is a small module in `src/eink_dashboard/panels/`. A panel receives the canvas and draws on its black layer, its red layer or both. To show something else (a to-do list, calendar events, the song playing), add a panel and call it from `render` in `cli.py`.

The icons are from [flaticon](https://www.flaticon.com/), chosen for how they look on a low resolution e-ink display.

## Development

```bash
uv sync
uv run pytest
uv run ruff check
```

## Upgrading from the 2020 version

- The Covid-19 panel is gone. Its data source stopped updating, and the forecast row takes its place.
- Weather now comes from Open-Meteo, so `open_weather_map_api_key` is no longer used.
- Settings that lived in `Config.py` moved to `.env`.
- The entry point changed from `python3 main.py` to `eink-dashboard`. Update your crontab line.

## Future improvements

- [ ] Load weather by city name instead of `lon` and `lat`
- [ ] Graph internet speed over time
- [ ] Use the display buttons to choose what is shown
