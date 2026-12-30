TRANSLATIONS = {
    "en": {
        "pet": "Pet",
        "jump": "Jump",
        "size": "Size",
        "speed": "Speed",
        "chase_cursor": "Play with cursor",
        "reload_mods": "Reload mods",
        "reset_settings": "Reset settings",
        "exit": "Exit",
        "language": "Language",
        "mods_title": "Mods",
        "mods_loaded": "Loaded",
        "mods_none": "No mods loaded.",
        "mods_errors": "Errors",
        "crazy": "Crazy Soggy",
        "hearts": "Hearts",
    },
    "ru": {
        "pet": "Погладить",
        "jump": "Прыжок",
        "size": "Размер",
        "speed": "Скорость",
        "chase_cursor": "Играть с курсором",
        "reload_mods": "Перезагрузить моды",
        "reset_settings": "Сбросить настройки",
        "exit": "Выход",
        "language": "Язык",
        "mods_title": "Моды",
        "mods_loaded": "Загружено",
        "mods_none": "Модов не загружено.",
        "mods_errors": "Ошибки",
        "crazy": "Бешеный Soggy",
        "hearts": "Сердечки",
    },
    "zh": {
        "pet": "抚摸",
        "jump": "跳跃",
        "size": "大小",
        "speed": "速度",
        "chase_cursor": "跟随光标",
        "reload_mods": "重新加载模组",
        "reset_settings": "重置设置",
        "exit": "退出",
        "language": "语言",
        "mods_title": "模组",
        "mods_loaded": "已加载",
        "mods_none": "没有加载模组。",
        "mods_errors": "错误",
        "crazy": "疯狂 Soggy",
        "hearts": "爱心",
    },
    "es": {
        "pet": "Acariciar",
        "jump": "Saltar",
        "size": "Tamaño",
        "speed": "Velocidad",
        "chase_cursor": "Jugar con el cursor",
        "reload_mods": "Recargar mods",
        "reset_settings": "Restablecer ajustes",
        "exit": "Salir",
        "language": "Idioma",
        "mods_title": "Mods",
        "mods_loaded": "Cargados",
        "mods_none": "No hay mods cargados.",
        "mods_errors": "Errores",
        "crazy": "Crazy Soggy",
        "hearts": "Corazones",
    },
}

LANGUAGES = {
    "en": "English",
    "ru": "Русский",
    "zh": "中文",
    "es": "Español",
}


class I18N:
    def __init__(self, lang="en"):
        self.lang = lang if lang in TRANSLATIONS else "en"

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def set_lang(self, lang):
        if lang in TRANSLATIONS:
            self.lang = lang

# DO NOT CHANGE ANYTHING HERE. IF YOU HAVE FORKED THE REPOSITORY AND YOU KNOW WHAT YOU'RE DOING, PROCEED WITH CAUTION