# pylint: disable=unused-argument

from cv2.typing import MatLike
from PIL.Image import Image

def pillow_to_opencv(pil_image: Image) -> MatLike: ...
def screenshot_window(window_name: str) -> MatLike | None: ...
