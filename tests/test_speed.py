import subprocess

from eink_dashboard import speed


def test_parse():
    result = speed.parse('{"ping": 11, "download": 94.2, "upload": 18.7}')

    assert result == speed.Speed(download=94.2, upload=18.7, ping=11.0)


def test_measure_returns_none_when_the_tool_is_missing():
    assert speed.measure(["a-command-that-does-not-exist-anywhere"]) is None


def test_measure_returns_none_on_unreadable_output(monkeypatch):
    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout="not json", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert speed.measure(["speed-test", "-j"]) is None


def test_measure_returns_none_on_timeout(monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="speed-test", timeout=1)

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert speed.measure(["speed-test", "-j"], timeout=1) is None
