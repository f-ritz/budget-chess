"""Windows UI startup and asynchronous opponent handoff smoke test."""
import time
import tempfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from app import App
from engine import Game, WHITE, BLACK
from appearance import Preferences, PRESETS, PIECE_SETS, boards_in_family, load_preferences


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
    temp = tempfile.TemporaryDirectory()
    path = Path(temp.name)/"appearance.json"
    try:
        app = App(root, preferences_path=path)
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

        # Exercise modal settings controls, real preview rendering, theme rebuild,
        # persistence, piece image and legacy glyph drawing, and in-progress game continuity.
        g = app.game
        app.selected = (0,1)
        snapshot = (g.turn, dict(g.cash), repr(g.board), list(g.log))
        app.appearance_dialog()
        root.update()
        dlg = next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=="Appearance")
        def all_children(widget):
            for child in widget.winfo_children():
                yield child
                yield from all_children(child)
        combos = [w for w in all_children(dlg) if isinstance(w,ttk.Combobox)]
        assert len(combos)==5
        combos[0].set("The Study")
        combos[0].event_generate("<<ComboboxSelected>>")
        root.update()
        assert combos[1].get()=="Parchment" and combos[3].get()=="Walnut"
        combos[2].set("Metal")
        combos[2].event_generate("<<ComboboxSelected>>")
        root.update()
        assert tuple(combos[3]["values"])==boards_in_family("Metal")
        assert combos[3].get() in boards_in_family("Metal")
        combos[3].set("Copper")
        combos[3].event_generate("<<ComboboxSelected>>")
        root.update()
        assert combos[0].get()=="Copperworks"
        assert tuple(combos[4]["values"])==PIECE_SETS
        combos[4].set("Steel & Brass")
        combos[4].event_generate("<<ComboboxSelected>>")
        root.update()
        assert combos[0].get()=="Custom"
        next(w for w in all_children(dlg) if isinstance(w,tk.Button) and w.cget("text")=="Apply").invoke()
        root.update()
        assert app.preferences == Preferences("Parchment","Copper","Steel & Brass")
        assert load_preferences(path) == app.preferences
        assert app.game is g and app.selected==(0,1)
        assert snapshot == (g.turn,dict(g.cash),repr(g.board),list(g.log))
        assert "board" in app._art_images
        app.apply_appearance(Preferences("High Contrast","Slate","Classic glyphs"))
        root.update()
        assert app.preferences.pieces == "Classic glyphs"
        assert app.game is g and load_preferences(path)==app.preferences
        app.apply_appearance(Preferences("Midnight","Nightfall","Modern"))
        root.update()
        assert len(app._art_images)>1
        app.apply_appearance(Preferences("Parchment","Calacatta Gold","Medallions"))
        root.update()
        assert len(app._art_images)>1
        # Apply distinct new raster styles and verify all live pieces are recreated.
        for style in ("Staunton","Gothic","Retro Pixel","Notation Tiles","Marble & Onyx"):
            app.apply_appearance(Preferences("Graphite","Meadow",style))
            root.update()
            assert app.preferences.pieces==style
            assert len(app._art_images)>1 and app.game is g
        print("Appearance presets, material-family filter, expanded piece selector, preview, persistence, new rendering modes and game continuity passed.")
    finally:
        root.destroy()
        temp.cleanup()


if __name__ == "__main__":
    main()
