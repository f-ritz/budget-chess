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
    profile: str = ""
    veins: tuple[str, str] = ("#aaa5a0", "#e4e0da")


# Keep all original keys so saved v0.3.x appearances remain compatible.
BOARDS = {
    "Meadow": BoardStyle("#e9e7cd", "#819c68"),
    "Glacier": BoardStyle("#e1ebed", "#769aac"),
    "Slate": BoardStyle("#d9dddf", "#75828b"),
    "Nightfall": BoardStyle("#bec7dc", "#56658b"),
    "Sandstone": BoardStyle("#f2e4ce", "#bd9d77"),

    # Hardwood inlays.
    "Walnut": BoardStyle("#e7c49c", "#956744", "wood", "walnut"),
    "Maple": BoardStyle("#f2dfba", "#b7956a", "wood", "maple"),
    "Rosewood": BoardStyle("#ead4c9", "#a77275", "wood", "rosewood"),
    "White Oak": BoardStyle("#ead4ad", "#a58156", "wood", "oak"),
    "Cherry": BoardStyle("#edcfb0", "#b06e52", "wood", "cherry"),
    "Mahogany": BoardStyle("#e3c5aa", "#85564b", "wood", "mahogany"),
    "Teak": BoardStyle("#e1c5a1", "#a07c50", "wood", "teak"),
    "Birch": BoardStyle("#f4e5c5", "#b4a17b", "wood", "birch"),
    "Zebrawood": BoardStyle("#e6c69b", "#a57c50", "wood", "zebra"),
    "Burlwood": BoardStyle("#e8cba1", "#9c7855", "wood", "burl"),

    # Polished mineral surfaces with individually colored veins.
    "Marble": BoardStyle("#e8e7e2", "#81888d", "marble", "classic", ("#a2aaa8", "#dae0dc")),
    "Carrara": BoardStyle("#f0efeb", "#8b9399", "marble", "carrara", ("#89959e", "#dbe0e3")),
    "Calacatta Gold": BoardStyle("#f3ede2", "#a59785", "marble", "calacatta", ("#b28a53", "#f0ddad")),
    "Nero & Bianco": BoardStyle("#eeece4", "#66696f", "marble", "nero", ("#7c858a", "#edeee8")),
    "Verde Alpi": BoardStyle("#e0e8d8", "#6d8a77", "marble", "verde", ("#6c967d", "#e2ebc9")),
    "Emperador": BoardStyle("#ecdfce", "#997b67", "marble", "emperador", ("#a58469", "#f2dbc0")),
    "Rosso Levanto": BoardStyle("#efd9d8", "#986975", "marble", "rosso", ("#ad737b", "#f2e2d9")),
    "Blue Sodalite": BoardStyle("#dce9ef", "#7085a4", "marble", "sodalite", ("#7094bd", "#dfeaf4")),

    # Brushed and satin-finished metal plates.
    "Brushed Steel": BoardStyle("#d7dde0", "#818c99", "metal", "steel"),
    "Titanium": BoardStyle("#d8e0df", "#839598", "metal", "titanium"),
    "Copper": BoardStyle("#edc4aa", "#ab745a", "metal", "copper"),
    "Brass": BoardStyle("#ecd49b", "#a3834a", "metal", "brass"),
    "Bronze": BoardStyle("#dec9ad", "#93775c", "metal", "bronze"),
    "Silver & Gunmetal": BoardStyle("#d8dee4", "#6b7987", "metal", "gunmetal"),
    "Anodized Blue": BoardStyle("#c8dce8", "#6486ad", "metal", "anodized"),
    "Champagne Gold": BoardStyle("#eee1bd", "#b39b68", "metal", "champagne"),
}

BOARD_FAMILIES = {
    "All finishes": None,
    "Solid colors": "flat",
    "Wood": "wood",
    "Marble": "marble",
    "Metal": "metal",
}


def boards_in_family(family):
    finish = BOARD_FAMILIES.get(family)
    return tuple(name for name, style in BOARDS.items() if finish is None or style.finish == finish)


PIECE_SETS = (
    "Regency", "Modern", "Medallions",
    "Staunton", "Tournament", "Art Deco", "Linework", "Heraldic",
    "Carved Wood", "Steel & Brass", "Marble & Onyx", "Porcelain", "Crystal",
    "Gothic", "Relief", "Notation Tiles", "Retro Pixel", "Neon", "Classic glyphs",
)

PRESETS = {
    "Clubhouse": ("Graphite", "Meadow", "Regency"),
    "The Study": ("Parchment", "Walnut", "Regency"),
    "Arctic": ("Deep Ocean", "Glacier", "Modern"),
    "Forest Lodge": ("Woodland", "Maple", "Regency"),
    "Midnight Club": ("Midnight", "Nightfall", "Modern"),
    "Rosewood": ("Parchment", "Rosewood", "Medallions"),
    "Monochrome": ("High Contrast", "Slate", "Modern"),
    "Foundry": ("Graphite", "Brushed Steel", "Modern"),
    "Copperworks": ("Parchment", "Copper", "Regency"),
    "Marble Hall": ("High Contrast", "Carrara", "Regency"),
    "Palazzo": ("Parchment", "Calacatta Gold", "Medallions"),
    "Mahogany Study": ("Woodland", "Mahogany", "Regency"),
    "Titanium Night": ("Midnight", "Titanium", "Modern"),
    "Tournament Hall": ("Graphite", "Meadow", "Tournament"),
    "Sculptor's Gallery": ("High Contrast", "Nero & Bianco", "Marble & Onyx"),
    "Deco Lounge": ("Parchment", "Champagne Gold", "Art Deco"),
    "Carver's Studio": ("Woodland", "White Oak", "Carved Wood"),
    "Gilded Club": ("Graphite", "Brushed Steel", "Steel & Brass"),
    "Porcelain Palace": ("Parchment", "Calacatta Gold", "Porcelain"),
    "Retro Arcade": ("Midnight", "Nightfall", "Retro Pixel"),
    "Cathedral": ("Midnight", "Rosso Levanto", "Gothic"),
    "Relief Gallery": ("Graphite", "Slate", "Relief"),
    "Notation Club": ("High Contrast", "Meadow", "Notation Tiles"),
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
