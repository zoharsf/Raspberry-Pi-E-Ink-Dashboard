"""Sends a canvas to the Waveshare 2.7 inch tri-colour display."""

from eink_dashboard.canvas import Canvas


def show(canvas: Canvas) -> None:
    # Imported here because the driver needs SPI and GPIO, which exist only on the Pi.
    from eink_dashboard.vendor import epd2in7b

    epd = epd2in7b.EPD()
    epd.init()
    epd.Clear()
    epd.display(epd.getbuffer(canvas.black), epd.getbuffer(canvas.red))
