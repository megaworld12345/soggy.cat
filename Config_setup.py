import json
import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QComboBox,
                             QDoubleSpinBox, QSpinBox, QCheckBox, QPushButton,
                             QLabel, QDialogButtonBox)
from PyQt5.QtCore import Qt

from i18n import TRANSLATIONS, LANGUAGES

SETUP_TEXTS = {
    "en": {
        "title": "Soggy Cat — First Setup",
        "language": "Language",
        "scale": "Cat size",
        "speed": "Walk speed",
        "chase_cursor": "Play with cursor",
        "blink_chance": "Blink chance",
        "happy_time": "Happy time (ms)",
        "jump_height": "Jump height",
        "save": "Save",
        "cancel": "Cancel",
    },
    "ru": {
        "title": "Soggy Cat — Первая настройка",
        "language": "Язык",
        "scale": "Размер кота",
        "speed": "Скорость ходьбы",
        "chase_cursor": "Играть с курсором",
        "blink_chance": "Шанс моргания",
        "happy_time": "Время радости (мс)",
        "jump_height": "Высота прыжка",
        "save": "Сохранить",
        "cancel": "Отмена",
    },
    "zh": {
        "title": "Soggy Cat — 首次设置",
        "language": "语言",
        "scale": "猫的大小",
        "speed": "行走速度",
        "chase_cursor": "跟随光标",
        "blink_chance": "眨眼概率",
        "happy_time": "开心时间 (毫秒)",
        "jump_height": "跳跃高度",
        "save": "保存",
        "cancel": "取消",
    },
    "es": {
        "title": "Soggy Cat — Configuración inicial",
        "language": "Idioma",
        "scale": "Tamaño del gato",
        "speed": "Velocidad de caminar",
        "chase_cursor": "Jugar con el cursor",
        "blink_chance": "Probabilidad de parpadeo",
        "happy_time": "Tiempo feliz (ms)",
        "jump_height": "Altura de salto",
        "save": "Guardar",
        "cancel": "Cancelar",
    },
}

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "config.json")

DEFAULTS = {
    "scale": 0.25,
    "speed": 2,
    "blink_chance": 0.03,
    "happy_time": 1500,
    "jump_height": 40,
    "chase_cursor": True,
    "language": "en"
}


def _st(lang, key):
    return SETUP_TEXTS.get(lang, SETUP_TEXTS["en"]).get(key, key)


class FirstSetupDialog(QDialog):
    def __init__(self, defaults=None):
        super().__init__()
        self.setWindowTitle("Soggy Cat")
        self.setMinimumWidth(360)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        self.result_cfg = dict(defaults or DEFAULTS)
        self.lang = self.result_cfg.get("language", "en")

        self.layout = QVBoxLayout(self)
        self.form = QFormLayout()
        self.layout.addLayout(self.form)

        self.lang_combo = QComboBox()
        for code, label in LANGUAGES.items():
            self.lang_combo.addItem(f"{label} ({code})", code)
        self.lang_combo.setCurrentIndex(
            max(0, self.lang_combo.findData(self.lang))
        )
        self.lang_combo.currentIndexChanged.connect(self._on_lang_changed)
        self.form.addRow("Language", self.lang_combo)

        self.scale_spin = QDoubleSpinBox()
        self.scale_spin.setRange(0.05, 2.0)
        self.scale_spin.setSingleStep(0.05)
        self.scale_spin.setValue(self.result_cfg["scale"])
        self.form.addRow("Scale", self.scale_spin)

        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(1, 20)
        self.speed_spin.setValue(self.result_cfg["speed"])
        self.form.addRow("Speed", self.speed_spin)

        self.chase_chk = QCheckBox()
        self.chase_chk.setChecked(self.result_cfg["chase_cursor"])
        self.form.addRow("Cursor", self.chase_chk)

        self.blink_spin = QDoubleSpinBox()
        self.blink_spin.setRange(0.01, 1.0)
        self.blink_spin.setSingleStep(0.01)
        self.blink_spin.setValue(self.result_cfg["blink_chance"])
        self.form.addRow("Blink", self.blink_spin)

        self.happy_spin = QSpinBox()
        self.happy_spin.setRange(100, 10000)
        self.happy_spin.setSingleStep(100)
        self.happy_spin.setValue(self.result_cfg["happy_time"])
        self.form.addRow("Happy", self.happy_spin)

        self.jump_spin = QSpinBox()
        self.jump_spin.setRange(5, 300)
        self.jump_spin.setValue(self.result_cfg["jump_height"])
        self.form.addRow("Jump", self.jump_spin)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Save |
                                        QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self._on_accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

        self._apply_language(self.lang)

    def _apply_language(self, lang):
        self.setWindowTitle(_st(lang, "title"))

        labels = [
            _st(lang, "language"),
            _st(lang, "scale"),
            _st(lang, "speed"),
            _st(lang, "chase_cursor"),
            _st(lang, "blink_chance"),
            _st(lang, "happy_time"),
            _st(lang, "jump_height"),
        ]

        for row in range(self.form.rowCount()):
            item = self.form.itemAt(row, QFormLayout.LabelRole)
            if item and item.widget():
                item.widget().setText(labels[row])
            else:
                lbl = self.form.labelForField(
                    self.form.itemAt(row, QFormLayout.FieldRole).widget()
                )
                if lbl:
                    lbl.setText(labels[row])

        save_btn = self.buttons.button(QDialogButtonBox.Save)
        cancel_btn = self.buttons.button(QDialogButtonBox.Cancel)
        if save_btn:
            save_btn.setText(_st(lang, "save"))
        if cancel_btn:
            cancel_btn.setText(_st(lang, "cancel"))

    def _on_lang_changed(self, idx):
        code = self.lang_combo.itemData(idx)
        self.lang = code
        self._apply_language(code)

    def _on_accept(self):
        self.result_cfg = {
            "scale": round(self.scale_spin.value(), 3),
            "speed": int(self.speed_spin.value()),
            "blink_chance": round(self.blink_spin.value(), 3),
            "happy_time": int(self.happy_spin.value()),
            "jump_height": int(self.jump_spin.value()),
            "chase_cursor": bool(self.chase_chk.isChecked()),
            "language": self.lang_combo.currentData(),
        }
        self.accept()

    def get_config(self):
        return self.result_cfg


def ensure_config(parent=None):
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            cfg = DEFAULTS.copy()
            cfg.update(data)
            return cfg, False
        except Exception:
            pass

    dlg = FirstSetupDialog(DEFAULTS)
    if dlg.exec_() == QDialog.Accepted:
        cfg = dlg.get_config()
    else:
        cfg = DEFAULTS.copy()

    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    return cfg, True