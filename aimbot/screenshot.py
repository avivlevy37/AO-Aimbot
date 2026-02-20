"""
A module containing logic to take screenshots of a window.
"""
import cv2
import numpy as np
import pyautogui as pg
from cv2.typing import MatLike
from PIL.Image import Image
from pygetwindow import Window, getWindowsWithTitle  # type: ignore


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

    region: list[int] = []
    for attr in ('left', 'top', 'width', 'height'):
        value = getattr(window, attr)
        assert value is not None, attr
        region.append(int(value))
    left, top, width, height = region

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
