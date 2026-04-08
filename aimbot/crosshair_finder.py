"""A module containing the CrosshairFinder class helping in CV-based
crosshair detection and auto-shooting."""

import os
from math import dist
from typing import Iterable, NamedTuple

import cv2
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

    def __init__(self, config: Config) -> None:
        asset_dir = config.runtime.asset_dir
        self.config = config
        self.required_confidence = config.runtime.cv.templating.confidence

        crosshair_path = os.path.join(
            asset_dir,
            config.runtime.cv.templating.crosshair_asset_name,
        )
        crosshair_image = cv2.imread(crosshair_path, cv2.IMREAD_UNCHANGED)
        assert crosshair_image is not None, crosshair_path
        assert crosshair_image.shape[EAxis.CHANNELS] == BGRA_CHANNELS

        self.crosshair_image = crosshair_image

        self.centers: dict[ECrosshair, MatLike] = {}
        for crosshair in ECrosshair:
            template_path = os.path.join(asset_dir, crosshair)
            template_image = cv2.imread(template_path, cv2.IMREAD_UNCHANGED)
            assert template_image is not None, template_path
            assert template_image.shape[EAxis.CHANNELS] == BGRA_CHANNELS

            self.centers[crosshair] = template_image

    @staticmethod
    def _find_center_point(
            top_left: Point,
            template: MatLike,
    ) -> tuple[int, int]:
        top_left_x, top_left_y = top_left
        height, width, _ = template.shape

        center_x = top_left_x + width // 2
        center_y = top_left_y + height // 2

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
        template_too_big = any(
            self.crosshair_image.shape[axis] > image.shape[axis]
            for axis in (EAxis.Y, EAxis.X)
        )
        assert not template_too_big

        colored_match = cv2.matchTemplate(
            image,
            self.crosshair_image,
            cv2.TM_CCOEFF_NORMED,
        )
        _, confidence, _, top_left = cv2.minMaxLoc(colored_match)

        if confidence < self.required_confidence:
            return None

        center_point = self._find_center_point(top_left, self.crosshair_image)
        crosshair_center = self.centers[crosshair]
        detected_center = self._crop_match(
            image,
            center_point,
            crosshair_center,
        )
        confidence = self._calculate_color_confidence(
            crosshair_center,
            detected_center,
        )
        return CrosshairResult(center_point, confidence)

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
