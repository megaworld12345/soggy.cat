import os
import sys
import importlib.util
import traceback

MODS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mods")


class ModManager:
    def __init__(self, cat):
        self.cat = cat
        self.loaded = {}
        self.errors = {}

    def load_all(self):
        os.makedirs(MODS_DIR, exist_ok=True)
        files = sorted(f for f in os.listdir(MODS_DIR) if f.endswith(".py"))
        print(f"[ModManager] Mods Found: {len(files)}")

        for fname in files:
            if fname.startswith("_"):
                continue

            path = os.path.join(MODS_DIR, fname)
            name = fname[:-3]

            if name in sys.modules:
                del sys.modules[name]

            try:
                spec = importlib.util.spec_from_file_location(name, path)
                mod = importlib.util.module_from_spec(spec)
                sys.modules[name] = mod
                spec.loader.exec_module(mod)

                if not hasattr(mod, "setup"):
                    raise AttributeError("The setup(cat) function is not available in this mode")

                mod.setup(self.cat)
                self.loaded[name] = mod
                print(f"[ModManager] Load complete: {name}")
            except Exception:
                tb = traceback.format_exc()
                self.errors[name] = tb
                print(f"[ModManager] Problems with mod {name}:\n{tb}")

        return self.loaded

    def reload(self):
        self.loaded.clear()
        self.errors.clear()
        return self.load_all()


class ModAPI:
    def __init__(self, cat, mod_name):
        self.cat = cat
        self.mod_name = mod_name

    def add_menu_action(self, menu, text, callback):
        menu.addAction(text, callback)

    def add_state(self, name, pixmap):
        self.cat.extra_states[name] = pixmap

    def set_state(self, name):
        if name in self.cat.extra_states:
            self.cat.state = name
            self.cat.label.setPixmap(self.cat.extra_states[name])
            self.cat.label.adjustSize()
            self.cat.resize(self.cat.label.size())

    def log(self, *args):
        print(f"[mod:{self.mod_name}]", *args)