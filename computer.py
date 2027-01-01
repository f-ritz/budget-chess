"""Lightweight offline opponent for Budget Chess.

The computer evaluates affordable individual moves and replans after each
action. It is deliberately not a full-turn search engine.
"""
from __future__ import annotations

from copy import copy
from dataclasses import dataclass
from typing import Optional

from engine import Game, Move, Piece, Square, UPKEEP, WHITE, other

VALUE = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 1000}


@dataclass(frozen=True)
class Choice:
    move: Move
    promotion: str = "Q"


def simulation(game: Game) -> Game:
    """Isolate mutable game data without copying an ever-growing play log."""
    clone = copy(game)
    clone.board = {sq: copy(p) for sq, p in game.board.items()}
    clone.cash = game.cash.copy()
    clone.en_passant = game.en_passant.copy()
    clone.double_steps = game.double_steps.copy()
    clone.log = []
    return clone


def enemy_threats(game: Game, color: str) -> tuple[bool, float]:
    """Estimate next-turn direct captures, including free en passant.

    This is an approximation of the opponent's entire next turn: a sequence
    that first opens a blocked line is not searched.
    """
    opponent = other(color)
    projected = simulation(game)
    projected.turn = opponent
    projected.cash[opponent] = max(
        0, game.cash[opponent] + game.income - game.upkeep(opponent)
    )
    projected.en_passant = game.double_steps.copy()
    for piece in projected.board.values():
        if piece.color == opponent:
            piece.used = False

    threatened = set()
    for source, piece in projected.board.items():
        if piece.color != opponent:
            continue
        for move in projected.moves_from(source):
            target = move.extra if move.special == "en_passant" else move.target
            victim = projected.board.get(target)
            if victim and victim.color == color:
                if victim.kind == "K":
                    return True, 0.0
                threatened.add(target)
    return False, sum(VALUE[projected.board[sq].kind] for sq in threatened)


def positional(piece: Piece, sq: Square) -> float:
    x, y = sq
    center = 7 - abs(x - 3.5) - abs(y - 3.5)
    advance = 6 - y if piece.color == WHITE else y - 1
    if piece.kind == "P":
        return 1.65 * advance + 0.75 * center
    if piece.kind in ("N", "B"):
        return 1.2 * center + (2.4 if piece.moved else 0)
    if piece.kind == "R":
        return 0.4 * center + (0.8 if piece.moved else 0)
    if piece.kind == "Q":
        return 0.25 * center
    # Keep the king near its home rank while material remains.
    return -0.6 * max(0, advance)


def choose_action(game: Game) -> Optional[Choice]:
    """Return a legal, affordable action, or None to bank the remaining cash."""
    if game.winner:
        return None
    color = game.turn
    candidates = [move for sq, p in game.board.items() if p.color == color
                  for move in game.moves_from(sq)]
    if not candidates:
        return None

    def capture(move):
        return game.board.get(move.extra if move.special == "en_passant" else move.target)

    # Actual king capture wins immediately, regardless of self-exposure.
    for move in candidates:
        victim = capture(move)
        if victim and victim.kind == "K":
            return Choice(move)

    king_threatened, loose_before = enemy_threats(game, color)
    best = None
    best_score = float("-inf")
    best_king_threat = True
    available = game.cash[color]
    cost_weight = 0.22 if available < 30 else 0.15 if available < 75 else 0.08
    for move in candidates:
        piece = game.board[move.source]
        victim = capture(move)
        promote = piece.kind == "P" and move.target[1] in (0, 7)
        for promotion in ("Q", "R", "B", "N") if promote else ("Q",):
            trial = simulation(game)
            trial.move(move.source, move.target, promotion)
            king_after, loose_after = enemy_threats(trial, color)
            score = (
                (VALUE[victim.kind] * 5.0 if victim else 0)
                + positional(trial.board[move.target], move.target)
                - positional(piece, move.source)
                - move.cost * cost_weight
                + (4.0 if move.special == "castle" else 0)
                + (loose_before - loose_after) * 1.8
            )
            if promote:
                score += 5.0 * (VALUE[promotion] - 1) - 0.4 * (UPKEEP[promotion] - UPKEEP["P"])
                # In austere matches, avoid promotion-driven insolvency.
                if trial.upkeep(color) > game.income + trial.cash[color]:
                    score -= 2.5 * (trial.upkeep(color) - game.income - trial.cash[color])
            if king_after:
                score -= 250.0
            elif king_threatened:
                score += 250.0
            if score > best_score:
                best_score = score
                best = Choice(move, promotion)
                best_king_threat = king_after

    # A small spending threshold rewards saving over pointless shuffling.
    if best_score > 0.15:
        return best
    # If a king is already threatened, try even a partial defensive action;
    # the next action will be reevaluated from the resulting position.
    if king_threatened and best is not None:
        return best
    # Put accumulated reserves to use rather than passing indefinitely.
    if available >= 50 and not best_king_threat and not any(
        p.color == color and p.used for p in game.board.values()
    ):
        return best
    return None


def play_turn(game: Game) -> int:
    """Non-GUI helper for tests and automated local play."""
    if game.winner:
        return 0
    actions = 0
    while not game.winner:
        choice = choose_action(game)
        if choice is None:
            game.end_turn()
            break
        game.move(choice.move.source, choice.move.target, choice.promotion)
        actions += 1
    return actions
