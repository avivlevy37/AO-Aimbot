from cv2.typing import MatLike
from PIL.Image import Image

def pillow_to_opencv(
    pil_image: Image,  # pylint: disable=unused-argument
) -> MatLike: ...
def screenshot_window(
    window_name: str,  # pylint: disable=unused-argument
) -> MatLike | None: ...
