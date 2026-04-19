"""A module containing the CrosshairFinder class helping in CV-based
crosshair detection and auto-shooting."""

import logging
import os
from math import ceil, dist
from typing import Any, NamedTuple

import cv2
import numpy as np
from cv2.typing import MatLike, Point

from .config import Config
from .enums import EAxis, EChannelBGRA, ECrosshair

AnyShape = tuple[Any, ...]
MeanBGRA = tuple[float, float, float, float]

BGRA_CHANNELS = 4
MAX_BGRA_DISTANCE = dist(
    (0, 0, 0, 0),
    (255, 255, 255, 255),
)
UINT8_MAX: np.uint8 = np.uint8(np.iinfo(np.uint8).max)


class CrosshairFinder:
    """A helper class identifying the crosshair on the screen using
    image processing."""

    def __init__(self, config: Config) -> None:
        asset_dir = config.runtime.asset_dir
        self.config: Config = config

        required_confidence = config.runtime.cv.templating.confidence
        self.required_confidence: float = required_confidence

        crosshair_path = os.path.join(
            asset_dir,
            config.runtime.cv.templating.crosshair_asset_name,
        )
        crosshair_image = cv2.imread(crosshair_path, cv2.IMREAD_UNCHANGED)
        assert crosshair_image is not None, crosshair_path
        assert crosshair_image.shape[EAxis.CHANNELS] == BGRA_CHANNELS

        gray_crosshair = cv2.cvtColor(crosshair_image, cv2.COLOR_BGRA2GRAY)
        crosshair_alpha = crosshair_image[:, :, EChannelBGRA.ALPHA]
        boolean_mask = crosshair_alpha > 0
        mask = boolean_mask.astype(np.uint8) * UINT8_MAX

        self.gray_crosshair: MatLike = gray_crosshair
        self.search_shape: tuple[int, ...] = tuple(
            ceil(2.5 * dim) for dim in gray_crosshair.shape
        )
        self.crosshair_mask: MatLike = mask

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
    def _crop(
        image: MatLike,
        center: Point,
        shape: tuple[int, ...],
    ) -> MatLike:
        center_x, center_y = center
        height, width, *_ = shape

        top = center_y - height // 2
        bottom = top + height

        left = center_x - width // 2
        right = left + width

        return image[top:bottom, left:right]

    @staticmethod
    def _get_bgra_mean_pixel(image: MatLike) -> MeanBGRA:
        flattened = image.reshape(-1, BGRA_CHANNELS)
        mean: MeanBGRA = flattened.mean(axis=0)
        return mean

    @classmethod
    def _calc_color_confidence(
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
        crosshair_type: ECrosshair,
        center_point: Point,
    ) -> float | None:
        """Find the crosshair image on the screen.

        :param image: The haystack in which to look for.
        :param crosshair_type: The type of the crosshair to find (image
            template is derived).
        :param center_point: Estimated location of the crosshair (based
            on cursor).
        :return: Where and how confident the match is--or None if not
            enough.
        """
        image = self._crop(image, center_point, self.search_shape)
        template_too_big = any(
            self.gray_crosshair.shape[axis] > image.shape[axis]
            for axis in (EAxis.Y, EAxis.X)
        )
        if template_too_big:
            logging.debug(
                "Cropped image (%s) is too small for the crosshair (%s) to"
                + " fit!",
                *(
                    "X".join(
                        str(dim) for dim in (shape[EAxis.X], shape[EAxis.Y])
                    )
                    for shape in (image.shape, self.gray_crosshair.shape)
                ),
            )
            return None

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
        crosshair_center = self.centers[crosshair_type]
        shape = crosshair_center.shape
        center = self._crop(image, center_point, shape)

        confidence = self._calc_color_confidence(
            crosshair_center,
            center,
        )
        return confidence

    def identify_crosshair(
        self,
        image: MatLike,
        center_point: Point,
    ) -> tuple[ECrosshair, float] | None:
        """Identify the crosshair in the image--among the registered
        crosshair types. It will choose the match of the highest
        confidence, but discard results with too low of a confidence--
        see the templating config.

        :param image: The image where to look.
        :param center_point: Estimated location of the crosshair (based
            on cursor).
        :return: (crosshair, confidence) of the best match
            according to above filters, or None if neither passed the
            threshold.
        """
        results = {
            crosshair: result
            for crosshair in ECrosshair
            if (
                result := self.find_crosshair(
                    image,
                    crosshair,
                    center_point,
                )
            )
            is not None
        }
        if not results:
            return None
        most_confident = max(
            results,
            key=lambda crosshair: results[crosshair],
        )
        return most_confident, results[most_confident]
