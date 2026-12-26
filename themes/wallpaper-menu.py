#!/usr/bin/env python3

import re
import subprocess
import sys
import tomllib
from pathlib import Path


DOTFILES_DIR = Path(__file__).resolve().parent.parent
SCRIPT_DIR = DOTFILES_DIR/"themes"
STATE_DIR = Path.home()/".local"/"state"/"wallpaper-menu"
COLLECTION_DIR = STATE_DIR/"collection"
SELECTED_FILE = STATE_DIR/"selected.txt"
TARGETS_FILE = SCRIPT_DIR/"targets.toml"

WPAPERD_CONFIG = Path.home()/".config"/"wpaperd"/"config.toml"
if not WPAPERD_CONFIG.is_file():
    WPAPERD_CONFIG = Path.home()/".config"/"wpaperd"/"wallpaper.toml"


def load_wallpaper_root():
    if not TARGETS_FILE.is_file():
        raise ValueError(f"Missing {TARGETS_FILE}")

    with TARGETS_FILE.open("rb") as f:
        data = tomllib.load(f)

    root = data.get("wallpapers", {}).get("root")
    if not root:
        raise ValueError("Missing wallpapers.root in targets.toml")

    return Path(root).expanduser()

def current_selection(root):
    if not SELECTED_FILE.is_file():
        return []
    return [
        line
        for line in SELECTED_FILE.read_text().splitlines()
        if line and (root / line).is_dir()
    ]

def choose_dirs(root):
    dirs = sorted(p.name for p in root.iterdir() if p.is_dir())
    if not dirs:
        raise ValueError(f"No wallpaper directories in {root}")

    current = current_selection(root)
    current_text = ", ".join(current) if current else "none"

    result = subprocess.run(
        [
            "rofi", "-dmenu", "-i", "-multi-select", "-no-custom",
            "-p", "Wallpapers",
            "-mesg", f"Current: {current_text}",
        ],
        input="\n".join(dirs) + "\n",
        text=True,
        capture_output=True,
    )

    if result.returncode != 0:
        return None

    selected = [line for line in result.stdout.splitlines() if line in dirs]
    if not selected:
        return None
    return sorted(set(selected))

def sync_collection(root, names):
    COLLECTION_DIR.mkdir(parents=True, exist_ok=True)

    for child in COLLECTION_DIR.iterdir():
        child.unlink()

    for name in names:
        (COLLECTION_DIR / name).symlink_to(root / name)

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    SELECTED_FILE.write_text("\n".join(names) + "\n")

def update_wpaperd(target):
    text = WPAPERD_CONFIG.read_text()
    pattern = r"""(?m)^(\s*path\s*=\s*)(?:"[^"]*"|'[^']*')"""
    text, count = re.subn(pattern, lambda m: f'{m.group(1)}"{target}"', text)

    if count == 0:
        raise ValueError(f"No path entry found in {WPAPERD_CONFIG}")

    WPAPERD_CONFIG.write_text(text)


def main():
    try:
        root = load_wallpaper_root()
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    if not root.is_dir():
        print(f"Missing wallpaper directory: {root}")
        sys.exit(1)

    if not WPAPERD_CONFIG.is_file():
        print(f"Missing wpaperd config: {WPAPERD_CONFIG}")
        sys.exit(1)

    try:
        names = choose_dirs(root)
        if not names:
            return

        sync_collection(root, names)
        update_wpaperd(COLLECTION_DIR)
        print(f"Wallpapers: {', '.join(names)}")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
