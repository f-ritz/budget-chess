"""Budget Chess rules engine. No GUI dependencies."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple, Optional
import random

Square = Tuple[int, int]
WHITE, BLACK = "White", "Black"
UPKEEP = {"P": 2, "N": 6, "B": 6, "R": 10, "Q": 18, "K": 0}
NAMES = dict(P="pawn", N="knight", B="bishop", R="rook", Q="queen", K="king")
PROMOTIONS = ("Q", "R", "B", "N")


def other(color: str) -> str:
    return BLACK if color == WHITE else WHITE


def notation(sq: Square) -> str:
    return chr(97 + sq[0]) + str(8 - sq[1])


def inside(sq: Square) -> bool:
    return all(0 <= n < 8 for n in sq)


@dataclass
class Piece:
    color: str
    kind: str
    moved: bool = False
    used: bool = False


@dataclass(frozen=True)
class Move:
    source: Square
    target: Square
    cost: int
    special: str = ""
    extra: Optional[Square] = None


class RuleError(ValueError):
    pass


class Game:
    def __init__(self, income: int = 100, shortfall: str = "desertion", rng=None):
        if not isinstance(income, int) or income < 5:
            raise ValueError("Income must be a whole number, at least $5.")
        if shortfall not in ("desertion", "bankruptcy"):
            raise ValueError("Unknown shortfall rule.")
        self.income = income
        self.shortfall = shortfall
        self.rng = rng if rng is not None else random.Random()
        self.board: Dict[Square, Piece] = {}
        for color, back, pawn in ((WHITE, 7, 6), (BLACK, 0, 1)):
            for x, kind in enumerate("RNBQKBNR"):
                self.board[(x, back)] = Piece(color, kind)
                self.board[(x, pawn)] = Piece(color, "P")
        self.cash = {WHITE: 0, BLACK: 0}
        self.turn = WHITE
        self.round = 1
        self.winner: Optional[str] = None
        self.end_reason = ""
        self.log = []
        self.en_passant = {}  # opponent's eligible pawn -> its skipped square
        self.double_steps = {}
        self.begin_turn()

    def upkeep(self, color: str) -> int:
        return sum(UPKEEP[p.kind] for p in self.board.values() if p.color == color)

    def log_event(self, message: str):
        self.log.append(message)

    def begin_turn(self):
        c = self.turn
        self.cash[c] += self.income
        self.turn_income = self.income
        self.turn_upkeep = self.upkeep(c)
        self.turn_movement = 0
        self.turn_severance = 0
        self.log_event(f"Round {self.round} — {c} receives ${self.income}")
        if self.cash[c] < self.turn_upkeep and self.shortfall == "bankruptcy":
            self.finish(other(c), f"{c} went bankrupt")
            return
        while self.cash[c] < self.upkeep(c):
            candidates = [sq for sq, p in self.board.items() if p.color == c and UPKEEP[p.kind] > 0]
            if not candidates:
                break
            sq = self.rng.choice(candidates)
            p = self.board.pop(sq)
            self.log_event(f"{c}: {NAMES[p.kind]} at {notation(sq)} deserted (unpaid upkeep)")
        self.turn_upkeep = self.upkeep(c)
        self.cash[c] -= self.turn_upkeep
        self.log_event(f"{c}: upkeep −${self.turn_upkeep} · available ${self.cash[c]}")
        for p in self.board.values():
            if p.color == c:
                p.used = False

    def finish(self, winner: str, reason: str):
        self.winner = winner
        self.end_reason = reason
        self.log_event(f"{winner} wins — {reason}")

    def moves_from(self, source: Square, affordable: bool = True):
        p = self.board.get(source)
        if self.winner or not p or p.color != self.turn or p.used:
            return []
        moves = []
        x, y = source

        def add(target, cost, special="", extra=None):
            if not inside(target):
                return
            occupant = self.board.get(target)
            if occupant and occupant.color == p.color:
                return
            if not affordable or cost <= self.cash[p.color]:
                moves.append(Move(source, target, cost, special, extra))

        if p.kind == "P":
            step, home = (-1, 6) if p.color == WHITE else (1, 1)
            one, two = (x, y + step), (x, y + 2 * step)
            if inside(one) and one not in self.board:
                add(one, 5)
                if y == home and not p.moved and two not in self.board:
                    add(two, 10, "double")
            for dx in (-1, 1):
                target, victim = (x + dx, y + step), (x + dx, y)
                occupant = self.board.get(target)
                if occupant and occupant.color != p.color:
                    add(target, 5)
                elif target not in self.board and self.en_passant.get(victim) == target:
                    v = self.board.get(victim)
                    if v and v.kind == "P" and v.color != p.color:
                        add(target, 0, "en_passant", victim)
        elif p.kind == "N":
            for dx, dy in ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)):
                add((x + dx, y + dy), 15)
        else:
            orth = ((1, 0), (-1, 0), (0, 1), (0, -1))
            diag = ((1, 1), (-1, 1), (1, -1), (-1, -1))
            ds = orth if p.kind == "R" else diag if p.kind == "B" else orth + diag
            for dx, dy in ds:
                for d in range(1, 2 if p.kind == "K" else 8):
                    target = (x + d * dx, y + d * dy)
                    if not inside(target):
                        break
                    add(target, 5 * d)
                    if target in self.board:
                        break
            home = 7 if p.color == WHITE else 0
            if p.kind == "K" and source == (4, home) and not p.moved:
                for rx, tx, gap in ((7, 6, (5, 6)), (0, 2, (1, 2, 3))):
                    rook = self.board.get((rx, home))
                    if (rook and rook.kind == "R" and rook.color == p.color
                        and not rook.moved and not rook.used
                        and all((gx, home) not in self.board for gx in gap)):
                        add((tx, home), 10, "castle", (rx, home))
        return moves

    def move(self, source: Square, target: Square, promotion: str = "Q"):
        chosen = next((m for m in self.moves_from(source) if m.target == target), None)
        if chosen is None:
            raise RuleError("That move is unavailable or unaffordable.")
        p = self.board[source]
        promotes = p.kind == "P" and target[1] in (0, 7)
        if promotes and promotion not in PROMOTIONS:
            raise RuleError("Choose a queen, rook, bishop or knight.")
        victim_sq = chosen.extra if chosen.special == "en_passant" else target
        captured = self.board.pop(victim_sq, None)
        self.en_passant.pop(victim_sq, None)
        del self.board[source]
        self.board[target] = p
        p.used = p.moved = True
        self.cash[self.turn] -= chosen.cost
        self.turn_movement += chosen.cost
        original_kind = p.kind
        if chosen.special == "castle":
            rook = self.board.pop(chosen.extra)
            rook.used = rook.moved = True
            self.board[(5 if target[0] == 6 else 3, target[1])] = rook
        if chosen.special == "double":
            self.double_steps[target] = (source[0], (source[1] + target[1]) // 2)
        if promotes:
            p.kind = promotion
        detail = f" · captured {NAMES[captured.kind]}" if captured else ""
        if chosen.special in ("castle", "en_passant"):
            detail += f" · {chosen.special.replace('_', ' ')}"
        if promotes:
            detail += f" · promoted to {NAMES[promotion]}"
        self.log_event(f"{self.turn}: {NAMES[original_kind]} {notation(source)} → {notation(target)} · ${chosen.cost}{detail}")
        if captured and captured.kind == "K":
            self.finish(self.turn, "opposing king captured")

    def dismiss(self, sq: Square):
        p = self.board.get(sq)
        if self.winner or not p or p.color != self.turn or p.kind == "K":
            raise RuleError("Select one of your non-king pieces.")
        cost = 2 * UPKEEP[p.kind]
        if self.cash[self.turn] < cost:
            raise RuleError(f"Insufficient cash for ${cost} severance.")
        self.cash[self.turn] -= cost
        self.turn_severance += cost
        del self.board[sq]
        self.double_steps.pop(sq, None)
        self.log_event(f"{self.turn}: dismissed {NAMES[p.kind]} at {notation(sq)} · ${cost}")

    def end_turn(self):
        if self.winner:
            raise RuleError("The game is over.")
        self.log_event(f"{self.turn} ends turn · ${self.cash[self.turn]} carried forward")
        self.en_passant = self.double_steps
        self.double_steps = {}
        self.turn = other(self.turn)
        if self.turn == WHITE:
            self.round += 1
        self.begin_turn()
