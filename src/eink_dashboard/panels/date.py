"""Top row: weekday in red, then the date."""

from datetime import date

from eink_dashboard.canvas import Canvas


def ordinal(day: int) -> str:
    """1 -> '1st', 2 -> '2nd', 11 -> '11th', 23 -> '23rd'."""
    if 11 <= day % 100 <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return f"{day}{suffix}"


def draw(canvas: Canvas, today: date) -> None:
    weekday = today.strftime("%A")
    canvas.text_red((2, 2), weekday, canvas.large)
    weekday_width = round(canvas.draw_red.textlength(weekday, font=canvas.large))
    canvas.text_black(
        (weekday_width + 7, 5),
        f"{today.strftime('%b')} {ordinal(today.day)} {today.year}",
        canvas.medium,
    )
