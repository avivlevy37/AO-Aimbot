import cv2
import numpy as np
from cv2.typing import MatLike
from PIL import Image


def convert_pillow_to_opencv(pil_image: Image.Image) -> MatLike:
    pil_rgb = pil_image.convert("RGB")
    cv_rgb = np.array(pil_rgb)
    cv_bgr = cv2.cvtColor(cv_rgb, cv2.COLOR_RGB2BGR)
    return cv_bgr
