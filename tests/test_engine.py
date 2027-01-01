import unittest
import random
from engine import Game, Piece, RuleError, WHITE, BLACK

class BudgetChessTests(unittest.TestCase):
    def scenario(self, pieces, cash=100):
        game = Game()
        game.board = {sq: Piece(color, kind) for sq, color, kind in pieces}
        game.cash[WHITE] = cash
        return game

    def test_initial_position_and_upkeep(self):
        g = Game()
        self.assertEqual(len(g.board), 32)
        self.assertEqual(g.upkeep(WHITE), 78)
        self.assertEqual(g.upkeep(BLACK), 78)
        self.assertEqual(g.cash, {WHITE: 22, BLACK: 0})

    def test_multiple_moves_and_persistent_cash(self):
        g = Game()
        g.move((4,6),(4,4))
        g.move((0,6),(0,5))
        self.assertEqual(g.cash[WHITE], 7)
        with self.assertRaises(RuleError):
            g.move((4,4),(4,3))
        g.end_turn()
        self.assertEqual(g.cash[BLACK],22)
        g.end_turn()
        self.assertEqual(g.cash[WHITE],29)
        g.move((4,4),(4,3))

    def test_knight_cost_and_unaffordable(self):
        g = Game()
        g.move((1,7),(2,5))
        self.assertEqual(g.cash[WHITE], 7)
        self.assertFalse(g.moves_from((6,7)))
        self.assertTrue(g.moves_from((6,7), affordable=False))
        with self.assertRaises(RuleError):
            g.move((6,7),(5,5))

    def test_linear_and_diagonal_cost(self):
        g = self.scenario([((0,0), WHITE, "R"), ((2,3), WHITE, "B"), ((0,3), BLACK,"P")])
        legal = {m.target:m.cost for m in g.moves_from((0,0))}
        self.assertEqual(legal[(0,3)],15)
        self.assertNotIn((0,4),legal)
        self.assertEqual(next(m.cost for m in g.moves_from((2,3)) if m.target == (5,6)),15)

    def test_dismissal_savings_next_turn(self):
        g = Game()
        g.dismiss((0,7))
        self.assertEqual(g.cash[WHITE],2)
        self.assertEqual(g.upkeep(WHITE),68)
        self.assertEqual(g.turn_upkeep,78)
        self.assertEqual(g.turn_severance,20)
        with self.assertRaises(RuleError):
            g.dismiss((4,7))
        g.end_turn()
        g.end_turn()
        self.assertEqual(g.cash[WHITE],34)

    def test_castling_consumes_both_pieces(self):
        g = self.scenario([((4,7), WHITE,"K"), ((7,7), WHITE,"R"), ((5,0),BLACK,"R")])
        g.move((4,7),(6,7))
        self.assertEqual(g.cash[WHITE],90)
        self.assertEqual(g.board[(5,7)].kind,"R")
        self.assertTrue(g.board[(6,7)].used)
        self.assertTrue(g.board[(5,7)].used)
        self.assertFalse(g.moves_from((5,7)))

    def test_castle_requires_unmoved_rook(self):
        g = self.scenario([((4,7),WHITE,"K"), ((0,7),WHITE,"R")])
        g.board[(0,7)].moved = True
        self.assertNotIn((2,7),[m.target for m in g.moves_from((4,7))])

    def test_en_passant_free_and_multiple_double_steps(self):
        g = self.scenario([((1,3),WHITE,"P"), ((5,3),WHITE,"P"), ((0,1),BLACK,"P"), ((4,1),BLACK,"P")])
        g.cash[BLACK] = 50
        g.end_turn()
        g.move((0,1),(0,3))
        g.move((4,1),(4,3))
        g.end_turn()
        before = g.cash[WHITE]
        g.move((1,3),(0,2))
        g.move((5,3),(4,2))
        self.assertEqual(g.cash[WHITE], before)
        self.assertNotIn((0,3),g.board)
        self.assertNotIn((4,3),g.board)

    def test_en_passant_expires(self):
        g = self.scenario([((1,3),WHITE,"P"), ((0,1),BLACK,"P")])
        g.end_turn()
        g.move((0,1),(0,3))
        g.end_turn()
        self.assertIn((0,2),[m.target for m in g.moves_from((1,3))])
        g.end_turn()
        g.end_turn()
        self.assertNotIn((0,2),[m.target for m in g.moves_from((1,3))])

    def test_promotion_is_free_and_cannot_move_twice(self):
        g = self.scenario([((0,1),WHITE,"P")])
        g.move((0,1),(0,0),"N")
        self.assertEqual(g.board[(0,0)].kind,"N")
        self.assertEqual(g.cash[WHITE],95)
        self.assertEqual(g.upkeep(WHITE),6)
        self.assertFalse(g.moves_from((0,0)))

    def test_king_capture_and_no_check_restrictions(self):
        g = self.scenario([((0,0),WHITE,"K"), ((2,0),BLACK,"K"), ((7,0),BLACK,"R")])
        g.move((0,0),(1,0))
        g.end_turn()
        g.move((2,0),(1,0))
        self.assertEqual(g.winner, BLACK)
        self.assertEqual(g.end_reason, "opposing king captured")
        with self.assertRaises(RuleError):
            g.end_turn()

    def test_random_desertion_reduces_upkeep_and_preserves_king(self):
        g = Game(40, rng=random.Random(42))
        self.assertLess(len(g.board),32)
        self.assertTrue(any(p.color == WHITE and p.kind == "K" for p in g.board.values()))
        self.assertGreaterEqual(g.cash[WHITE],0)
        self.assertLessEqual(g.upkeep(WHITE),40)
        self.assertTrue(any("deserted" in line for line in g.log))

    def test_optional_bankruptcy(self):
        g = Game(70, "bankruptcy")
        self.assertEqual(g.winner,BLACK)
        self.assertEqual(g.end_reason,"White went bankrupt")

    def test_dismissal_prevents_en_passant_ghost(self):
        g = Game()
        g.move((4,6),(4,4))
        g.dismiss((4,4))
        g.end_turn()
        self.assertNotIn((4,4),g.en_passant)

if __name__ == "__main__":
    unittest.main()
