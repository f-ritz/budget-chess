import unittest

from computer import choose_action, play_turn
from engine import Game, Piece, WHITE, BLACK


class ComputerTests(unittest.TestCase):
    def scenario(self, pieces, cash=100, turn=WHITE):
        g = Game()
        g.board = {sq: Piece(color, kind) for sq, color, kind in pieces}
        g.turn = turn
        g.cash[turn] = cash
        return g

    def test_opener_makes_multiple_affordable_moves(self):
        g = Game()
        actions = play_turn(g)
        self.assertGreaterEqual(actions, 2)
        self.assertGreaterEqual(g.cash[WHITE], 0)
        self.assertEqual(g.turn, BLACK)

    def test_king_capture_has_priority(self):
        g = self.scenario([((0,0), WHITE,"K"), ((7,7),WHITE,"R"),
                           ((7,1),BLACK,"K"), ((5,7),BLACK,"Q")])
        action = choose_action(g)
        self.assertEqual(action.move.target, (7,1))
        self.assertEqual(play_turn(g), 1)
        self.assertEqual(g.winner, WHITE)

    def test_captures_valuable_piece(self):
        g = self.scenario([((0,0), WHITE,"K"), ((4,4),WHITE,"R"),
                           ((7,1),BLACK,"K"), ((4,1),BLACK,"Q")])
        choice = choose_action(g)
        self.assertEqual(choice.move.target,(4,1))

    def test_escapes_direct_king_threat(self):
        g = self.scenario([((4,7),WHITE,"K"), ((7,7),WHITE,"R"),
                           ((4,0),BLACK,"R"), ((0,0),BLACK,"K")], cash=10)
        choice = choose_action(g)
        self.assertEqual(choice.move.source, (4,7))
        self.assertNotEqual(choice.move.target[0],4)

    def test_free_en_passant_with_no_money(self):
        g = self.scenario([((1,3),WHITE,"P"), ((0,3),BLACK,"P"),
                           ((4,7),WHITE,"K"), ((4,0),BLACK,"K")], cash=0)
        g.en_passant = {(0,3):(0,2)}
        choice = choose_action(g)
        self.assertEqual(choice.move.special, "en_passant")
        self.assertEqual(choice.move.cost, 0)

    def test_promotion(self):
        g = self.scenario([((0,1),WHITE,"P"), ((7,7),WHITE,"K"),
                           ((4,4),BLACK,"K")], cash=5)
        choice = choose_action(g)
        self.assertEqual(choice.move.target,(0,0))
        self.assertEqual(choice.promotion,"Q")

    def test_pass_with_no_cash(self):
        g = self.scenario([((0,0),WHITE,"K"), ((7,7),BLACK,"K")], cash=0)
        self.assertIsNone(choose_action(g))
        self.assertEqual(play_turn(g),0)
        self.assertEqual(g.turn,BLACK)

    def test_selection_does_not_mutate_live_game(self):
        g = Game()
        before = (repr(g.board), dict(g.cash), list(g.log), g.en_passant.copy(), g.double_steps.copy())
        choose_action(g)
        after = (repr(g.board), dict(g.cash), list(g.log), g.en_passant.copy(), g.double_steps.copy())
        self.assertEqual(before,after)

    def test_self_play_keeps_engine_invariants(self):
        g = Game()
        moves = 0
        for _ in range(40):
            if g.winner:
                break
            actions = play_turn(g)
            self.assertLessEqual(actions,16)
            moves += actions
            self.assertTrue(all(balance >= 0 for balance in g.cash.values()))
        self.assertGreater(moves, 10)

if __name__ == "__main__":
    unittest.main()
