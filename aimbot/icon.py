"""
A module containing logic creating the system tray icon for the
Arcane Odyssey Aimbot program--including mode selection and exit
options.
"""
from functools import partial
from pathlib import Path

from PIL import Image
from pystray import Icon, Menu, MenuItem  # type: ignore

from .config import Config
from .enums import ECrosshair, EMode

SCRIPT_DIR = Path(__file__).parent


def toggle_mode(modes: dict[EMode, bool], mode: EMode) -> None:
    """
    Toggle whether an aimbot mode is active or disabled.

    :param modes: A context of modes pointing to their activity.
    :param mode: The mode whose state to toggle.
    """
    modes[mode] = not modes[mode]


def is_mode_checked(
        _: MenuItem,
        /,
        modes: dict[EMode, bool],
        mode: EMode,
) -> bool:
    """
    Check whether a mode is currently active.

    :param modes: A context of modes pointing to their activity.
    :param mode: The mode whose state to retrieve.
    :return: Whether the mode is active or not.
    """
    return modes[mode]


def create_menu(is_ai_enabled: bool, mode_context: dict[EMode, bool]) -> Menu:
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
            action=lambda: toggle_mode(mode_context, mode),
            checked=partial(is_mode_checked, modes=mode_context, mode=mode),
        )
        for mode in (EMode.AI, EMode.CV)
    )
    if not is_ai_enabled:
        ai_item = MenuItem(
            text=EMode.AI,
            action=None,
            enabled=False,
        )
    exit_item = MenuItem(text='Quit', action=exit)
    return Menu(ai_item, cv_item, exit_item)


def create_icon(
        config: Config,
        is_ai_enabled: bool,
        mode_context: dict[EMode, bool],
):
    """
    Create a system tray icon with a menu.

    :param config: The configuration parsed by the aimbot module.
    :param is_ai_enabled: Determines whether we should disable the
                          AI toggle.
    :param mode_context: A dictionary containing the mode state.
    :return: An Icon object of an aimed crosshair with a toggle menu.
    """
    asset_dir = Path(config.runtime.asset_dir)
    return Icon(
        name=SCRIPT_DIR.parent.name,
        icon=Image.open(asset_dir / ECrosshair.AIMED),
        title='AO Aimbot',
        menu=create_menu(is_ai_enabled, mode_context),
    )
