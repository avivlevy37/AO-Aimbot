"""This module includes some debugging utilities."""

import logging
from pathlib import Path
from typing import Iterable

import cv2
from cv2.typing import MatLike
from ultralytics.engine.results import Results

from .context import Context
from .crosshair_finder import CrosshairResult
from .enums import EClass, ECrosshair, EWindowName

ESCAPE = 27
STOP_KEYS = {ESCAPE, ord("q")}

DEBUG_WINDOWS = (EWindowName.TEMPLATE_MATCHES, EWindowName.MODEL_MATCHES)

AIMED_COLOR = (0, 0, 255)
NEUTRAL_COLOR = (255, 128, 0)

CROSSHAIR_TO_COLOR = {
    ECrosshair.NEUTRAL: NEUTRAL_COLOR,
    ECrosshair.AIMED: AIMED_COLOR,
}


def should_close(key: int, window_names: Iterable[EWindowName]) -> bool:
    """Check whether the user has interacted with OpenCV's debugging
    windows in a way that indicates that the program should be
    terminated.

    :param key: The key returned by cv2.waitKey().
    :param window_names: A subset of the registered windows that should
        be tested for having been closed.
    :return: Whether the user has indicated that they would like to
        close the program.
    """
    return key & 0xFF in STOP_KEYS or any(
        cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1
        for window in window_names
    )


def show_model_matches(
    context: Context,
    screenshot: MatLike,
    results: list[Results] | None,
) -> None:
    """Shows rectangles around humanoid matches to the user. Will update
    context to stop running, see should_close().

    :param context: The runtime data of the program.
    :param screenshot: The screenshot frame.
    :param results: The detection results as yielded by the model.
    """
    if results is None:
        return
    for det in results:
        if det.boxes is None:
            continue
        labels = det.names

        for box, cls in zip(det.boxes.xyxy, det.boxes.cls):
            if labels[int(cls)] != EClass.HUMANOID:
                continue
            xyxy = tuple(int(coordinate) for coordinate in box)
            x1, y1, x2, y2 = xyxy
            logging.debug("Found person: (%d, %d)-(%d, %d)", *xyxy)

            screenshot = cv2.rectangle(
                screenshot,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
            )
    cv2.imshow(EWindowName.MODEL_MATCHES, screenshot)
    key = cv2.waitKey(context.config.debug.wait_key_milliseconds)
    context.should_close = should_close(key, DEBUG_WINDOWS)


def show_template_matches(
    context: Context,
    screenshot: MatLike,
    match: tuple[ECrosshair, CrosshairResult] | None,
) -> None:
    """Display where the crosshair was found using CV and template
    matching. Will update context to stop running, see should_close()

    :param context: The runtime data of the program.
    :param screenshot: The most recent screenshot that was processed.
    :param match: The result as returned by
        CrosshairFinder.identify_crosshair().
    """
    if match is not None:
        crosshair, result = match
        crosshair_name = Path(crosshair).stem
        logging.debug(
            "Found %s crosshair at: %s",
            crosshair_name,
            result.point,
        )
        screenshot = cv2.circle(
            screenshot,
            result.point,
            16,
            CROSSHAIR_TO_COLOR[crosshair],
            2,
        )
        x, y = result.point
        y += 18
        cv2.putText(
            screenshot,
            str(result.confidence),
            (x, y),
            cv2.FONT_HERSHEY_PLAIN,
            1.0,
            (0, 0, 0),
            4,
            cv2.LINE_AA,
        )
    cv2.imshow(EWindowName.TEMPLATE_MATCHES, screenshot)
    key = cv2.waitKey(context.config.debug.wait_key_milliseconds)
    context.should_close = should_close(key, DEBUG_WINDOWS)
