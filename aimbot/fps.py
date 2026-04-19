from time import sleep

from .context import Context


def print_fps(context: Context) -> None:
    while True:
        sleep(1)
        # Don't monitor when processing is disabled
        if not any(context.modes.values()):
            context.events.mode_set.wait()
            continue
        print(f"FPS: {context.fps}")
        context.fps = 0
