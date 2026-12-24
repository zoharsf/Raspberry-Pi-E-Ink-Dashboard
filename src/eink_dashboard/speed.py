"""Internet speed, measured by the `speed-test` command line tool."""

import json
import logging
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Speed:
    download: float
    upload: float
    ping: float


def parse(output: str) -> Speed:
    data = json.loads(output)
    return Speed(
        download=float(data["download"]),
        upload=float(data["upload"]),
        ping=float(data["ping"]),
    )


def measure(command: Sequence[str], *, timeout: float = 180) -> Speed | None:
    """Run the speed test. Returns None when it cannot be run or its output is unusable."""
    try:
        result = subprocess.run(
            list(command), capture_output=True, text=True, timeout=timeout, check=True
        )
        return parse(result.stdout)
    except FileNotFoundError:
        log.warning("`%s` is not installed, so internet speed is not shown.", command[0])
    except subprocess.TimeoutExpired:
        log.warning("The speed test did not finish within %.0f seconds.", timeout)
    except subprocess.CalledProcessError as error:
        log.warning("The speed test failed: %s", (error.stderr or "").strip() or error)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        log.warning("The speed test returned output that could not be read.")
    return None
