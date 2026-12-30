import sys
import os
import json
import random
import time
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QMenu, QAction,
                             QMessageBox)
from PyQt5.QtGui import QPixmap, QTransform, QCursor
from PyQt5.QtCore import Qt, QTimer, QPoint

from mod_loader import ModManager
from i18n import I18N, LANGUAGES
from First_Setup import ensure_config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE_DIR, "assets", "soggy")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

DEFAULTS = {
    "scale": 0.25,
    "speed": 2,
    "blink_chance": 0.03,
    "happy_time": 1500,
    "jump_height": 40,
    "chase_cursor": True,
    "language": "en"
}


def load_pixmap(name):
    p = os.path.join(ASSETS, name)
    if not os.path.exists(p):
        pm = QPixmap(128, 128)
        pm.fill(Qt.transparent)
        return pm
    return QPixmap(p)


class SoggyCat(QWidget):
    def __init__(self):
        super().__init__()
        self.cfg, created = ensure_config(self)
        self.i18n = I18N(self.cfg.get("language", "en"))

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setStyleSheet("background: transparent;")

        self.pm_idle = load_pixmap("cat_idle.png")
        self.pm_blink = load_pixmap("cat_blink.png")
        self.pm_happy = load_pixmap("cat_happy.png")

        self.state = "idle"
        self.facing_right = True
        self.dragging = False
        self.drag_offset = QPoint()
        self.happy_until = 0

        self.extra_states = {}
        self.mod_menu_builders = []
        self.mod_manager = ModManager(self)

        self.label = QLabel(self)
        self.label.setAttribute(Qt.WA_TranslucentBackground)
        self.apply_scale()
        self.set_state("idle")

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() // 2, screen.height() // 2)

        self.mods = self.mod_manager.load_all()

        self.move_timer = QTimer(self)
        self.move_timer.timeout.connect(self.tick_move)
        self.move_timer.start(30)

        self.state_timer = QTimer(self)
        self.state_timer.timeout.connect(self.tick_state)
        self.state_timer.start(120)

        self.show()

    def save_config(self):
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(self.cfg, f, ensure_ascii=False, indent=2)

    def apply_scale(self):
        s = self.cfg["scale"]

        def sc(pm):
            return pm.scaled(int(pm.width() * s), int(pm.height() * s),
                             Qt.KeepAspectRatio, Qt.SmoothTransformation)

        self.current_pixmap_idle = sc(self.pm_idle)
        self.current_pixmap_blink = sc(self.pm_blink)
        self.current_pixmap_happy = sc(self.pm_happy)
        self.resize(self.current_pixmap_idle.size())

    def set_state(self, state):
        self.state = state
        if state in self.extra_states:
            pm = self.extra_states[state]
        elif state == "idle":
            pm = self.current_pixmap_idle
        elif state == "blink":
            pm = self.current_pixmap_blink
        elif state == "happy":
            pm = self.current_pixmap_happy
        else:
            pm = self.current_pixmap_idle

        if not self.facing_right:
            pm = pm.transformed(QTransform().scale(-1, 1))
        self.label.setPixmap(pm)
        self.label.adjustSize()
        self.resize(pm.size())

    def tick_move(self):
        if self.dragging:
            return
        if self.state == "happy":
            return

        cursor = QCursor.pos()
        if self.cfg.get("chase_cursor"):
            dist = (self.x() - cursor.x()) ** 2 + (self.y() - cursor.y()) ** 2
            if dist < 250 ** 2:
                dx = cursor.x() - self.x()
                dy = cursor.y() - self.y()
                step = self.cfg["speed"]
                if abs(dx) > step:
                    self.move(self.x() + (step if dx > 0 else -step), self.y())
                    self.facing_right = dx > 0
                if abs(dy) > step:
                    self.move(self.x(), self.y() + (step if dy > 0 else -step))
                self.set_state("idle")
                return

        if random.random() < 0.02:
            self.facing_right = random.random() < 0.5
        if random.random() < 0.5:
            step = self.cfg["speed"]
            if self.facing_right:
                self.move(self.x() + step, self.y())
            else:
                self.move(self.x() - step, self.y())
            screen = QApplication.primaryScreen().geometry()
            if self.x() < 0 or self.x() + self.width() > screen.width():
                self.facing_right = not self.facing_right
            self.set_state("idle")

    def tick_state(self):
        now = time.time() * 1000
        if self.state == "happy":
            if now >= self.happy_until:
                self.set_state("idle")
            return
        if self.state == "idle" and random.random() < self.cfg["blink_chance"]:
            self.set_state("blink")
            QTimer.singleShot(150, lambda: self.set_state("idle")
                              if self.state == "blink" else None)

    def pet(self):
        self.happy_until = time.time() * 1000 + self.cfg["happy_time"]
        self.set_state("happy")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.pet()
            self.dragging = True
            self.drag_offset = e.globalPos() - self.frameGeometry().topLeft()
            e.accept()
        if e.button() == Qt.RightButton:
            self.show_menu(e.globalPos())

    def mouseMoveEvent(self, e):
        if self.dragging and e.buttons() & Qt.LeftButton:
            self.move(e.globalPos() - self.drag_offset)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.dragging = False

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.jump()

    def jump(self):
        height = self.cfg["jump_height"]
        step = max(2, height // 8)
        up = True
        cur = 0

        def anim():
            nonlocal cur, up
            if up:
                self.move(self.x(), self.y() - step)
                cur += step
                if cur >= height:
                    up = False
            else:
                self.move(self.x(), self.y() + step)
                cur -= step
                if cur <= 0:
                    self.move(self.x(), self.y())
                    timer.stop()

        timer = QTimer(self)
        timer.timeout.connect(anim)
        timer.start(15)

    def show_menu(self, pos):
        t = self.i18n.t
        menu = QMenu()
        menu.addAction(t("pet"), self.pet)
        menu.addAction(t("jump"), self.jump)

        size_menu = menu.addMenu(t("size"))
        for s in [0.1, 0.15, 0.25, 0.5, 0.75, 1.0]:
            act = QAction(f"{s}x", self)
            act.triggered.connect(lambda checked, s=s: self.set_scale(s))
            size_menu.addAction(act)

        speed_menu = menu.addMenu(t("speed"))
        for sp in [1, 2, 3, 4, 6, 8]:
            act = QAction(f"{sp}", self)
            act.triggered.connect(lambda checked, sp=sp: self.set_speed(sp))
            speed_menu.addAction(act)

        chase = QAction(t("chase_cursor"), self, checkable=True)
        chase.setChecked(self.cfg["chase_cursor"])
        chase.triggered.connect(self.toggle_chase)
        menu.addAction(chase)

        lang_menu = menu.addMenu(t("language"))
        for code, label in LANGUAGES.items():
            act = QAction(label, self, checkable=True)
            act.setChecked(self.i18n.lang == code)
            act.triggered.connect(lambda checked, c=code: self.set_language(c))
            lang_menu.addAction(act)

        menu.addSeparator()
        for builder in self.mod_menu_builders:
            try:
                builder(menu, t)
            except TypeError:
                try:
                    builder(menu)
                except Exception as ex:
                    print("menu builder error:", ex)
            except Exception as ex:
                print("menu builder error:", ex)

        menu.addSeparator()
        menu.addAction(t("reload_mods"), self.reload_mods)
        menu.addAction(t("reset_settings"), self.reset_settings)
        menu.addAction(t("exit"), QApplication.instance().quit)

        menu.exec_(pos)

    def set_scale(self, s):
        self.cfg["scale"] = s
        self.apply_scale()
        self.set_state(self.state)
        self.save_config()

    def set_speed(self, sp):
        self.cfg["speed"] = sp
        self.save_config()

    def toggle_chase(self, checked):
        self.cfg["chase_cursor"] = checked
        self.save_config()

    def set_language(self, code):
        self.i18n.set_lang(code)
        self.cfg["language"] = code
        self.save_config()

    def reset_settings(self):
        self.cfg = DEFAULTS.copy()
        self.i18n.set_lang(self.cfg["language"])
        self.apply_scale()
        self.set_state("idle")
        self.save_config()

    def reload_mods(self):
        self.extra_states.clear()
        self.mod_menu_builders.clear()
        self.mods = self.mod_manager.reload()

        t = self.i18n.t
        names = list(self.mods.keys())
        errors = list(self.mod_manager.errors.keys())

        text = ""
        if names:
            text += t("mods_loaded") + ":\n• " + "\n• ".join(names)
        else:
            text += t("mods_none")

        if errors:
            text += "\n\n" + t("mods_errors") + ":\n• " + "\n• ".join(errors)

        QMessageBox.information(self, t("mods_title"), text)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    cat = SoggyCat()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()