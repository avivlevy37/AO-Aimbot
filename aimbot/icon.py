"""A module containing logic creating the system tray icon for the
Arcane Odyssey Aimbot program--including mode selection and exit
options."""

import os
from functools import partial
from pathlib import Path
from typing import Any

from PIL import Image
from pystray import Icon, Menu, MenuItem

from .context import Context
from .enums import EAbility, EMode

SCRIPT_DIR = Path(__file__).parent


def _toggle_mode(
    *_: tuple[Any, ...],
    context: Context,
    mode: EMode,
) -> None:
    """Toggle whether an aimbot mode is active or disabled.

    :param mode_context: A context of modes pointing to their activity.
    :param mode: The mode whose state to toggle.
    """
    context.modes[mode] = not context.modes[mode]
    if any(context.modes.values()):
        context.events.mode_set.set()


def _is_mode_checked(
    *_: tuple[Any, ...],
    context: Context,
    mode: EMode,
) -> bool:
    """Check whether a mode is currently active.

    :param modes: A context of modes pointing to their activity.
    :param mode: The mode whose state to retrieve.
    :return: Whether the mode is active or not.
    """
    return context.modes[mode]


def _toggle_ability(
    *_: tuple[Any, ...],
    context: Context,
    ability: EAbility,
) -> None:
    is_enabled = context.enabled_abilities[ability]
    context.enabled_abilities[ability] = not is_enabled


def _is_ability_checked(
    *_: tuple[Any, ...],
    context: Context,
    ability: EAbility,
) -> bool:
    return context.enabled_abilities[ability]


def _quit(*_: tuple[Any, ...], context: Context) -> None:
    """Mark in the context that the program should be terminated.

    :param context: An object containing the runtime data of the
        program.
    """
    context.events.stop.set()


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
            action=partial(_toggle_mode, context=context, mode=mode),
            checked=partial(_is_mode_checked, context=context, mode=mode),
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
            action=partial(_toggle_ability, context=context, ability=ability),
            checked=partial(
                _is_ability_checked,
                context=context,
                ability=ability,
            ),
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
            action=partial(_quit, context=context),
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
