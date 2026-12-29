"""Small animated widgets for the UTK Manager window."""
import math
import random
import tkinter as tk


def circle_reveal(app, x, y, colour, change):
    """A circle grows from (x, y), the theme changes under it, then it goes."""
    w, h = app.winfo_width(), app.winfo_height()
    cover = tk.Canvas(app, highlightthickness=0, bg=app.cget('bg'))
    cover.place(x=0, y=0, width=w, height=h)
    dot = cover.create_oval(x, y, x, y, fill=colour, outline='')
    end = math.hypot(max(x, w - x), max(y, h - y))

    def step(n=1):
        t = n / 28
        r = end * t * t * (3 - 2 * t)      # slow start, slow finish
        cover.coords(dot, x - r, y - r, x + r, y + r)
        if n < 28:
            app.after(16, step, n + 1)
        else:
            change()
            tk.Misc.tkraise(cover)
            app.after(90, cover.destroy)
    step()


def skeleton(parent, colour, shine, then=None, ms=450):
    """Grey placeholder blocks with a moving shimmer, shown over a page."""
    cover = tk.Canvas(parent, highlightthickness=0, bg=parent.winfo_toplevel().cget('bg'))
    cover.place(x=0, y=0, relwidth=1, relheight=1)
    parent.update_idletasks()
    w = max(parent.winfo_width(), 400)
    boxes = [(0, 0, 220, 30)]
    boxes += [(n * (w // 3), 55, n * (w // 3) + w // 3 - 14, 135) for n in range(3)]
    boxes += [(0, 165 + n * 44, w - 14, 195 + n * 44) for n in range(6)]
    items = [cover.create_rectangle(*box, fill=colour, outline='') for box in boxes]

    def step(t=0):
        if not cover.winfo_exists():
            return
        x = (t / ms) * (w + 200) - 100
        for item, box in zip(items, boxes):
            near = abs((box[0] + box[2]) / 2 - x) < w / 5
            cover.itemconfigure(item, fill=shine if near else colour)
        if t < ms:
            cover.after(30, step, t + 30)
        else:
            cover.destroy()
            if then:
                then()
    step()
    return cover


def particles(app, x, y):
    """A short burst of coloured dots around (x, y)."""
    size = 220
    box = tk.Canvas(app, width=size, height=size, highlightthickness=0, bg=app.cget('bg'))
    box.place(x=x - size // 2, y=y - size // 2)
    dots = []
    for _ in range(36):
        angle, speed = random.uniform(0, math.tau), random.uniform(3, 9)
        dot = box.create_oval(-3, -3, 3, 3, outline='', fill=random.choice(
            ('#e0b052', '#d98e6a', '#3b82f6', '#22c55e')))
        box.move(dot, size / 2, size / 2)
        dots.append((dot, speed * math.cos(angle), speed * math.sin(angle)))

    def step(n=0):
        if not box.winfo_exists():
            return
        for dot, dx, dy in dots:
            box.move(dot, dx * (1 - n / 24), dy * (1 - n / 24) + n * .18)
        if n < 24:
            box.after(25, step, n + 1)
        else:
            box.destroy()
    step()


class HoldButton(tk.Canvas):
    """Runs command only after being held for 2 seconds; shows 0.00 to 1.00."""
    SECONDS = 2.0

    def __init__(self, parent, text, command, colour, bg, width=300, height=44):
        super().__init__(parent, width=width, height=height, bg=bg,
                         highlightthickness=0, cursor='hand2')
        self.text, self.command, self.job, self.count = text, command, None, 0
        self.create_rectangle(0, 0, width, height, fill='#475569', width=0)
        self.bar = self.create_rectangle(0, 0, 0, height, fill=colour, width=0)
        self.label = self.create_text(width / 2, height / 2, text=f'Hold to {text}',
                                      fill='white', font=('Helvetica', 12, 'bold'))
        self.w, self.h = width, height
        self.bind('<ButtonPress-1>', self.press)
        self.bind('<ButtonRelease-1>', self.release)
        self.bind('<Destroy>', self.release, add='+')

    def set_width(self, width):
        self.w = width
        self.configure(width=width)
        self.coords(1, 0, 0, width, self.h)
        self.coords(self.label, width / 2, self.h / 2)

    def press(self, event=None):
        self.release()
        self.count = 0
        self.step()

    def step(self):
        done = min(self.count * 0.05 / self.SECONDS, 1.0)
        self.coords(self.bar, 0, 0, self.w * done, self.h)
        self.itemconfigure(self.label, text=f'{done:.2f}')
        if done >= 1:
            self.job = None
            self.release()
            self.command()
            return
        self.count += 1
        self.job = self.after(50, self.step)

    def release(self, event=None):
        if self.job:
            self.after_cancel(self.job)
            self.job = None
        if self.winfo_exists():
            self.coords(self.bar, 0, 0, 0, self.h)
            self.itemconfigure(self.label, text=f'Hold to {self.text}')


def elastic(table):
    """Scrolling past either end stretches the table, then it springs back."""
    state = {'pull': 0, 'job': None}

    def draw():
        pull = int(state['pull'])
        info = table.pack_info()
        if info:
            table.pack_configure(pady=(max(pull, 0), max(-pull, 0)))

    def spring():
        state['pull'] *= .7
        if abs(state['pull']) < 1:
            state['pull'], state['job'] = 0, None
        else:
            state['job'] = table.after(20, spring)
        draw()

    def wheel(event):
        up = event.num == 4 or event.delta > 0
        top, bottom = table.yview()
        if not ((up and top <= 0) or (not up and bottom >= 1)):
            return None
        state['pull'] = max(-45, min(45, state['pull'] + (9 if up else -9)))
        if state['job']:
            table.after_cancel(state['job'])
        state['job'] = table.after(90, spring)
        draw()
        return 'break'

    for event in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
        table.bind(event, wheel)
