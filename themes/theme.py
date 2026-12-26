#!/usr/bin/env python3

import tomllib
import subprocess
import sys
from pathlib import Path
from string import Template

DOTFILES_DIR = Path(__file__).resolve().parent.parent
SCRIPT_DIR = DOTFILES_DIR/"themes"
PALETTES_DIR = SCRIPT_DIR/"palettes"
TEMPLATES_DIR = SCRIPT_DIR/"templates"
TARGETS_FILE = SCRIPT_DIR/"targets.toml"

REQUIRED_TOKENS = [
    "bg",
    "surface",
    "surface_alt",
    "text",
    "subtext",
    "muted",
    "accent",
    "warning",
    "critical",
    "success",
]

def palette_names():
    return [f.stem for f in PALETTES_DIR.iterdir() if f.is_file()]

def is_hex(value):
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"):
        return False
    try:
        int(value[1:], 16)
    except ValueError:
        return False
    return True

def load_palette(name):
    palette_file = PALETTES_DIR/f"{name}.toml"

    if not palette_file.is_file():
        raise ValueError(f"Unknown palette: {name}")

    with palette_file.open("rb") as f:
        data = tomllib.load(f)

    theme_name = data.get("name")
    if not isinstance(theme_name, str) or not theme_name:
        raise ValueError(f"{palette_file.name}: missing palette name")

    colors = data.get("colors")
    if not isinstance(colors, dict):
        raise ValueError(f"{palette_file.name}: missing [colors] table")

    unknown = set(colors) - set(REQUIRED_TOKENS)
    if unknown:
        raise ValueError(f"{palette_file.name}: unknown color tokens: {', '.join(sorted(unknown))}")

    missing = [token for token in REQUIRED_TOKENS if token not in colors]
    if missing:
        raise ValueError(f"{palette_file.name}: missing color tokens: {', '.join(missing)}")

    colors = dict(colors)

    tokens = {
        "theme_id": name,
        "theme_name": theme_name,
    }

    for token, value in colors.items():
        if not is_hex(value):
            raise ValueError(f"{palette_file.name}: invalid color for {token}: {value}")

        value = value.lower()
        tokens[token] = value
        tokens[f"{token}_rgb"] = ", ".join(str(int(value[i:i + 2], 16)) for i in (1, 3, 5))

    return tokens

def load_targets():
    if not TARGETS_FILE.is_file():
        raise ValueError(f"Missing {TARGETS_FILE}")

    with TARGETS_FILE.open("rb") as f:
        data = tomllib.load(f)

    targets = data.get("targets")
    if not isinstance(targets, dict) or not targets:
        raise ValueError("No targets defined in targets.toml")

    loaded = {}
    outputs = {}

    for name, target in targets.items():
        if not isinstance(target, dict):
            raise ValueError(f"Target {name}: invalid definition")

        unknown = set(target) - {"template", "output", "reload"}
        if unknown:
            raise ValueError(f"Target {name}: unknown keys: {', '.join(sorted(unknown))}")

        template = target.get("template")
        output = target.get("output")
        reload = target.get("reload", [])

        if not isinstance(template, str) or not template:
            raise ValueError(f"Target {name}: missing template")
        if not isinstance(output, str) or not output:
            raise ValueError(f"Target {name}: missing output")
        if not isinstance(reload, list) or not all(isinstance(cmd, str) and cmd for cmd in reload):
            raise ValueError(f"Target {name}: reload must be a list of commands")

        template_path = (SCRIPT_DIR/template).resolve()
        if not template_path.is_relative_to(TEMPLATES_DIR.resolve()):
            raise ValueError(f"Target {name}: template must be inside themes/templates")
        if not template_path.is_file():
            raise ValueError(f"Target {name}: template not found: {template}")

        output_path = (DOTFILES_DIR/output).resolve()
        if (Path(output).is_absolute() or ".." in Path(output).parts or not output_path.is_relative_to(DOTFILES_DIR)):
            raise ValueError(f"Target {name}: output must be inside the dotfiles repo")
        if output_path in outputs:
            raise ValueError(f"Target {name}: output already used by {outputs[output_path]}")
        outputs[output_path] = name

        loaded[name] = {
            "template": template_path,
            "output": output_path,
            "reload": reload,
        }

    return loaded


def render_targets(tokens, targets, write):
    rendered = {}

    for name, target in targets.items():
        template_text = target["template"].read_text()
        try:
            rendered[name] = Template(template_text).substitute(tokens)
        except KeyError as e:
            raise ValueError(f"Target {name}: unknown placeholder ${e.args[0]}")
        except ValueError as e:
            raise ValueError(f"Target {name}: {e}")

    if not write:
        return rendered

    for name, target in targets.items():
        output = target["output"]
        output.parent.mkdir(parents=True, exist_ok=True)
        tmp = output.with_name(output.name + ".tmp")
        tmp.write_text(rendered[name])
        tmp.replace(output)

    return rendered


def run_hooks(targets):
    for name, target in targets.items():
        for command in target["reload"]:
            result = subprocess.run(command, shell=True, cwd=DOTFILES_DIR)
            if result.returncode != 0:
                print(f"Reload failed for {name}: {command} (exit {result.returncode})")

def list_configs():
    print(f"Available palettes: {palette_names()}") 

def apply_config():
    if len(sys.argv) < 3:
        print("Usage: theme apply <palette>")
        sys.exit(1)

    palette = sys.argv[2]
    names = palette_names()

    if palette not in names:
        print(f"Unknown palette: {palette}")
        list_configs()
        sys.exit(1)

    print(f"Applying {palette}")

    tokens = load_palette(palette)
    targets = load_targets()
    render_targets(tokens, targets, write=True)

    print(f"Applied {palette}")
    run_hooks(targets)

def validate_config():
    print("Validating configuration...")

    targets = load_targets()
    names = palette_names()

    if not names:
        raise ValueError("No palettes found")

    errors = []
    for name in names:
        try:
            tokens = load_palette(name)
            render_targets(tokens, targets, write=False)
        except ValueError as e:
            errors.append(str(e))

    if errors:
        for error in errors:
            print(error)
        sys.exit(1)

    print(f"Validated {len(targets)} targets and {len(names)} palettes")


COMMANDS = {
    "list": list_configs,
    "apply": apply_config,
    "validate": validate_config,
}


def main():
    args = sys.argv[1:]

    if not args:
        print("Usage: theme <command>")
        print(f"Available commands: {', '.join(COMMANDS)}")
        sys.exit(1)

    cmd = args[0]

    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}")
        sys.exit(1)

    try:
        COMMANDS[cmd]()
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
