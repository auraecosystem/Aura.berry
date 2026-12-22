"""Validate Aura Berry level, module, task, and dependency definitions."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parent
LEVELS, MODULES, TASKS, SUBAIS = (ROOT / name for name in ("levels", "modules", "tasks", "subAIs"))

def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a YAML mapping")
    return value

def validate() -> list[str]:
    errors: list[str] = []
    level_files = sorted(LEVELS.glob("level_*.berry"))
    module_files = sorted(MODULES.glob("*.module"))
    known = {p.stem for p in level_files}
    loaded_modules = []
    for path in module_files:
        try:
            item = load_yaml(path)
            loaded_modules.append(item)
            known.add(item.get("name", path.stem))
            if not item.get("name") or not item.get("version"):
                errors.append(f"{path}: name and version are required")
        except (OSError, ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    loaded_levels = []
    if len(level_files) != 26:
        errors.append(f"expected 26 level files, found {len(level_files)}")
    for path in level_files + sorted(SUBAIS.glob("*.berry")):
        try:
            item = load_yaml(path)
            loaded_levels.append((path, item))
            known.add(item.get("name", path.stem))
            for field in ("name", "level", "category", "capabilities", "dependencies", "evolution_criteria", "memory"):
                if field not in item:
                    errors.append(f"{path}: missing {field}")
        except (OSError, ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    seen = set()
    for path, item in loaded_levels:
        if path.parent == LEVELS:
            number = item.get("level")
            if not isinstance(number, int):
                errors.append(f"{path}: level must be an integer")
            elif number in seen:
                errors.append(f"{path}: duplicate level number {number}")
            else:
                seen.add(number)
        for dependency in item.get("dependencies", []):
            if dependency not in known:
                errors.append(f"{path}: unknown dependency {dependency}")
    if seen != set(range(1, 27)):
        errors.append("level numbers must cover 1 through 26 exactly")
    for path in sorted(TASKS.glob("task_*.json")):
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            required = {"taskName", "module", "requiredLevel", "reward", "description"}
            if not required <= item.keys():
                errors.append(f"{path}: missing required task fields")
            if item.get("module") not in known:
                errors.append(f"{path}: unknown module {item.get('module')}")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path}: {exc}")
    return errors

if __name__ == "__main__":
    problems = validate()
    if problems:
        print("\n".join(f"ERROR: {problem}" for problem in problems), file=sys.stderr)
        raise SystemExit(1)
    print("Aura Berry validation passed: 26 levels, modules, tasks, and dependencies.")
