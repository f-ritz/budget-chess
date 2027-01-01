"""Budget Chess desktop application."""
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from engine import Game, WHITE, BLACK, NAMES, UPKEEP, RuleError, notation
from computer import choose_action
from PIL import ImageTk
from appearance import (THEMES, BOARDS, BOARD_FAMILIES, boards_in_family, PIECE_SETS, PRESETS, Preferences, load_preferences, save_preferences)
from artwork import board_image, piece_image

VERSION = "0.4.0"
PIECES = {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}
FONT = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
PIECE_FONT = "Segoe UI Symbol" if sys.platform == "win32" else "DejaVu Sans"


def dollars(n):
    return f"${n:,}"


class App:
    def __init__(self, root, preferences_path=None):
        self.root = root
        self.preferences_path = preferences_path
        self.preferences = load_preferences(preferences_path)
        self.ui = THEMES[self.preferences.theme]
        self._art_key = None
        self._art_images = {}
        self.last_move = None
        root.title(f"Budget Chess {VERSION}")
        root.configure(bg=self.ui.bg)
        root.geometry("1180x815")
        root.minsize(880, 620)
        icon = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "budget-chess.ico"
        if icon.exists():
            try:
                root.iconbitmap(str(icon))
            except tk.TclError:
                pass
        self.game = Game()
        self.computer_color = BLACK
        self.ai_job = None
        self.ai_paused = False
        self.selected = None
        self.flipped = False
        self.board_size = 0
        self.board_origin = (0, 0)
        self.square_size = 1
        self.status = tk.StringVar(value="You play White. Select a piece to begin.")
        self.configure_styles()
        self.build()
        self.refresh()
        root.bind("<Escape>", lambda e: self.clear_selection())
        root.bind("<Control-n>", lambda e: self.new_game())
        root.bind("<Return>", lambda e: self.end_turn() if e.widget == self.canvas else None)

    def configure_styles(self):
        self.root.configure(bg=self.ui.bg)
        u = self.ui
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TCombobox", background=u.line, fieldbackground=u.surface,
                        foreground=u.text, arrowcolor=u.text, bordercolor=u.line,
                        lightcolor=u.line, darkcolor=u.line, padding=6)
        style.map("TCombobox", fieldbackground=[("readonly",u.surface)],
                  foreground=[("readonly",u.text)], selectbackground=[("readonly",u.surface)],
                  selectforeground=[("readonly",u.text)])
        style.configure("TSpinbox", background=u.line, fieldbackground=u.surface, foreground=u.text,
                        bordercolor=u.line, arrowcolor=u.text)
        style.configure("TRadiobutton", background=u.panel, foreground=u.text, font=(FONT,10))
        style.map("TRadiobutton", background=[("active",u.panel)], foreground=[("active",u.text)])
        style.configure("Vertical.TScrollbar", background=u.line, troughcolor=u.surface,
                        arrowcolor=u.muted, bordercolor=u.surface)
        self.root.option_add("*TCombobox*Listbox.background",u.surface)
        self.root.option_add("*TCombobox*Listbox.foreground",u.text)
        self.root.option_add("*TCombobox*Listbox.selectBackground",u.accent)
        self.root.option_add("*TCombobox*Listbox.selectForeground",u.accent_text)

    def button(self, parent, text, command, primary=False):
        u = self.ui
        return tk.Button(parent, text=text, command=command, bg=u.accent if primary else u.line,
                         fg=u.accent_text if primary else u.text,
                         activebackground=u.accent if primary else u.hover,
                         activeforeground=u.accent_text if primary else u.text, disabledforeground=u.disabled,
                         font=(FONT, 10, "bold"), relief="flat", bd=0, padx=13, pady=8,
                         highlightthickness=0, cursor="hand2")

    def label(self, parent, text="", color=None, size=10, bold=False, bg=None, **kwargs):
        return tk.Label(parent, text=text, fg=color or self.ui.text, bg=bg or self.ui.panel,
                        font=(FONT, size, "bold" if bold else "normal"), **kwargs)

    def build(self):
        top = self.toolbar = tk.Frame(self.root, bg=self.ui.bg)
        top.pack(fill="x", padx=22, pady=(18, 12))
        brand = tk.Frame(top, bg=self.ui.bg)
        brand.pack(side="left")
        self.label(brand, "Budget Chess", self.ui.text, 23, True, self.ui.bg).pack(anchor="w")
        self.label(brand, "Chess with logistics", self.ui.muted, 10, bg=self.ui.bg).pack(anchor="w")
        self.button(top, "New game", self.new_game).pack(side="right", padx=(8, 0))
        self.button(top, "Appearance", self.appearance_dialog).pack(side="right", padx=(8, 0))
        self.button(top, "Rules", self.rules).pack(side="right", padx=(8, 0))
        self.button(top, "Flip board", self.flip).pack(side="right")

        main = self.main_frame = tk.Frame(self.root, bg=self.ui.bg)
        main.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        main.grid_columnconfigure(0, weight=1, minsize=400)
        main.grid_columnconfigure(1, weight=0, minsize=324)
        main.grid_rowconfigure(0, weight=1)
        board_area = tk.Frame(main, bg=self.ui.bg)
        board_area.grid(row=0, column=0, sticky="nsew", padx=(0, 18))
        self.turn_banner = self.label(board_area, "", self.ui.text, 14, True, self.ui.bg)
        self.turn_banner.pack(anchor="w", pady=(0, 7))
        self.canvas = tk.Canvas(board_area, bg=self.ui.bg, highlightthickness=0, takefocus=True)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.bind("<Button-1>", self.click)
        self.label(board_area, "", self.ui.muted, 10, bg=self.ui.bg, textvariable=self.status, wraplength=620, justify="left").pack(anchor="w", pady=(5, 0))

        side = tk.Frame(main, bg=self.ui.panel, padx=15, pady=15, width=324)
        side.grid(row=0, column=1, sticky="nsew")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(7, weight=1)
        self.label(side, "TREASURIES", self.ui.muted, 10, True).grid(row=0, column=0, sticky="w")
        self.players = {}
        stats = tk.Frame(side, bg=self.ui.panel)
        stats.grid(row=1, column=0, sticky="ew", pady=(7, 13))
        stats.grid_columnconfigure((0, 1), weight=1, uniform="players")
        for i, color in enumerate((WHITE, BLACK)):
            card = tk.Frame(stats, bg=self.ui.surface, padx=10, pady=10, highlightthickness=1)
            card.grid(row=0, column=i, sticky="ew", padx=(0, 5) if i == 0 else (5, 0))
            name = self.label(card, color, self.ui.muted, 10, True, self.ui.surface)
            name.pack(anchor="w")
            cash = self.label(card, "", self.ui.accent, 21, True, self.ui.surface)
            cash.pack(anchor="w")
            upkeep = self.label(card, "", self.ui.muted, 9, bg=self.ui.surface)
            upkeep.pack(anchor="w")
            self.players[color] = (card, name, cash, upkeep)
        self.label(side, "CURRENT TURN", self.ui.muted, 10, True).grid(row=2, column=0, sticky="w")
        ledger = tk.Frame(side, bg=self.ui.panel)
        ledger.grid(row=3, column=0, sticky="ew", pady=(5, 10))
        ledger.grid_columnconfigure(1, weight=1)
        self.ledger = {}
        for i, (key, title) in enumerate((("income", "Income"), ("upkeep", "Upkeep paid"), ("move", "Movement"), ("severance", "Severance"))):
            self.label(ledger, title, self.ui.muted).grid(row=i, column=0, sticky="w", pady=2)
            val = self.label(ledger, "", self.ui.text, 11, True)
            val.grid(row=i, column=1, sticky="e")
            self.ledger[key] = val

        actions = tk.Frame(side, bg=self.ui.surface, padx=10, pady=10)
        actions.grid(row=4, column=0, sticky="ew", pady=(0, 10))
        self.selection_label = self.label(actions, "Select a piece", self.ui.text, 10, True, self.ui.surface, wraplength=250, justify="left")
        self.selection_label.pack(anchor="w")
        self.dismiss_btn = self.button(actions, "Dismiss piece", self.dismiss)
        self.dismiss_btn.pack(fill="x", pady=(8, 0))
        self.end_btn = self.button(side, "End turn", self.end_turn, primary=True)
        self.end_btn.grid(row=5, column=0, sticky="ew", pady=(0, 12))
        self.label(side, "TURN HISTORY", self.ui.muted, 10, True).grid(row=6, column=0, sticky="w")
        logbox = tk.Frame(side, bg=self.ui.surface)
        logbox.grid(row=7, column=0, sticky="nsew", pady=(6, 0))
        scroll = ttk.Scrollbar(logbox)
        scroll.pack(side="right", fill="y")
        self.history = tk.Text(logbox, bg=self.ui.surface, fg=self.ui.text, font=(FONT, 9), relief="flat", padx=8, pady=7,
                               wrap="word", height=6, state="disabled", yscrollcommand=scroll.set,
                               highlightthickness=0)
        self.history.pack(fill="both", expand=True)
        scroll.configure(command=self.history.yview)
        self.log_length = 0

    def display_square(self, sq):
        return (7 - sq[0], 7 - sq[1]) if self.flipped else sq

    def draw_glyph(self, canvas, kind, color, a, b, tile):
        glyph = PIECES[kind]
        fill = "#fff8eb" if color == WHITE else "#202e36"
        outline = "#364345" if color == WHITE else "#eee2ce"
        center = (a+tile/2, b+tile/2-2)
        font = (PIECE_FONT, -max(12,int(tile*.78)))
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
            canvas.create_text(center[0]+dx,center[1]+dy,text=glyph,font=font,fill=outline)
        canvas.create_text(*center,text=glyph,font=font,fill=fill)

    def draw(self):
        c = self.canvas
        c.delete("all")
        w,h = c.winfo_width(),c.winfo_height()
        if min(w,h) < 60:
            return
        size = max(8,(min(w,h)-42)//8*8)
        self.board_size = size
        s = self.square_size = size//8
        ox,oy = (w-size)//2,(h-size)//2
        self.board_origin = ox,oy
        key = (self.preferences.board,self.preferences.pieces,size)
        if self._art_key != key:
            self._art_key = key
            self._art_images = {"board": ImageTk.PhotoImage(board_image(self.preferences.board,size),master=self.root)}
        c.create_rectangle(ox-3,oy-3,ox+size+3,oy+size+3,fill=self.ui.line,outline="")
        c.create_image(ox,oy,image=self._art_images["board"],anchor="nw")
        moves = {m.target:m for m in self.game.moves_from(self.selected)} if self.selected else {}
        unpriced = {m.target:m for m in self.game.moves_from(self.selected,affordable=False)} if self.selected else {}
        for y in range(8):
            for x in range(8):
                sq=(x,y)
                dx,dy=self.display_square(sq)
                a,b=ox+dx*s,oy+dy*s
                p=self.game.board.get(sq)
                if self.last_move and sq in self.last_move:
                    c.create_rectangle(a+2,b+2,a+s-2,b+s-2,outline="#dfb64c",width=max(2,s//24))
                if sq == self.selected:
                    c.create_rectangle(a+2,b+2,a+s-2,b+s-2,outline="#302c23",width=max(3,s//15))
                    c.create_rectangle(a+4,b+4,a+s-4,b+s-4,outline="#f5d079",width=max(2,s//22))
                if p:
                    if self.preferences.pieces == "Classic glyphs":
                        self.draw_glyph(c,p.kind,p.color,a,b,s)
                    else:
                        sprite=(p.kind,p.color)
                        if sprite not in self._art_images:
                            self._art_images[sprite]=ImageTk.PhotoImage(
                                piece_image(p.kind,p.color,self.preferences.pieces,s),master=self.root)
                        c.create_image(a,b,image=self._art_images[sprite],anchor="nw")
                    if p.color == self.game.turn and p.used:
                        r=max(3,s//15)
                        c.create_oval(a+6,b+6,a+6+2*r,b+6+2*r,fill="#2d6860",outline="#e8eee4",width=1)
                if sq in moves:
                    move=moves[sq]
                    if p and p.color != self.game.turn:
                        c.create_rectangle(a+2,b+2,a+s-2,b+s-2,outline="#a13f3d",width=max(3,s//16))
                    elif not p:
                        r=max(4,s//9)
                        c.create_oval(a+s/2-r,b+s/2-r,a+s/2+r,b+s/2+r,fill="#426856",outline="#eef2df",width=1)
                    # A contrast-safe fee chip readable over any palette.
                    chip_w=max(23,s*.44)
                    chip_h=max(12,s*.23)
                    cx=a+s/2; cy=b+s-chip_h/2-3
                    c.create_rectangle(cx-chip_w/2,cy-chip_h/2,cx+chip_w/2,cy+chip_h/2,
                                       fill="#24352c",outline="#f0f0de",width=1)
                    c.create_text(cx,cy,text=dollars(move.cost),fill="#f5f6eb",
                                  font=(FONT,-max(9,int(s*.16)),"bold"))
                elif sq in unpriced and not p:
                    cw=max(23,s*.44); ch=max(12,s*.23)
                    cx,cy=a+s/2,b+s/2
                    c.create_rectangle(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2,
                                       fill="#58575b",outline="#c6c5c2",width=1)
                    c.create_text(cx,cy,text=dollars(unpriced[sq].cost),fill="#f2eae3",
                                  font=(FONT,-max(9,int(s*.16)),"bold"))
        for i in range(8):
            file=chr(97+(7-i if self.flipped else i))
            rank=str(i+1 if self.flipped else 8-i)
            c.create_text(ox+(i+.5)*s,oy+size+12,text=file,fill=self.ui.muted,font=(FONT,9))
            c.create_text(ox-12,oy+(i+.5)*s,text=rank,fill=self.ui.muted,font=(FONT,9))

    def refresh(self):
        g = self.game
        self.turn_banner.configure(text=f"{g.winner} wins — {g.end_reason}" if g.winner else f"Round {g.round}  ·  {g.turn} to move" + (" · computer" if self.ai_turn() else ""))
        for color, (card, name, cash, upkeep) in self.players.items():
            card.configure(highlightbackground=self.ui.accent if color == g.turn else self.ui.line)
            suffix = " · CPU" if color == self.computer_color else " · You" if self.computer_color else ""
            name.configure(text=color + suffix, fg=self.ui.text if color == g.turn else self.ui.muted)
            cash.configure(text=dollars(g.cash[color]))
            upkeep.configure(text=f"Next upkeep: {dollars(g.upkeep(color))}")
        for key, value in (("income", g.turn_income), ("upkeep", -g.turn_upkeep),
                           ("move", -g.turn_movement), ("severance", -g.turn_severance)):
            self.ledger[key].configure(text=("+" if key == "income" else "−" if value else "") + dollars(abs(value)))
        p = g.board.get(self.selected)
        if p and p.color == g.turn and not self.ai_turn():
            cost = 2*UPKEEP[p.kind]
            self.selection_label.configure(text=f"{p.color} {NAMES[p.kind]} · {notation(self.selected)}\nUpkeep {dollars(UPKEEP[p.kind])}" + (" · already moved" if p.used else ""))
            self.dismiss_btn.configure(text=f"Dismiss · {dollars(cost)}", state="normal" if p.kind != "K" and not g.winner and cost <= g.cash[g.turn] else "disabled")
        else:
            self.selection_label.configure(text="Computer is moving…" if self.ai_turn() else "Select a piece")
            self.dismiss_btn.configure(text="Dismiss piece", state="disabled")
        self.end_btn.configure(text="Computer turn" if self.ai_turn() else "End turn", state="disabled" if g.winner or self.ai_turn() else "normal")
        if len(g.log) != self.log_length:
            self.history.configure(state="normal")
            if self.log_length == 0:
                self.history.delete("1.0", "end")
            for line in g.log[self.log_length:]:
                self.history.insert("end", line + "\n\n")
            self.history.configure(state="disabled")
            self.history.see("end")
            self.log_length = len(g.log)
        self.draw()

    def clear_selection(self):
        self.selected = None
        self.refresh()

    def click(self, event):
        if self.game.winner or self.ai_turn():
            return
        self.canvas.focus_set()
        ox, oy = self.board_origin
        x, y = (event.x-ox)//self.square_size, (event.y-oy)//self.square_size
        if not (0 <= x < 8 and 0 <= y < 8):
            return
        target = self.display_square((x, y))
        g = self.game
        move = next((m for m in g.moves_from(self.selected) if m.target == target), None) if self.selected else None
        if move:
            p = g.board[self.selected]
            promotion = "Q"
            if p.kind == "P" and target[1] in (0, 7):
                promotion = self.promotion()
                if promotion is None:
                    return
            try:
                g.move(self.selected, target, promotion)
            except RuleError as e:
                self.status.set(str(e))
                return
            self.last_move = (move.source,move.target)
            self.selected = None
            self.status.set(f"{g.winner} wins!" if g.winner else f"Move completed for {dollars(move.cost)}. Choose another piece or end your turn.")
            self.refresh()
        elif target in g.board and g.board[target].color == g.turn:
            self.selected = None if self.selected == target else target
            self.status.set("Piece already moved this turn." if self.selected and g.board[target].used else "Highlighted squares are affordable moves.")
            self.refresh()
        elif self.selected:
            self.status.set("That square is unavailable or unaffordable.")
        else:
            self.status.set(f"Select a {g.turn.lower()} piece.")

    def promotion(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Promotion")
        dlg.configure(bg=self.ui.panel, padx=18, pady=18)
        dlg.transient(self.root)
        dlg.grab_set()
        result = []
        self.label(dlg, "Choose your promotion · free", self.ui.text, 12, True).pack(pady=(0, 12))
        for kind in ("Q", "R", "B", "N"):
            def choose(k=kind):
                result.append(k)
                dlg.destroy()
            self.button(dlg, f"{NAMES[kind].title()} · {dollars(UPKEEP[kind])}/turn", choose).pack(fill="x", pady=3)
        self.root.wait_window(dlg)
        return result[0] if result else None

    def dismiss(self):
        if self.game.winner or self.ai_turn():
            return
        p = self.game.board.get(self.selected)
        if not p:
            return
        if not messagebox.askyesno("Dismiss piece", f"Remove your {NAMES[p.kind]} permanently for {dollars(2*UPKEEP[p.kind])}?\nFuture upkeep decreases by {dollars(UPKEEP[p.kind])} per turn.", parent=self.root):
            return
        try:
            self.game.dismiss(self.selected)
            self.selected = None
            self.status.set("Piece dismissed. Its upkeep is reduced starting next turn.")
            self.refresh()
        except RuleError as e:
            self.status.set(str(e))

    def end_turn(self):
        if self.game.winner or self.ai_turn():
            return
        self.game.end_turn()
        self.selected = None
        self.status.set(f"{self.game.winner} wins!" if self.game.winner else f"{self.game.turn} to move. Unspent cash has carried over.")
        self.refresh()
        self.schedule_ai()

    def ai_turn(self):
        return self.game.winner is None and self.computer_color == self.game.turn

    def cancel_ai(self):
        if self.ai_job is not None:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None

    def schedule_ai(self):
        if self.ai_turn() and self.ai_job is None and not self.ai_paused:
            self.ai_job = self.root.after(260, self.ai_step)

    def ai_step(self):
        self.ai_job = None
        if not self.ai_turn() or self.ai_paused:
            return
        choice = choose_action(self.game)
        if choice is None:
            self.game.end_turn()
            self.status.set(f"{self.game.winner} wins!" if self.game.winner else
                            f"Computer ended its turn. {self.game.turn} to move.")
        else:
            move = choice.move
            self.game.move(move.source, move.target, choice.promotion)
            self.last_move = (move.source,move.target)
            self.status.set(f"{self.game.winner} wins!" if self.game.winner else
                            f"Computer: {notation(move.source)} → {notation(move.target)} · {dollars(move.cost)}")
        self.selected = None
        self.refresh()
        self.schedule_ai()

    def flip(self):
        self.flipped = not self.flipped
        self.draw()

    def new_game(self):
        if self.ai_paused:
            return
        self.ai_paused = True
        self.cancel_ai()
        if not messagebox.askyesno("New game", "Discard the current match and start a new game?", parent=self.root):
            self.ai_paused = False
            self.schedule_ai()
            return
        dlg = tk.Toplevel(self.root)
        dlg.title("New match")
        dlg.configure(bg=self.ui.panel, padx=18, pady=18)
        dlg.transient(self.root)
        dlg.grab_set()
        income = tk.StringVar(value=str(self.game.income))
        policy = tk.StringVar(value=self.game.shortfall)
        mode = tk.StringVar(value=self.computer_color or "Local")
        self.label(dlg, "Opponent", self.ui.text, 11, True).pack(anchor="w")
        for value, caption in ((BLACK, "Computer · play White"), (WHITE, "Computer · play Black"), ("Local", "Local two-player")):
            ttk.Radiobutton(dlg, text=caption, value=value, variable=mode).pack(anchor="w", pady=3)
        self.label(dlg, "Income per player each turn ($)", self.ui.text, 11, True).pack(anchor="w", pady=(12, 0))
        ttk.Spinbox(dlg, from_=5, to=500, textvariable=income, width=12).pack(fill="x", pady=(8, 15))
        self.label(dlg, "If upkeep cannot be paid", self.ui.text, 11, True).pack(anchor="w")
        ttk.Radiobutton(dlg, text="Random non-king desertion", value="desertion", variable=policy).pack(anchor="w", pady=4)
        ttk.Radiobutton(dlg, text="Immediate bankruptcy", value="bankruptcy", variable=policy).pack(anchor="w", pady=4)
        def start():
            try:
                g = Game(int(income.get()), policy.get())
            except ValueError as e:
                messagebox.showerror("Invalid settings", str(e), parent=dlg)
                return
            self.game = g
            self.last_move = None
            self.computer_color = mode.get() if mode.get() in (WHITE, BLACK) else None
            self.flipped = self.computer_color == WHITE
            self.selected = None
            self.log_length = 0
            self.status.set(f"{g.winner} wins!" if g.winner else "Computer plays first…" if self.ai_turn() else "Select a white piece to begin.")
            self.refresh()
            close()
        def close():
            dlg.destroy()
            self.ai_paused = False
            self.schedule_ai()
        dlg.protocol("WM_DELETE_WINDOW", close)
        self.button(dlg, "Start match", start, True).pack(fill="x", pady=(14, 0))

    def apply_appearance(self, prefs, persist=True):
        """Apply appearance without replacing the game or its turn state."""
        self.preferences = prefs
        self.ui = THEMES[prefs.theme]
        self._art_key = None
        self._art_images = {}
        self.configure_styles()
        self.toolbar.destroy()
        self.main_frame.destroy()
        self.build()
        self.refresh()
        if persist:
            save_preferences(prefs, self.preferences_path)

    def appearance_dialog(self):
        if self.ai_paused:
            return
        self.ai_paused = True
        self.cancel_ai()
        dlg=tk.Toplevel(self.root)
        dlg.title("Appearance")
        dlg.configure(bg=self.ui.panel,padx=20,pady=18)
        dlg.transient(self.root)
        dlg.resizable(False,False)
        dlg.grab_set()
        self.label(dlg,"Appearance",self.ui.text,17,True).pack(anchor="w")
        self.label(dlg,"Customize the board, chess pieces and interface.",self.ui.muted,10).pack(anchor="w",pady=(4,16))
        body=tk.Frame(dlg,bg=self.ui.panel)
        body.pack(fill="both",expand=True)
        left=tk.Frame(body,bg=self.ui.panel)
        left.pack(side="left",fill="y",padx=(0,18))
        right=tk.Frame(body,bg=self.ui.panel)
        right.pack(side="right",fill="both",expand=True)

        theme=tk.StringVar(value=self.preferences.theme)
        board=tk.StringVar(value=self.preferences.board)
        family=tk.StringVar(value="All finishes")
        pieces=tk.StringVar(value=self.preferences.pieces)

        def matching_preset():
            values=(theme.get(),board.get(),pieces.get())
            return next((name for name,p in PRESETS.items() if p==values),"Custom")

        preset=tk.StringVar(value=matching_preset())

        def choose_row(title,var,options):
            self.label(left,title,self.ui.muted,10,True).pack(anchor="w")
            combo=ttk.Combobox(left,textvariable=var,values=options,state="readonly",width=22)
            combo.pack(fill="x",pady=(4,14))
            return combo
        preset_box=choose_row("Preset",preset,("Custom",*PRESETS))
        theme_box=choose_row("Interface",theme,tuple(THEMES))
        family_box=choose_row("Board finish",family,tuple(BOARD_FAMILIES))
        board_box=choose_row("Board",board,boards_in_family(family.get()))
        piece_box=choose_row("Pieces",pieces,PIECE_SETS)
        preview=tk.Canvas(right,width=350,height=255,highlightthickness=0,bg=self.ui.bg)
        preview.pack()
        self.label(right,"Preview",self.ui.muted,9).pack(anchor="center",pady=(4,0))

        def update_preview(event=None):
            preview.delete("all")
            u=THEMES[theme.get()]
            preview.configure(bg=u.bg)
            preview.create_rectangle(0,0,350,255,fill=u.bg,outline="")
            preview.create_text(15,15,anchor="nw",text="Budget Chess",font=(FONT,14,"bold"),fill=u.text)
            preview.create_rectangle(243,12,335,40,fill=u.accent,outline="")
            preview.create_text(289,26,text="End turn",fill=u.accent_text,font=(FONT,9,"bold"))
            tile=52
            board_art=board_image(board.get(),tile*8).crop((0,0,tile*6,tile*2))
            refs=[ImageTk.PhotoImage(board_art,master=dlg)]
            preview.create_image(19,57,image=refs[0],anchor="nw")
            for row,color in enumerate((WHITE,BLACK)):
                for col,kind in enumerate("KQRBNP"):
                    a,b=19+col*tile,57+row*tile
                    if pieces.get()=="Classic glyphs":
                        self.draw_glyph(preview,kind,color,a,b,tile)
                    else:
                        pic=ImageTk.PhotoImage(piece_image(kind,color,pieces.get(),tile),master=dlg)
                        refs.append(pic)
                        preview.create_image(a,b,image=pic,anchor="nw")
            for x,label,value in ((19,"White","$22"),(179,"Black","$100")):
                preview.create_rectangle(x,179,x+151,239,fill=u.surface,outline=u.line,width=1)
                preview.create_text(x+9,187,anchor="nw",text=label,fill=u.muted,font=(FONT,9,"bold"))
                preview.create_text(x+9,207,anchor="nw",text=value,fill=u.accent,font=(FONT,15,"bold"))
            preview._images=refs

        def apply_preset(event=None):
            if preset.get() in PRESETS:
                t,b,p=PRESETS[preset.get()]
                theme.set(t); board.set(b); pieces.set(p)
                family.set("All finishes")
                board_box.configure(values=boards_in_family(family.get()))
            update_preview()
        def custom(event=None):
            preset.set(matching_preset())
            update_preview()

        def filter_boards(event=None):
            options=boards_in_family(family.get())
            board_box.configure(values=options)
            if board.get() not in options:
                board.set(options[0])
            custom()

        preset_box.bind("<<ComboboxSelected>>",apply_preset)
        family_box.bind("<<ComboboxSelected>>",filter_boards)
        for combo in (theme_box,board_box,piece_box):
            combo.bind("<<ComboboxSelected>>",custom)
        update_preview()

        def close():
            dlg.destroy()
            self.ai_paused=False
            self.schedule_ai()
        def apply():
            prefs=Preferences(theme.get(),board.get(),pieces.get())
            dlg.destroy()
            try:
                self.apply_appearance(prefs)
            except OSError as err:
                messagebox.showwarning("Appearance","Appearance applied, but preferences could not be saved. "+str(err),parent=self.root)
            finally:
                self.ai_paused=False
                self.schedule_ai()

        controls=tk.Frame(dlg,bg=self.ui.panel)
        controls.pack(fill="x",pady=(18,0))
        self.button(controls,"Apply",apply,True).pack(side="right")
        self.button(controls,"Cancel",close).pack(side="right",padx=(0,8))
        def reset():
            preset.set("Clubhouse")
            apply_preset()
        self.button(controls,"Reset default",reset).pack(side="left")
        dlg.protocol("WM_DELETE_WINDOW",close)
        dlg.bind("<Escape>",lambda event: close())

    def rules(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Budget Chess — Rules")
        dlg.geometry("560x610")
        dlg.configure(bg=self.ui.panel, padx=18, pady=18)
        self.label(dlg, "Budget Chess", self.ui.accent, 17, True).pack(anchor="w", pady=(0, 8))
        text = tk.Text(dlg, wrap="word", font=(FONT,11), bg=self.ui.panel, fg=self.ui.text, relief="flat", highlightthickness=0)
        text.pack(fill="both", expand=True)
        text.insert("1.0", """Play against the computer or share the board with a local opponent. Capture the enemy king to win. Choose your color or local multiplayer in New game.

ECONOMY
Each turn starts with income (normally $100) minus upkeep. Unspent money remains in your treasury.

Upkeep / severance per piece:
Pawn $2 / $4
Knight or bishop $6 / $12
Rook $10 / $20
Queen $18 / $36
King free / cannot dismiss

MOVEMENT
Move any number of different pieces, but each may move only once per turn. Normal chess movement applies. Each square traveled costs $5; knights cost $15. Castling costs $10 and uses both pieces. En passant is free. Promotion to Q/R/B/N is free.

A pawn advancing two squares can be captured en passant during the entire next opposing turn, provided the usual geometric conditions are met.

There is no mandatory response to check and no restriction on king movement into attacked squares, including during castling.

DISMISSAL & SHORTFALL
Dismiss selected non-king pieces for twice their upkeep. The savings start next turn. At lower configured income, unpaid upkeep can cause random non-king desertion or immediate bankruptcy, according to match settings.

End your turn at any time; passing is allowed. Highlighted squares show affordable destinations. A small dot marks a piece already used this turn.""")
        text.configure(state="disabled")
        self.button(dlg, "Close", dlg.destroy, True).pack(fill="x", pady=(10,0))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
