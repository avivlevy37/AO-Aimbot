from .enums import EWindowAttr as EWindowAttr
from PIL.Image import Image as Image
from cv2.typing import MatLike as MatLike
from pygetwindow import Window as Window

def pillow_to_opencv(pil_image: Image) -> MatLike: ...
def screenshot_window(window_name: str) -> MatLike | None: ...
