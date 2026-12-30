import random
from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, QTimer

HEARTS = ["❤️", "💖", "💗", "💕", "💘"]


def setup(cat):
    hearts = []

    timer = QTimer(cat)
    timer.setInterval(40)

    def tick():
        alive = []
        for lbl, dy in hearts:
            dy += 4
            if dy > 60:
                lbl.deleteLater()
                continue
            lbl.move(lbl.x(), lbl.y() - 4)
            alive.append([lbl, dy])
        hearts[:] = alive
        if not hearts:
            timer.stop()

    timer.timeout.connect(tick)

    def spawn_hearts():
        if len(hearts) > 40:
            return

        for _ in range(3):
            lbl = QLabel(random.choice(HEARTS), cat)
            lbl.setStyleSheet("font-size: 18px; background: transparent;")
            lbl.setAttribute(Qt.WA_TranslucentBackground)
            lbl.move(random.randint(0, max(1, cat.width() - 20)),
                     max(0, cat.height() - 20))
            lbl.show()
            lbl.raise_()
            hearts.append([lbl, 0])

        if not timer.isActive():
            timer.start()

    orig_pet = cat.pet

    def new_pet():
        result = orig_pet()
        spawn_hearts()
        return result

    cat.pet = new_pet

    def add_menu(menu):
        act = menu.addAction("️Heartss")
        act.triggered.connect(spawn_hearts)

    cat.mod_menu_builders.append(add_menu)