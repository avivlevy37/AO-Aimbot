"""
A module containing logic to take screenshots of a window.
"""
from enum import StrEnum, auto

import cv2
import numpy as np
import pyautogui as pg
from cv2.typing import MatLike
from PIL.Image import Image
from pygetwindow import Window, getWindowsWithTitle  # type: ignore


class EWindowAttr(StrEnum):
    """
    An enum class that represents the window attributes that should
    be accessed to create the dimensions of a window for the sake of
    screenshots.
    """
    LEFT = auto()
    TOP = auto()
    WIDTH = auto()
    HEIGHT = auto()


def _get_window_attr(window: Window, attr: EWindowAttr) -> int:
    """
    A helper function designed to get one registered
    attribute of the window--probably one that's related to
    its dimensions.

    :param window: The window object whose attribute to fetch.
    :param attr: One of the supported window attributes.
    :raises RuntimeError: If the value of the attribute is blank.
    :return: The value of the attribute, cast to an integer.
    """
    value: int | float | None = getattr(window, attr)
    if value is None:
        raise RuntimeError('This attrbute seems to be empty')
    return int(value)


def screenshot_window(window_name: str) -> Image | None:
    """
    Takes a screenshot of a window.
    
    :param window_name: The name of the window to screenshot.
    :return: The screenshot image, or None if the window was not found.
    """
    windows: list[Window] = (  # type: ignore
        getWindowsWithTitle(window_name)
    )
    if not windows:
        return None
    window, *_ = windows

    left = _get_window_attr(window, EWindowAttr.LEFT)
    top = _get_window_attr(window, EWindowAttr.TOP)
    width = _get_window_attr(window, EWindowAttr.WIDTH)
    height = _get_window_attr(window, EWindowAttr.HEIGHT)

    screenshot = pg.screenshot(region=(left, top, width, height))
    return screenshot


def pillow_to_opencv(pil_image: Image) -> MatLike:
    """
    Convert a PIL.Image.Image image object to an OpenCV-supported
    format.

    :param pil_image: An image in Pillow's format.
    :return: The same image in OpenCV's format.
    """
    pil_image = pil_image.convert('RGB')
    image = np.array(pil_image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return image
