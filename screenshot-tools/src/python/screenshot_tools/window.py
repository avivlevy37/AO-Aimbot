import logging

from pyautogui import Point
from pygetwindow import Window, getWindowsWithTitle


def get_window(window_name: str, verbose: bool = False) -> Window | None:
    windows: list[Window] = getWindowsWithTitle(window_name)
    if not windows:
        if verbose:
            logging.warning(
                "No window with title %s found!",
                repr(str(window_name)),
            )
        return None
    window, *_ = windows
    return window


def _is_on_window(point: Point, window: Window) -> bool:
    return (
        window.left <= point.x <= window.right
        and window.top <= point.y <= window.bottom
        and window.isActive
    )


def is_on_window(point: Point, window_name: str) -> bool:
    window = get_window(window_name, verbose=True)
    if window is None:
        return False
    return _is_on_window(point, window)


def rel_to_window(point: Point, window_name: str) -> Point | None:
    window = get_window(window_name, verbose=True)
    if window is None or not _is_on_window(point, window):
        return None
    x, y = point
    return Point(x - window.left, y - window.top)
