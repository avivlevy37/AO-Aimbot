"""Qt-based Roblox overlay UI."""

import ctypes
import logging
from threading import Thread
from time import perf_counter, sleep

from .context import Context
from .enums import EAbility, EMode

WINDOW_NAME = "Roblox"
VK_MAP = {"f10": 0x79}


class OverlayManager:
    def __init__(self, context: Context) -> None:
        self.context = context
        self._thread: Thread | None = None

    def start(self) -> None:
        self._thread = Thread(target=self.run, daemon=True)
        self._thread.start()

    def run(self) -> None:
        try:
            from PySide6.QtCore import QTimer, Qt
            from PySide6.QtWidgets import (
                QApplication,
                QCheckBox,
                QFrame,
                QHBoxLayout,
                QLabel,
                QMainWindow,
                QProgressBar,
                QVBoxLayout,
                QWidget,
            )
        except ImportError:
            logging.warning("PySide6 not installed; overlay is disabled")
            return

        from screenshot_tools.window import get_window

        class OverlayWindow(QMainWindow):
            def __init__(self, manager: OverlayManager) -> None:
                super().__init__()
                self.manager = manager
                self.ctx = manager.context

                self.setWindowFlags(
                    Qt.FramelessWindowHint
                    | Qt.WindowStaysOnTopHint
                    | Qt.Tool,
                )
                self.setAttribute(Qt.WA_TranslucentBackground, True)
                self.setWindowOpacity(self.ctx.config.runtime.overlay.opacity)

                root = QWidget()
                root_layout = QVBoxLayout(root)
                root_layout.setContentsMargins(24, 24, 24, 24)
                root_layout.setSpacing(16)

                self.onboarding = QLabel("Press F10 to open the aimbot menu")
                self.onboarding.setStyleSheet("color: white; font-size: 18px;")
                root_layout.addWidget(self.onboarding, alignment=Qt.AlignTop)

                self.center_card = QLabel("Next ability: -")
                self.center_card.setStyleSheet(
                    "color: #ffde59; font-size: 22px; font-weight: 700;"
                )
                root_layout.addWidget(
                    self.center_card,
                    alignment=Qt.AlignHCenter | Qt.AlignTop,
                )

                self.cooldowns = QVBoxLayout()
                self.cooldown_labels: dict[EAbility, QLabel] = {}
                self.cooldown_bars: dict[EAbility, QProgressBar] = {}
                for ability in EAbility:
                    row = QHBoxLayout()
                    label = QLabel(str(ability).upper())
                    label.setStyleSheet("color: white;")
                    bar = QProgressBar()
                    bar.setRange(0, 100)
                    bar.setValue(100)
                    bar.setTextVisible(True)
                    row.addWidget(label)
                    row.addWidget(bar)
                    self.cooldowns.addLayout(row)
                    self.cooldown_labels[ability] = label
                    self.cooldown_bars[ability] = bar
                root_layout.addLayout(self.cooldowns)

                self.menu_panel = QFrame()
                self.menu_panel.setStyleSheet(
                    "background-color: rgba(20,20,20,200);"
                    "border: 1px solid #444;"
                )
                menu_layout = QVBoxLayout(self.menu_panel)
                menu_layout.addWidget(QLabel("Modes"))
                self.ai_cb = QCheckBox("AI")
                self.cv_cb = QCheckBox("CV")
                menu_layout.addWidget(self.ai_cb)
                menu_layout.addWidget(self.cv_cb)
                menu_layout.addWidget(QLabel("Abilities (CV)"))

                self.ability_boxes: dict[EAbility, QCheckBox] = {}
                for ability in EAbility:
                    cb = QCheckBox(str(ability).upper())
                    menu_layout.addWidget(cb)
                    self.ability_boxes[ability] = cb

                root_layout.addWidget(
                    self.menu_panel,
                    alignment=Qt.AlignCenter,
                )
                self.setCentralWidget(root)

                self.ai_cb.clicked.connect(
                    lambda: self.ctx.toggle_mode(EMode.AI),
                )
                self.cv_cb.clicked.connect(
                    lambda: self.ctx.toggle_mode(EMode.CV),
                )
                for ability, checkbox in self.ability_boxes.items():
                    checkbox.clicked.connect(
                        lambda _=False, ab=ability: self.ctx.toggle_ability(ab),
                    )

                self.hotkey = self.ctx.config.runtime.overlay.toggle_menu_key

                timer = QTimer(self)
                timer.timeout.connect(self.tick)
                timer.start(
                    int(self.ctx.config.runtime.overlay.refresh_interval * 1000),
                )

            def set_clickthrough(self, enabled: bool) -> None:
                if not self.winId():
                    return
                hwnd = int(self.winId())
                style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
                layered = 0x00080000
                transparent = 0x00000020
                new_style = style | layered
                if enabled:
                    new_style |= transparent
                else:
                    new_style &= ~transparent
                ctypes.windll.user32.SetWindowLongW(hwnd, -20, new_style)

            def _poll_hotkey(self) -> None:
                vk = VK_MAP.get(self.hotkey.lower())
                if vk is None:
                    return
                is_down = ctypes.windll.user32.GetAsyncKeyState(vk) & 0x0001
                if is_down:
                    is_open = self.ctx.toggle_menu()
                    self.set_clickthrough(not is_open)

            def _sync_window(self) -> None:
                window = get_window(WINDOW_NAME)
                if window is None:
                    self.hide()
                    return
                self.show()
                self.setGeometry(
                    window.left,
                    window.top,
                    max(200, window.width),
                    max(200, window.height),
                )

            def tick(self) -> None:
                if self.ctx.events.stop.is_set():
                    QApplication.quit()
                    return

                self._poll_hotkey()
                self._sync_window()

                with self.ctx.lock:
                    menu_open = self.ctx.overlay.is_menu_open
                    ai_enabled = self.ctx.modes[EMode.AI]
                    cv_enabled = self.ctx.modes[EMode.CV]
                    enabled_abilities = self.ctx.enabled_abilities.copy()
                    cooldowns = self.ctx.overlay.cooldown_remaining.copy()
                    next_ability = self.ctx.overlay.next_cast_ability
                    aim_active = perf_counter() <= self.ctx.overlay.aim_feedback_until

                self.menu_panel.setVisible(menu_open)
                self.ai_cb.setChecked(ai_enabled)
                self.cv_cb.setChecked(cv_enabled)
                self.cv_cb.setEnabled(True)

                self.onboarding.setVisible(not any([ai_enabled, cv_enabled]))
                text = "Next ability: -" if next_ability is None else (
                    f"Next ability: {str(next_ability).upper()}"
                )
                self.center_card.setText(text)
                if aim_active:
                    self.center_card.setStyleSheet(
                        "color: #ff8080; font-size: 22px; font-weight: 700;"
                    )
                else:
                    self.center_card.setStyleSheet(
                        "color: #ffde59; font-size: 22px; font-weight: 700;"
                    )

                for ability in EAbility:
                    is_enabled = enabled_abilities[ability]
                    self.ability_boxes[ability].setChecked(is_enabled)
                    self.ability_boxes[ability].setEnabled(cv_enabled)
                    remaining = cooldowns.get(ability, 0.0)
                    total = getattr(self.ctx.config.runtime.cv.cooldowns, ability)
                    pct = 100
                    if total > 0:
                        pct = int(max(0.0, min(1.0, (total - remaining) / total)) * 100)
                    self.cooldown_bars[ability].setValue(pct)
                    if remaining <= 0:
                        self.cooldown_bars[ability].setFormat("READY")
                    else:
                        self.cooldown_bars[ability].setFormat(f"{remaining:.1f}s")

        app = QApplication([])
        window = OverlayWindow(self)
        window.show()
        window.set_clickthrough(True)
        app.exec()


def is_menu_hotkey_pressed(key_name: str) -> bool:
    vk = VK_MAP.get(key_name.lower())
    if vk is None:
        return False
    return bool(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x0001)


def poll_menu_hotkey(context: Context) -> None:
    while not context.events.stop.is_set():
        if is_menu_hotkey_pressed(context.config.runtime.overlay.toggle_menu_key):
            context.toggle_menu()
        sleep(context.config.runtime.overlay.refresh_interval)
