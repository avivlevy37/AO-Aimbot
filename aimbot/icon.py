"""A module containing logic creating the system tray icon for the
Arcane Odyssey Aimbot program--including mode selection and exit
options."""

import os
from pathlib import Path

from PIL import Image
from pystray import Icon, Menu, MenuItem

from .context import Context
from .enums import EAbility, EMode

SCRIPT_DIR = Path(__file__).parent


def create_menu(context: Context, is_ai_supported: bool) -> Menu:
    """Create a menu for the system tray icon, containing the different
    detection modes.

    :param context: The runtime data of the program.
    :param is_ai_supported: Whether to enable or disable the AI mode
        toggle.
    :return: A Menu object containing the different interactable items.
    """
    ai_item, cv_item = (
        MenuItem(
            text=desc,
            action=lambda _: context.toggle_mode(mode),
            checked=lambda _: context.modes[mode],
        )
        for mode, desc in {
            EMode.AI: str(EMode.AI),
            EMode.CV: "Enable",
        }.items()
    )
    if not is_ai_supported:
        ai_item = MenuItem(
            text=EMode.AI,
            action=None,
            enabled=False,
        )
    ability_items = (
        MenuItem(
            text=str(ability).upper(),
            action=lambda _: context.toggle_ability(ability),
            checked=lambda _: context.enabled_abilities[ability],
            enabled=lambda _: context.modes[EMode.CV],
        )
        for ability in EAbility
    )
    return Menu(
        ai_item,
        MenuItem(
            text=EMode.CV,
            action=Menu(
                cv_item,
                Menu.SEPARATOR,
                *ability_items,
            ),
        ),
        Menu.SEPARATOR,
        MenuItem(
            text="Quit",
            action=lambda _: context.events.stop.set(),
        ),
    )


def create_icon(context: Context, is_ai_supported: bool) -> Icon:
    """Create a system tray icon with a menu.

    :param context: The runtime data of the program.
    :param is_ai_supported: Whether to enable or disable the AI mode
        toggle.
    :return: An Icon object of an aimed crosshair with a toggle menu.
    """
    asset_dir = context.config.runtime.asset_dir
    icon_asset = context.config.runtime.icon_asset
    icon_path = os.path.join(asset_dir, icon_asset)
    return Icon(
        name=SCRIPT_DIR.parent.name,
        icon=Image.open(icon_path),
        title="AO Aimbot",
        menu=create_menu(context, is_ai_supported),
    )
