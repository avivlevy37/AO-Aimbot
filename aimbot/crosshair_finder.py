"""A module containing the CrosshairFinder class helping in CV-based
crosshair detection and auto-shooting."""

from pathlib import Path
from math import dist
from typing import Iterable, NamedTuple

import cv2
import numpy as np
from cv2.typing import MatLike, Point

from .config import Config
from .enums import EAxis, EBgraChannel, ECrosshair

BGRA_CHANNELS = len(tuple(EBgraChannel))
MAX_BGRA_DISTANCE = dist(
    (0, 0, 0, 0),
    (255, 255, 255, 255),
)


class CrosshairResult(NamedTuple):
    """Represents what would be returned by _find_crosshair()."""

    point: Point
    confidence: float
    scale: float


class CrosshairFinder:
    """A helper class identifying the crosshair on the screen using
    image processing."""

    @staticmethod
    def _get_edges(image: MatLike, config: Config) -> MatLike:
        canny_config = config.runtime.cv.canny
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(
            gray, canny_config.min_threshold, canny_config.max_threshold
        )
        return edges

    @staticmethod
    def _iter_scales(config: Config) -> np.ndarray:
        template_config = config.runtime.cv.templating
        return np.linspace(
            template_config.min_scale,
            template_config.max_scale,
            template_config.steps,
        )

    def __init__(self, config: Config) -> None:
        asset_dir = Path(config.runtime.asset_dir)
        self.config = config
        self.scaled_templates: dict[
            ECrosshair,
            dict[float, MatLike],
        ] = {}
        for crosshair in ECrosshair:
            template = cv2.imread(str(asset_dir / crosshair))
            assert template is not None
            self.scaled_templates[crosshair] = {
                scale: self._get_edges(
                    cv2.resize(
                        template,
                        dsize=None,
                        fx=scale,
                        fy=scale,
                    ),
                    config,
                )
                for scale in self._iter_scales(config)
            }

    @staticmethod
    def _find_center_point(
            top_left: Point,
            crosshair: MatLike,
    ) -> tuple[int, int]:
        top_left_x, top_left_y = top_left
        crosshair_height, crosshair_width, _ = crosshair.shape

        center_x = top_left_x + crosshair_width // 2
        center_y = top_left_y + crosshair_height // 2

        return center_x, center_y

    @staticmethod
    def _crop_match(
            image: MatLike,
            center: tuple[int, int],
            template: MatLike,
    ) -> MatLike:
        center_x, center_y = center
        height, width, _ = template.shape

        top = center_y - height // 2
        bottom = center_y + height // 2

        left = center_x - width // 2
        right = center_x + width // 2

        return image[top:bottom, left:right]

    @staticmethod
    def _get_bgra_mean_pixel(image: MatLike) -> Iterable[float]:
        return image.reshape(-1, BGRA_CHANNELS).mean(axis=0)

    @classmethod
    def _calculate_color_confidence(
            cls,
            crosshair_center: MatLike,
            detected_center: MatLike,
    ) -> float:
        center_mean = cls._get_bgra_mean_pixel(crosshair_center)
        detected_mean = cls._get_bgra_mean_pixel(detected_center)

        distance = dist(center_mean, detected_mean)

        # 0 distance means 100% confidence
        confidence = MAX_BGRA_DISTANCE - distance
        normalized_confidence = confidence / MAX_BGRA_DISTANCE
        return normalized_confidence

    def find_crosshair(
        self,
        image: MatLike,
        crosshair: ECrosshair,
    ) -> CrosshairResult | None:
        """Find the crosshair image on the screen.

        :param image: The haystack in which to look for.
        :param crosshair: The type of the crosshair to find (image
            template is derived).
        :return: _description_
        """
        edges = self._get_edges(image, self.config)

        required_confidence = self.config.runtime.cv.templating.confidence
        best_match: CrosshairResult | None = None
        for scale, template in self.scaled_templates[crosshair].items():
            too_large = any(
                template.shape[axis] > edges.shape[axis]
                for axis in (EAxis.Y, EAxis.X)
            )
            if too_large:
                continue
            current_match = cv2.matchTemplate(
                edges,
                template,
                cv2.TM_CCOEFF_NORMED,
            )
            _, max_value, _, max_location = cv2.minMaxLoc(current_match)
            if best_match is None or max_value > best_match.confidence:
                best_match = CrosshairResult(max_location, max_value, scale)
                circled = cv2.circle(
                    current_match,
                    max_location,
                    10,
                    (0, 0, 255),
                    4,
                )
                cv2.imshow("matched", circled)
                cv2.waitKey(self.config.debug.wait_key_milliseconds)
        return (
            best_match
            if best_match is not None
            and best_match.confidence >= required_confidence
            else None
        )

    def identify_crosshair(
        self,
        image: MatLike,
    ) -> tuple[ECrosshair, Point] | None:
        """Identify the crosshair in the image--among the registered
        crosshair types. It will choose the match of the highest
        confidence, but discard results with too low of a confidence--
        see the templating config.

        :param image: The image where to look.
        :return: (crosshair, location) of the best match according to
            above filters, or None if neither passed the threshold.
        """
        results = {
            crosshair: result
            for crosshair in ECrosshair
            if (result := self.find_crosshair(image, crosshair)) is not None
        }
        if not results:
            return None
        most_confident = max(
            results,
            key=lambda crosshair: results[crosshair].confidence,
        )
        return most_confident, results[most_confident].point
