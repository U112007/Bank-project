"""Liquid-metal title, gliding pill options, liquid heart and account cards."""
import math
import tkinter as tk

FONT = 'Helvetica'


def ease(t):
    return 1 - (1 - t) ** 3


def rounded(canvas, x1, y1, x2, y2, r, **look):
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    points = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
    return canvas.create_polygon(points, smooth=True, **look)


class MetalTitle(tk.Canvas):
    """A name on a slowly flowing silver surface."""
    def __init__(self, parent, text, bg, width=190, height=46):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0)
        self.bands = [self.create_rectangle(x, 0, x + 4, height, width=0) for x in range(0, width, 4)]
        self.create_text(width / 2 + 1, height / 2 + 1, text=text, font=(FONT, 16, 'bold'), fill='#ffffff')
        self.create_text(width / 2, height / 2, text=text, font=(FONT, 16, 'bold'), fill='#111827')
        self.flow(0.0)

    def flow(self, t):
        for n, band in enumerate(self.bands):
            wave = math.sin(n * .19 - t) * .6 + math.sin(n * .07 + t * .7) * .4
            v = int(178 + 62 * wave)
            self.itemconfigure(band, fill=f'#{v - 8:02x}{v - 2:02x}{min(v + 12, 255):02x}')
        self.after(60, self.flow, t + .12)


class Pills(tk.Canvas):
    """Options in one row; a pill glides to the one you tap. Works like the old drop-down."""
    def __init__(self, parent, values, bg, track, accent, text):
        super().__init__(parent, width=300, height=42, bg=bg, highlightthickness=0,
                         cursor='hand2', takefocus=True)
        self.values, self.colours = list(values), (track, accent, text)
        self.variable = tk.StringVar(self, value=self.values[0])
        self.at, self.job = 0.0, None
        self.bind('<Configure>', lambda event: self.draw())
        self.bind('<Button-1>', self.tap)
        self.bind('<Left>', lambda event: self.step(-1))
        self.bind('<Right>', lambda event: self.step(1))
        self.bind('<FocusIn>', lambda event: self.draw())
        self.bind('<FocusOut>', lambda event: self.draw())

    def get(self):
        return self.variable.get()

    def configure(self, cnf=None, **options):
        variable = options.pop('textvariable', None)
        if variable is not None:
            self.variable = variable
        return super().configure(cnf, **options)

    def draw(self):
        self.delete('all')
        track, accent, text = self.colours
        w, part = self.winfo_width(), self.winfo_width() / len(self.values)
        rounded(self, 1, 1, w - 1, 41, 20, fill=track,
                outline=text if self.focus_get() is self else '')
        rounded(self, self.at * part + 4, 4, (self.at + 1) * part - 4, 38, 17, fill=accent, outline='')
        for n, value in enumerate(self.values):
            self.create_text((n + .5) * part, 21, text=value, font=(FONT, 12, 'bold'),
                             fill='#ffffff' if value == self.get() else text)

    def tap(self, event):
        self.focus_set()
        self.pick(min(int(event.x / (self.winfo_width() / len(self.values))), len(self.values) - 1))

    def step(self, by):
        self.pick(max(0, min(len(self.values) - 1, self.values.index(self.get()) + by)))

    def pick(self, index):
        self.variable.set(self.values[index])
        if self.job:
            self.after_cancel(self.job)
        self.glide(self.at, index)

    def glide(self, start, end, n=1):
        self.at = start + (end - start) * ease(n / 14)
        self.draw()
        self.job = self.after(16, self.glide, start, end, n + 1) if n < 14 else None


def heart_points(cx, cy, size):
    points = []
    for n in range(60):
        a = math.tau * n / 60
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        points.append((cx + x * size / 32, cy - y * size / 32))
    return points


def below(points, level):
    """The part of a shape that lies under the liquid line."""
    out = []
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        if y1 >= level:
            out.append((x1, y1))
        if (y1 >= level) != (y2 >= level):
            out.append((x1 + (x2 - x1) * (level - y1) / (y2 - y1), level))
    return out


class Heart(tk.Canvas):
    """Tap to mark a favourite; the heart fills like liquid."""
    def __init__(self, parent, liked, command, bg):
        super().__init__(parent, width=38, height=36, bg=bg, highlightthickness=0, cursor='hand2')
        self.liked, self.command = liked, command
        self.points = heart_points(19, 17, 32)
        self.level = 1.0 if liked else 0.0
        self.bind('<Button-1>', self.tap)
        self.draw()

    def draw(self, phase=0.0):
        self.delete('all')
        top, bottom = min(y for _, y in self.points), max(y for _, y in self.points)
        level = bottom - (bottom - top + 2) * self.level
        wave = math.sin(phase) * 3 * (1 - self.level)
        liquid = below(self.points, level + wave)
        if len(liquid) > 2:
            self.create_polygon(liquid, fill='#ff5d7a', outline='')
        self.create_polygon(self.points, fill='', outline='#ff5d7a', width=2)

    def tap(self, event=None):
        self.liked = not self.liked
        self.fill_to(self.level, 1.0 if self.liked else 0.0)

    def fill_to(self, start, end, n=1):
        self.level = start + (end - start) * ease(n / 22)
        self.draw(n * .7)
        if n < 22:
            self.after(20, self.fill_to, start, end, n + 1)
        else:
            self.winfo_toplevel().after(10, self.command, self.liked)


class AccountCards(tk.Frame):
    """One card per open account. Favourites come first, then the most used.
    Tapping a card makes it grow into a full view with the same card on top."""
    def __init__(self, parent, app, colours):
        super().__init__(parent, bg=colours['BG'])
        self.app, self.colours, self.cards, self.cover = app, colours, [], None
        self.bind('<Configure>', lambda event: self.arrange())

    def show(self, accounts, history, favourites, money, save):
        """accounts: [(number, name, balance)], history: rows from load_transactions()."""
        for card in self.cards:
            card.destroy()
        self.money, self.history = money, history
        used = {}
        for row in history:
            used[row[1]] = used.get(row[1], 0) + (row[3] in ('Deposit', 'Withdrawal'))
        top = max((a[0] for a in accounts), key=lambda n: used.get(n, 0), default=None)
        order = sorted(accounts, key=lambda a: (a[0] not in favourites, -used.get(a[0], 0)))
        self.cards = [self.make(a, a[0] in favourites, a[0] == top and used.get(top, 0) > 0, save)
                      for a in order]
        self.arrange()

    def make(self, account, liked, most_used, save):
        number, name, balance = account
        c = self.colours
        card = tk.Frame(self, bg=c['CARD'], padx=12, pady=10, cursor='hand2')
        head = tk.Label(card, text=name, bg=c['CARD'], fg=c['TEXT'], font=(FONT, 15, 'bold'))
        head.grid(row=0, column=0, sticky='w')
        money = tk.Label(card, text=self.money(balance), bg=c['CARD'], fg=c['TEXT'], font=(FONT, 13))
        money.grid(row=1, column=0, sticky='w')
        note = tk.Label(card, text='Most used' if most_used else f'Ends {number[-4:]}',
                        bg=c['CARD'], fg='#ff5d7a' if most_used else c['GREY'], font=(FONT, 11))
        note.grid(row=2, column=0, sticky='w')
        Heart(card, liked, lambda on: save(number, on), c['CARD']).grid(row=0, column=1, rowspan=3, sticky='e')
        card.columnconfigure(0, weight=1)
        for widget in (card, head, money, note):
            widget.bind('<Button-1>', lambda event, a=account, w=card: self.open(a, w))
        return card

    def arrange(self):
        columns = max(1, self.winfo_width() // 210)
        for n in range(6):
            self.columnconfigure(n, weight=1 if n < columns else 0, uniform='card' if n < columns else '')
        for n, card in enumerate(self.cards):
            card.grid(row=n // columns, column=n % columns, sticky='nsew', padx=(0, 10), pady=(0, 10))

    # ---------- shared element transition ----------
    def open(self, account, card):
        if self.cover:
            return
        app, c = self.app, self.colours
        number, name, balance = account
        cover = self.cover = tk.Canvas(app, bg=c['BG'], highlightthickness=0, takefocus=True)
        cover.place(x=0, y=0, relwidth=1, relheight=1)
        tk.Misc.tkraise(cover)
        start = (card.winfo_rootx() - app.winfo_rootx(), card.winfo_rooty() - app.winfo_rooty(),
                 card.winfo_width(), card.winfo_height())
        width = app.winfo_width()

        def frame(t):
            cover.delete('all')
            x, y, w, h = (a + (b - a) * t for a, b in zip(start, (16, 16, width - 32, 150)))
            rounded(cover, x, y, x + w, y + h, 18, fill=c['CARD'], outline=c['BLUE'])
            cover.create_text(x + 20, y + 18, anchor='nw', text=name, fill=c['TEXT'],
                              font=(FONT, round(15 + 9 * t), 'bold'))
            cover.create_text(x + 20, y + 30 + 28 * t, anchor='nw', text=self.money(balance),
                              fill=c['TEXT'], font=(FONT, round(13 + 11 * t)))

        def animate(n, back):
            t = ease(n / 20)
            frame(1 - t if back else t)
            if n < 20:
                cover.after(16, animate, n + 1, back)
            elif back:
                cover.destroy()
                self.cover = None
            else:
                details()

        def details():
            rows = [r for r in self.history if r[1] == number][:6]
            cover.create_text(20, 190, anchor='nw', text=f'Account {number}', fill=c['GREY'], font=(FONT, 12))
            for n, (when, _, _, kind, _, amount, _) in enumerate(rows):
                y = 222 + n * 28
                cover.create_text(20, y, anchor='nw', text=f'{when}  {kind}', fill=c['TEXT'], font=(FONT, 12))
                cover.create_text(width - 20, y, anchor='ne', text=self.money(amount, True),
                                  fill=c['TEXT'], font=(FONT, 12, 'bold'))
            cover.create_text(width / 2, 222 + len(rows) * 28 + 24, text='Click or press Esc to go back',
                              fill=c['GREY'], font=(FONT, 12))
            cover.bind('<Button-1>', close)
            cover.bind('<Escape>', close)
            cover.focus_set()

        def close(event=None):
            cover.unbind('<Button-1>')
            cover.unbind('<Escape>')
            animate(1, True)

        animate(1, False)
