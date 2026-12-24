"""Bottom row: download and upload speed."""

from eink_dashboard.canvas import Canvas
from eink_dashboard.speed import Speed


def _label(value: float | None) -> str:
    return "n/a" if value is None else f"{value:g}Mbps"


def draw(canvas: Canvas, speed: Speed | None) -> None:
    canvas.icon_red("speed/odometer.jpeg", 45, (2, 128))
    canvas.icon_black("speed/download.jpeg", 25, (50, 138))
    canvas.text_black((82, 140), _label(speed.download if speed else None), canvas.small)
    canvas.icon_black("speed/upload.jpeg", 25, (160, 138))
    canvas.text_black((190, 140), _label(speed.upload if speed else None), canvas.small)
