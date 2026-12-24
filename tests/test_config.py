import pytest

from eink_dashboard import config


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("lat", "lon", "units", "LAT", "LON", "UNITS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(config, "load_dotenv", lambda *args: None)


def test_reads_coordinates_and_defaults_to_fahrenheit(monkeypatch):
    monkeypatch.setenv("lat", "40.71")
    monkeypatch.setenv("lon", "-74.01")

    result = config.load_config()

    assert (result.latitude, result.longitude) == (40.71, -74.01)
    assert result.unit_letter == "F"


def test_accepts_the_old_openweathermap_unit_names(monkeypatch):
    monkeypatch.setenv("lat", "1")
    monkeypatch.setenv("lon", "1")
    monkeypatch.setenv("units", "metric")

    assert config.load_config().unit_letter == "C"


@pytest.mark.parametrize(
    ("lat", "lon", "message"),
    [
        (None, "1", "`lat` is not set"),
        ("YOUR LATITUDE", "1", "must be a number"),
        ("91", "1", "between -90 and 90"),
        ("1", "181", "between -180 and 180"),
    ],
)
def test_rejects_bad_coordinates(monkeypatch, lat, lon, message):
    if lat is not None:
        monkeypatch.setenv("lat", lat)
    monkeypatch.setenv("lon", lon)

    with pytest.raises(config.ConfigError, match=message):
        config.load_config()
