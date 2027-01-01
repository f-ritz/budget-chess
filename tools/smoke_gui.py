"""Windows UI startup and asynchronous opponent handoff smoke test."""
import time
import tkinter as tk
from app import App
from engine import Game, WHITE, BLACK


def wait_for_human(root, app):
    deadline = time.monotonic() + 10
    while app.ai_turn() and time.monotonic() < deadline:
        root.update()
        time.sleep(0.01)
    assert not app.ai_turn(), "Computer did not finish its turn"
    assert app.ai_job is None
    assert app.game.winner or app.end_btn.cget("state") == "normal"


def main():
    root = tk.Tk()
    try:
        app = App(root)
        root.update()
        assert app.game.cash[WHITE] == 22
        assert app.computer_color == BLACK
        app.end_turn()
        assert app.ai_turn()
        assert app.end_btn.cget("state") == "disabled"
        # Manual interaction cannot force a second turn handoff during CPU play.
        app.end_turn()
        assert app.game.turn == BLACK
        wait_for_human(root, app)
        assert app.game.turn == WHITE
        assert app.game.board[(4,0)].color == BLACK
        assert any(p.color == BLACK and p.moved for p in app.game.board.values())

        app.game = Game()
        app.computer_color = WHITE
        app.flipped = True
        app.log_length = 0
        app.refresh()
        app.schedule_ai()
        wait_for_human(root, app)
        assert app.game.turn == BLACK
        assert any(p.color == WHITE and p.moved for p in app.game.board.values())

        app.game = Game()
        app.computer_color = None
        app.log_length = 0
        app.refresh()
        app.end_turn()
        assert app.game.turn == BLACK and app.ai_job is None
        assert app.end_btn.cget("state") == "normal"
        print("Desktop startup, computer turns for both colors and local mode passed.")
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
