"""A module containing the CrosshairFinder class helping in CV-based
crosshair detection and auto-shooting."""

import os
from math import dist
from typing import NamedTuple, cast

import cv2
import numpy as np
from cv2.typing import MatLike, Point

from enums import EChannelBGRA
from .config import Config
from .enums import EAxis, ECrosshair

MAX_BGRA_DISTANCE = dist(
    (0, 0, 0, 0),
    (255, 255, 255, 255),
)
BGRA_CHANNELS = 4
MeanBGRA = tuple[float, float, float, float]


class CrosshairResult(NamedTuple):
    """Represents what would be returned by _find_crosshair()."""

    point: Point
    confidence: float


class CrosshairFinder:
    """A helper class identifying the crosshair on the screen using
    image processing."""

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

        gray_crosshair = cv2.cvtColor(crosshair_image, cv2.COLOR_BGRA2GRAY)
        crosshair_alpha = crosshair_image[:, :, EChannelBGRA.ALPHA]
        mask = crosshair_alpha > 0
        mask = mask.astype(np.uint8) * np.iinfo(np.uint8).max

        self.gray_crosshair = gray_crosshair
        self.crosshair_mask: MatLike = cast(MatLike, mask)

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
        height, width = template.shape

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
        bottom = top + height

        left = center_x - width // 2
        right = left + width

        return image[top:bottom, left:right]

    @staticmethod
    def _get_bgra_mean_pixel(image: MatLike) -> MeanBGRA:
        flattened = image.reshape(-1, BGRA_CHANNELS)
        mean = flattened.mean(axis=0)
        return cast(MeanBGRA, mean)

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
            self.gray_crosshair.shape[axis] > image.shape[axis]
            for axis in (EAxis.Y, EAxis.X)
        )
        assert not template_too_big

        grayscale = cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY)
        gray_match = cv2.matchTemplate(
            grayscale,
            self.gray_crosshair,
            cv2.TM_CCOEFF_NORMED,
            mask=self.crosshair_mask,
        )
        _, confidence, _, top_left = cv2.minMaxLoc(gray_match)

        if confidence < self.required_confidence:
            return None

        center_point = self._find_center_point(top_left, self.gray_crosshair)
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
    ) -> tuple[ECrosshair, CrosshairResult] | None:
        """Identify the crosshair in the image--among the registered
        crosshair types. It will choose the match of the highest
        confidence, but discard results with too low of a confidence--
        see the templating config.

        :param image: The image where to look.
        :return: (crosshair, CrosshairResult) of the best match
            according to above filters, or None if neither passed the
            threshold.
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
        return most_confident, results[most_confident]
