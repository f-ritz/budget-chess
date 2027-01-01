<div align="center">

<img src="docs/budget-chess-logo.png" alt="Budget Chess" width="96">

# Budget Chess

**Chess with logistics.**

*Build your treasury. Maintain your pieces. Make every move count.*

[![Windows x64](https://img.shields.io/badge/platform-Windows%20x64-447eaa)](https://github.com/f-ritz/budget-chess/releases/latest)
[![Latest release](https://img.shields.io/github/v/release/f-ritz/budget-chess?label=release&color=448a66)](https://github.com/f-ritz/budget-chess/releases/latest)
[![License](https://img.shields.io/badge/license-MIT-777)](LICENSE)

[**Download for Windows**](https://github.com/f-ritz/budget-chess/releases/latest/download/BudgetChess-Setup-x64.exe) · [Portable edition](https://github.com/f-ritz/budget-chess/releases/latest/download/BudgetChess-Portable-x64.exe) · [Release notes](https://github.com/f-ritz/budget-chess/releases)

</div>

Budget Chess is a standalone, offline chess variant in which every piece has a cost. Income, maintenance, movement fees and severance transform familiar chess into a game of resource management and positional strategy.

A large army gives you options, but it also drains your treasury. Save money for a decisive turn, trade material to lower upkeep, or deploy several pieces at once. The objective is simple: **capture the opposing king.**

![Three examples of in-game board and piece artwork: Walnut with Staunton, Brushed Steel with Steel & Brass, and Calacatta Gold with Porcelain](docs/board-gallery.jpg)

*Artwork preview rendered using Budget Chess's actual board and piece sets.*

## Features

- **A turn-based economy.** Earn income, pay upkeep, carry cash between turns and choose how much to spend.
- **Multi-move turns.** Move as many different pieces as your budget allows, but never move one piece twice in a turn.
- **Solo and local multiplayer.** Play either color against a built-in computer opponent, or share a board with a second player.
- **Custom match rules.** Configure per-turn income and choose random desertion or bankruptcy when upkeep cannot be paid.
- **An extensive appearance collection.** 31 boards, 19 piece sets, six interface themes and 23 coordinated presets with live previews.
- **Offline play.** No account, subscription or internet connection is required to play.

## Download & play

| Edition | Download | Description |
|---|---|---|
| Windows installer | [Download](https://github.com/f-ritz/budget-chess/releases/latest/download/BudgetChess-Setup-x64.exe) | Installs Budget Chess for the current user; creates a Start Menu shortcut and optional desktop shortcut. |
| Portable | [Download](https://github.com/f-ritz/budget-chess/releases/latest/download/BudgetChess-Portable-x64.exe) | Run the standalone executable without installing. |

Both editions target **64-bit Windows**. The executables are unsigned, so Windows SmartScreen may display an unrecognized-publisher warning.

Open the game, select **New game** to choose an opponent and match settings, and start playing. Select a piece to reveal affordable destinations and move prices. Choose **End turn** when you are satisfied with your moves, or pass to save your cash. Use **Appearance** to personalize the board at any time.

## How to play

Every player starts with the standard chess position and a treasury of $0. At the beginning of each turn, the player receives $100 by default and pays maintenance on every surviving piece.

### The economy

| Piece | Upkeep per turn | Dismissal fee |
|---|---:|---:|
| Pawn | $2 | $4 |
| Knight | $6 | $12 |
| Bishop | $6 | $12 |
| Rook | $10 | $20 |
| Queen | $18 | $36 |
| King | Free | Cannot dismiss |

A complete starting position costs **$78 per turn**, leaving $22 available on the first turn. Unspent cash accumulates between turns. Voluntarily dismissing a piece costs twice its upkeep and lowers future expenses beginning on the next turn.

### Movement and victory

| Action | Cost |
|---|---:|
| Standard move | $5 per square traveled |
| Knight move | $15 |
| Castling | $10 total |
| En passant | Free |
| Promotion | No additional charge |

- Standard chess piece geometry and blocking rules apply. Diagonal travel counts each diagonal square as one step.
- Each piece can move once per turn. A player may move several different pieces, or pass entirely.
- Castling requires an unmoved king and rook with empty intervening squares; both pieces' moves are consumed.
- Each eligible double-step pawn remains vulnerable to en passant throughout the next opposing turn.
- Promotion to queen, rook, bishop or knight incurs no extra fee; the new upkeep applies on the next turn.
- **Victory requires actual king capture.** Conventional check, checkmate, stalemate and attack-based castling restrictions do not apply.
- In low-income matches, unpaid upkeep can trigger random non-king desertion or immediate defeat, depending on the selected shortfall rule. The standard starting position is affordable at the default $100 income; promotion can increase upkeep later in a match.

## Make it yours

Mix and match **31 board finishes × 19 piece styles × 6 interface themes** for 3,534 possible combinations. Preferences persist between launches, and styles may be changed mid-match without affecting the game.

| Boards | Piece sets | Interface themes |
|---|---|---|
| 5 solid-color palettes | Rounded, sculpted and tournament pieces | Graphite |
| 10 hardwood finishes | Art Deco, Gothic and other graphic designs | Parchment |
| 8 marbles with mineral veining | Wood, metal, marble, porcelain and crystal | Deep Ocean |
| 8 brushed metal finishes | Heraldic, medallion and notation tiles | Woodland |
| | Retro Pixel and Neon | Midnight |
| | Classic glyphs | High Contrast |

<details>
<summary><strong>View the complete appearance catalog</strong></summary>

**Boards**

- Solid: Meadow, Glacier, Slate, Nightfall, Sandstone.
- Wood: Walnut, Maple, Rosewood, White Oak, Cherry, Mahogany, Teak, Birch, Zebrawood, Burlwood.
- Marble: Marble, Carrara, Calacatta Gold, Nero & Bianco, Verde Alpi, Emperador, Rosso Levanto, Blue Sodalite.
- Metal: Brushed Steel, Titanium, Copper, Brass, Bronze, Silver & Gunmetal, Anodized Blue, Champagne Gold.

**Piece sets**

Regency, Modern, Medallions, Staunton, Tournament, Art Deco, Linework, Heraldic, Carved Wood, Steel & Brass, Marble & Onyx, Porcelain, Crystal, Gothic, Relief, Notation Tiles, Retro Pixel, Neon and Classic glyphs.

</details>

The artwork is original and procedurally generated. Textured boards and pieces scale with the game window, while move-price indicators and outlines help retain readability across finishes.

## Computer opponent

The built-in opponent uses the same movement, treasury and upkeep rules as a human player. Its lightweight offline heuristic evaluates affordable moves, captures, king safety, development and promotion, and can retain funds between turns. It does not use an external AI service.

It evaluates individual moves rather than searching complete multi-move turn combinations and does not strategically dismiss pieces. Local two-player play is available for human-versus-human matches. Network multiplayer and saved matches are not supported.

## Development

Budget Chess is written in Python with Tkinter and Pillow. It includes an independent rules engine, offline computer opponent and procedural artwork renderer.

**Run from source**

Requires Python 3.10 or later with Tkinter.

```bash
python -m pip install pillow
python app.py
```

**Run the test suite**

```bash
python -m unittest discover -s tests -v
```

The Windows release workflow runs the automated tests and desktop UI smoke tests before packaging the standalone executable and installer.

## License

Budget Chess is released under the [MIT License](LICENSE).

[Report an issue](https://github.com/f-ritz/budget-chess/issues) · [View releases](https://github.com/f-ritz/budget-chess/releases)
