"""
A module containing logic to take screenshots of a window.
"""
from enum import StrEnum, auto
from pathlib import Path

import cv2
import numpy as np
import pyautogui as pg
from cv2.typing import MatLike
from PIL.Image import Image
from pygetwindow import Window, getWindowsWithTitle  # type: ignore
from pyscreeze import Box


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


class ECrosshair(StrEnum):
    """
    An enum class containing the Arcane Odyssey crosshairs that
    are supported for detection.
    """
    AIMED = 'aimed.png'
    NEUTRAL = 'neutral.png'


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


def _find_crosshair(crosshair: ECrosshair,
                    window_name: str,
                    asset_path: Path) -> Box | None:
    """
    Look for a certain crosshair type on the screen.

    :param crosshair: The type of the crosshair to look for
                      (image name is derived from its value).
    :param window_name: The name of the window in which to look for the
                        crosshair.
    :param asset_dir: The parent directory of the crosshair file.
                      The directory must exist!
    :return: The box in which the crosshair was found, or None.
    """
    crosshair_path = asset_path / crosshair
    assert crosshair_path.is_file()
    return pg.locateOnWindow(
        image=crosshair_path,
        title=window_name,
        grayscale=False,
    )


def find_crosshairs(window_name: str,
                    asset_dir: Path) -> tuple[ECrosshair, Box] | None:
    """
    Find the crosshair on the screen.

    :param window_name: The name of the window in which to look for the
                        crosshair.
    :param asset_dir: The parent directory of the crosshair files,
                      checked to exist.
    :return: A tuple of the identified crosshair and where it was found,
             or None if neither were found.
    """
    assert asset_dir.is_dir()
    for crosshair in ECrosshair:
        box = _find_crosshair(crosshair, window_name, asset_dir)
        if box is not None:
            return (crosshair, box)
    return None
