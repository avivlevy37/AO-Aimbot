"""
A module containing logic creating the system tray icon for the
Arcane Odyssey Aimbot program--including mode selection and exit
options.
"""
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from typing import Generator

from PIL import Image
from pystray import Icon, Menu, MenuItem  # type: ignore

from .context import Context
from .enums import ECrosshair, EMode

SCRIPT_DIR = Path(__file__).parent


def _toggle_mode(
        *_,
        context: Context,
        mode: EMode,
) -> None:
    """
    Toggle whether an aimbot mode is active or disabled.

    :param mode_context: A context of modes pointing to their activity.
    :param mode: The mode whose state to toggle.
    """
    context.modes[mode] = not context.modes[mode]


def _is_mode_checked(
        *_,
        context: Context,
        mode: EMode,
) -> bool:
    """
    Check whether a mode is currently active.

    :param modes: A context of modes pointing to their activity.
    :param mode: The mode whose state to retrieve.
    :return: Whether the mode is active or not.
    """
    return context.modes[mode]


def _quit(*_, context: Context) -> None:
    """
    Mark in the context that the program should be terminated.

    :param context: An object containing the runtime data of
                    the program.
    """
    context.should_close = True


def create_menu(context: Context) -> Menu:
    """
    Create a menu for the system tray icon, containing the
    different detection modes.

    :param is_ai_enabled: Determines whether we should disable the
                          AI toggle.
    :param mode_context: A dictionary containing the mode state.
    :return: A Menu object containing the different interactable
             items.
    """
    ai_item, cv_item = (
        MenuItem(
            text=mode,
            action=partial(_toggle_mode, context=context, mode=mode),
            checked=partial(_is_mode_checked, context=context, mode=mode),
        )
        for mode in (EMode.AI, EMode.CV)
    )
    if not context.is_ai_enabled:
        ai_item = MenuItem(
            text=EMode.AI,
            action=None,
            enabled=False,
        )
    exit_item = MenuItem(text='Quit', action=partial(_quit, context=context))
    return Menu(ai_item, cv_item, exit_item)


def create_icon(context: Context):
    """
    Create a system tray icon with a menu.

    :param context: The runtime data of the program.
    :return: An Icon object of an aimed crosshair with a toggle menu.
    """
    asset_dir = Path(context.config.runtime.asset_dir)
    return Icon(
        name=SCRIPT_DIR.parent.name,
        icon=Image.open(asset_dir / ECrosshair.AIMED),
        title='AO Aimbot',
        menu=create_menu(context),
    )


@contextmanager
def hold_icon(context: Context) -> Generator[None, None, None]:
    """
    A context manager in whose scope the icon will appear.

    :param context: The program runtime data with which to
                    create the icon.
    :see: create_icon
    """
    icon = create_icon(context)
    try:
        icon.run_detached()  # type: ignore
        yield
    finally:
        icon.stop()
