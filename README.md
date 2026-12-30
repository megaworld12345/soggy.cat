# Soggy Cat

An interactive desktop pet written in Python (PyQt5). Soggy Cat walks around your screen, reacts to the cursor, can be petted, dragged, jumped, and supports a Python-based mod system with full multi-language support.

## Features

- Transparent frameless window — always on top
- Walks randomly across the screen
- Chases the cursor when it comes close
- Blinks randomly and becomes happy when petted
- Jump on double-click
- Draggable with the left mouse button
- Context menu (right-click) for all settings
- Configurable size, speed, blink chance, happy time, jump height
- Multi-language: English, Russian, Chinese, Spanish
- Mod system — drop `.py` files into `mods/`
- First-launch setup wizard when `config.json` is missing

## Requirements

- Python 3.8+
- PyQt5

Install dependencies:

```bash
pip install PyQt5
```

## Project Structure

```
soggycat/
├── main.py              # main application
├── first_setup.py       # first-launch setup dialog
├── mod_loader.py        # mod manager
├── i18n.py              # translations
├── config.json          # generated automatically
├── mods/                # custom mods go here
│   ├── love.py
│   └── crazy.py
└── assets/
    └── soggy/
        ├── cat_idle.png
        ├── cat_blink.png
        └── cat_happy.png
```

## Assets

Put three PNG images with transparent background into `assets/soggy/`:

| File | Description |
|---|---|
| `cat_idle.png` | normal state |
| `cat_blink.png` | eyes closed / blinking |
| `cat_happy.png` | happy state when petted |

Recommended size: ~128x128 px. The cat is expected to face right; the code flips it automatically when walking left.

## Running

```bash
python main.py
```

On the first launch, if `config.json` does not exist, a setup window appears where you can choose language, cat size, speed, and other parameters. The config is saved automatically.

## Configuration

`config.json` is generated next to `main.py` and can be edited manually:

```json
{
  "scale": 1,
  "speed": 2,
  "blink_chance": 0.03,
  "happy_time": 1500,
  "jump_height": 50,
  "chase_cursor": true,
  "language": "en",
  "meow_file": "meow.mp3",
  "meow_auto": true,
  "meow_chance": 0.02
}
```

| Key | Description |
|---|---|
| `scale` | Cat size multiplier (0.05 - 2.0) |
| `speed` | Walking speed |
| `blink_chance` | Probability to blink per tick |
| `happy_time` | Duration of happy state in milliseconds |
| `jump_height` | Jump height in pixels |
| `chase_cursor` | Whether the cat follows the cursor |
| `language` | Interface language: `en`, `ru`, `zh`, `es` |

## Controls

| Action | Result |
|---|---|
| Left click | Pet the cat (happy reaction) |
| Drag (hold left button) | Move the cat |
| Double click | Jump |
| Right click | Open settings menu |

## Context Menu

- **Pet** — trigger happy state
- **Jump** — make the cat jump
- **Size** — change scale (0.1x - 1.0x)
- **Speed** — change walking speed
- **Play with cursor** — toggle cursor chasing
- **Language** — switch between English, Russian, Chinese, Spanish
- **Reload mods** — reload all mods from `mods/`
- **Reset settings** — restore defaults
- **Exit** — quit the app

## Languages

Supported languages:

- English (`en`)
- Русский (`ru`)
- 中文 (`zh`)
- Español (`es`)

Change language via the right-click menu or by editing `"language"` in `config.json`.

## Mod System

Mods are simple Python files placed in the `mods/` folder. Each mod must define a `setup(cat)` function. The mod loader imports every `.py` file in `mods/` (ignoring files starting with `_`) and calls `setup(cat)`.

### Creating a Mod

Create `mods/my_mod.py`:

```python
def setup(cat):
    print("Hello from my mod!")
```

### Available API

Inside `setup(cat)` you have access to the `SoggyCat` instance:

| Attribute / Method | Description |
|---|---|
| `cat.cfg` | current configuration dict |
| `cat.save_config()` | save configuration |
| `cat.pet()` | trigger happy state |
| `cat.jump()` | trigger jump |
| `cat.set_state(name)` | switch state (`idle`, `blink`, `happy`, or custom) |
| `cat.extra_states` | dict of custom states (name -> QPixmap) |
| `cat.mod_menu_builders` | list of functions `(menu, t)` that add items to the context menu |
| `cat.reload_mods()` | reload all mods |

### Adding a Menu Item

```python
def setup(cat):
    def add_menu(menu, t):
        act = menu.addAction("My Action")
        act.triggered.connect(lambda: cat.jump())

    cat.mod_menu_builders.append(add_menu)
```

The `t` argument is the translation function from `i18n` — you can use it if you add translation keys to `i18n.py`.

### Bundled Mods

| Mod | Description |
|---|---|
| `love.py` | Spawns floating hearts when the cat is petted. Menu: "Hearts" |
| `crazy.py` | Toggles "Crazy Soggy" mode — the cat jumps and bounces off screen edges, accelerating over time. Menu: "Crazy Soggy" |

Other mods: https://github.com/megaworld12345/soggy.cat/discussions/categories/mod-releases

Troubles with creating mods?: https://github.com/megaworld12345/soggy.cat/discussions/categories/help-me-with-mod

> If a mod appears in the discussions that could harm your computer or cause it to break completely, please report it immediately. The author assumes no responsibility for any damage to your computer or other equipment. Use only popular and verified mods. Best wishes, MEGAWORLD12345

## Troubleshooting

**The cat is too big / covers the whole screen**  
Reduce `scale` in `config.json` (e.g. `0.15`) or use the Size menu.

**The cat is a visible rectangle with a background**  
Your PNG images must have a transparent background (alpha channel). Convert them to RGBA PNG.

**Mods not loading**  
Check the console output for `[ModManager]` lines. Errors in a mod are printed but do not crash the app.

**`ModuleNotFoundError` on startup**  
Make sure all required files (`main.py`, `first_setup.py`, `mod_loader.py`, `i18n.py`) are in the same folder.
