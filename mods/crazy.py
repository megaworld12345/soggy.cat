import random
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QApplication


def setup(cat):
    state = {
        "active": False,
        "vx": 6,
        "vy": -10,
        "gravity": 1.2,
        "timer": None,
        "speed_boost": 1.05,
        "jump_boost": 1.08,
        "max_vx": 40,
        "max_vy": 35,
    }

    def get_screen_rect():
        return QApplication.primaryScreen().availableGeometry()

    def step():
        if not state["active"]:
            return

        screen = get_screen_rect()
        left = screen.left()
        right = screen.right() - cat.width()
        bottom = screen.bottom() - cat.height()
        top = screen.top()

        state["vy"] += state["gravity"]

        x = cat.x() + state["vx"]
        y = cat.y() + state["vy"]

        if x <= left:
            x = left
            state["vx"] = abs(state["vx"]) * state["speed_boost"]
        elif x >= right:
            x = right
            state["vx"] = -abs(state["vx"]) * state["speed_boost"]

        if abs(state["vx"]) > state["max_vx"]:
            state["vx"] = state["max_vx"] * (1 if state["vx"] > 0 else -1)

        if y >= bottom:
            y = bottom
            state["vy"] = -abs(state["vy"]) * state["jump_boost"]
            if abs(state["vy"]) > state["max_vy"]:
                state["vy"] = -state["max_vy"]
            if abs(state["vy"]) < 8:
                state["vy"] = -random.uniform(10, 14)
            state["vx"] += random.uniform(-1, 1)
            if abs(state["vx"]) < 3:
                state["vx"] = 4 * (1 if state["vx"] >= 0 else -1)

        if y <= top:
            y = top
            state["vy"] = abs(state["vy"])

        cat.move(int(x), int(y))

    def start():
        if state["active"]:
            return
        state["active"] = True
        state["vx"] = random.choice([-6, 6])
        state["vy"] = -12

        if state["timer"] is None:
            t = QTimer(cat)
            t.timeout.connect(step)
            t.start(16)
            state["timer"] = t

    def stop():
        state["active"] = False
        if state["timer"] is not None:
            state["timer"].stop()

    def toggle():
        if state["active"]:
            stop()
        else:
            start()

    def add_menu(menu):
        act = menu.addAction("Crazy Soggy")
        act.triggered.connect(toggle)

    cat.mod_menu_builders.append(add_menu)