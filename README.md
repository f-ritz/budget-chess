# Budget Chess

**Chess with logistics!** Budget Chess is a lightweight, standalone Windows desktop game for solo or local two-player matches. A standard chess board meets a persistent economy: pay upkeep, move within your treasury, and decide which pieces are worth keeping.

## Downloads

[Windows releases](https://github.com/f-ritz/budget-chess/releases) — the x64 installer adds a Start Menu shortcut and an optional desktop shortcut. The portable executable requires no installation. Initial builds are unsigned and may trigger a SmartScreen warning.

## Computer opponent

By default, you play White against the built-in computer. Select **New game** to play Black against the computer or choose local two-player mode. The offline opponent uses the same legal moves, treasury and upkeep rules as a human. It evaluates affordable moves one at a time, prioritizing captures, king safety, promotion and development, while considering movement cost and sometimes passing to retain cash. It does not search complete multi-move turns or strategically dismiss pieces yet.

## Rules

A match normally starts with zero reserves and a standard chess position. At the start of each player's turn, they receive $100 and pay upkeep on their surviving pieces. Unspent funds accumulate.

| Piece | Turn upkeep | Voluntary dismissal |
|---|---:|---:|
| Pawn | $2 | $4 |
| Knight | $6 | $12 |
| Bishop | $6 | $12 |
| Rook | $10 | $20 |
| Queen | $18 | $36 |
| King | $0 | Not allowed |

Starting upkeep is $78, leaving $22 on the first turn. Dismissal costs twice upkeep and reduces upkeep from the next turn onward.

- Move multiple different pieces each turn; each piece can move only once.
- Standard movement geometry and blocking rules apply. Each square of travel (including a diagonal square) costs $5; knights cost $15.
- Castling costs $10 total and uses both the king and rook's moves. They must be unmoved, and intervening squares must be empty.
- En passant costs $0. Every eligible double-step pawn may be captured during the entire next opposing turn, subject to the normal geometric conditions.
- Promotion to queen, rook, bishop or knight has no extra charge; the new piece's upkeep applies next turn.
- You may end the turn without moving any pieces. Cash carries over.
- The goal is **actual king capture**. Traditional check, checkmate, stalemate and attack restrictions on castling do not apply.
- A match can optionally use another income level. If a player cannot pay upkeep, randomly selected non-king pieces desert until upkeep becomes affordable, or the player immediately loses if bankruptcy mode was selected. These are alternate match settings; default income makes shortfalls impossible.

## Running from source

Requires Python 3.10 or later, with Tkinter. No third-party runtime packages are needed.

```bash
python app.py
python -m unittest discover -s tests -v
```

For Windows packaging, the GitHub Actions workflow runs the game-engine tests, generates an original application icon, builds a standalone executable through PyInstaller and creates a per-user Inno Setup installer.

## Status

Version 0.2.0 supports a built-in computer opponent and hot-seat local multiplayer. Network multiplayer and match persistence are not included yet.
