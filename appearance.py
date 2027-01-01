"""Original appearance palettes and persisted local preferences."""
from dataclasses import dataclass, asdict
import json
import os
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class UITheme:
    bg: str
    panel: str
    surface: str
    line: str
    text: str
    muted: str
    accent: str
    accent_text: str
    hover: str
    disabled: str


THEMES = {
    "Graphite": UITheme("#1d2023", "#282d30", "#202426", "#3b4246", "#f2f1ec", "#a7adae",
                        "#e3bd79", "#22231f", "#4a5356", "#737d80"),
    "Parchment": UITheme("#eee9dd", "#faf7ee", "#e5dfd1", "#d6cebe", "#302b24", "#776d60",
                         "#936a38", "#ffffff", "#c9bbab", "#9a8f81"),
    "Deep Ocean": UITheme("#11222e", "#1a3240", "#162a37", "#33515e", "#ecf5f8", "#a5bfc8",
                          "#7cc4d4", "#102731", "#416574", "#6c8b97"),
    "Woodland": UITheme("#172721", "#23382d", "#1b2d24", "#405548", "#eef0e6", "#a0b1a3",
                        "#dbbf76", "#223124", "#4d6655", "#788b7b"),
    "Midnight": UITheme("#171a29", "#252b3f", "#1d2334", "#414b66", "#eff0f7", "#a7b1cf",
                        "#aebbf1", "#1c2131", "#4d5a78", "#77819b"),
    "High Contrast": UITheme("#080a0c", "#161a1e", "#101316", "#41474d", "#ffffff", "#d3d5d8",
                             "#ffe27a", "#121314", "#515961", "#9a9fa5"),
}


@dataclass(frozen=True)
class BoardStyle:
    light: str
    dark: str
    finish: str = "flat"


BOARDS = {
    "Meadow": BoardStyle("#e9e7cd", "#819c68"),
    "Walnut": BoardStyle("#e7c49c", "#956744", "wood"),
    "Maple": BoardStyle("#f2dfba", "#b7956a", "wood"),
    "Glacier": BoardStyle("#e1ebed", "#769aac"),
    "Slate": BoardStyle("#d9dddf", "#75828b"),
    "Rosewood": BoardStyle("#ead4c9", "#a77275", "wood"),
    "Marble": BoardStyle("#e8e7e2", "#81888d", "marble"),
    "Nightfall": BoardStyle("#bec7dc", "#56658b"),
    "Sandstone": BoardStyle("#f2e4ce", "#bd9d77"),
}

PIECE_SETS = ("Regency", "Modern", "Medallions", "Classic glyphs")

PRESETS = {
    "Clubhouse": ("Graphite", "Meadow", "Regency"),
    "The Study": ("Parchment", "Walnut", "Regency"),
    "Arctic": ("Deep Ocean", "Glacier", "Modern"),
    "Forest Lodge": ("Woodland", "Maple", "Regency"),
    "Midnight Club": ("Midnight", "Nightfall", "Modern"),
    "Rosewood": ("Parchment", "Rosewood", "Medallions"),
    "Monochrome": ("High Contrast", "Slate", "Modern"),
}


@dataclass(frozen=True)
class Preferences:
    theme: str = "Graphite"
    board: str = "Meadow"
    pieces: str = "Regency"

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return cls()
        default = cls()

        def choice(key, allowed):
            v = data.get(key)
            return v if isinstance(v, str) and v in allowed else getattr(default, key)

        return cls(choice("theme", THEMES), choice("board", BOARDS), choice("pieces", PIECE_SETS))


def preference_path() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "BudgetChess" / "appearance.json"


def load_preferences(path: Optional[Path] = None) -> Preferences:
    path = Path(path) if path is not None else preference_path()
    try:
        return Preferences.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError):
        return Preferences()


def save_preferences(prefs: Preferences, path: Optional[Path] = None) -> None:
    path = Path(path) if path is not None else preference_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(asdict(prefs), indent=2) + "\n", encoding="utf-8")
    temp.replace(path)
