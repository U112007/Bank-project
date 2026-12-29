"""Responsive layout: the window measures its width and rearranges itself."""
import tkinter as tk
from tkinter import ttk

BREAKPOINT = 860          # narrower than this uses the small layout


class Scroll(ttk.Frame):
    """A frame that shows a scrollbar when its content is taller than the window."""
    def __init__(self, parent, bg, height_needed=None):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, width=1, height=1)
        self.bar = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        self.inner = ttk.Frame(self.canvas)
        self.item = self.canvas.create_window(0, 0, window=self.inner, anchor='nw')
        self.height_needed = height_needed or self.inner.winfo_reqheight
        self.canvas.bind('<Configure>', self.fit)
        for event in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            self.bind_all(event, self.wheel)

    def fit(self, event=None):
        if not self.winfo_exists():
            return
        self.update_idletasks()
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        need = self.height_needed()
        self.canvas.itemconfigure(self.item, width=width, height=max(height, need))
        self.canvas.configure(scrollregion=(0, 0, width, max(height, need)))
        if need > height:
            self.bar.pack(side='right', fill='y', before=self.canvas)
        else:
            self.bar.pack_forget()
            self.canvas.yview_moveto(0)

    def wheel(self, event):
        if not (self.winfo_exists() and self.bar.winfo_ismapped()):
            return
        if str(event.widget).startswith(str(self)) and event.widget.winfo_class() != 'Treeview':
            up = event.num == 4 or event.delta > 0
            self.canvas.yview_scroll(-2 if up else 2, 'units')


# 1) measure the width
def window_width(app):
    app.update_idletasks()
    return app.winfo_width()


# 2) decide which size it is
def is_narrow(app):
    return window_width(app) < BREAKPOINT


def walk(widget):
    for child in widget.winfo_children():
        yield child
        yield from walk(child)


# 3) change the layout
def change_layout(app):
    narrow = app.narrow = is_narrow(app)
    if app.mode == 'main':
        main_layout(app, narrow)
    elif app.mode == 'login':
        login_layout(app, narrow)
    app.scroll.fit()


def watch(app):
    """Call once. Runs change_layout shortly after the window stops resizing."""
    app.resize_job = None

    def run():
        app.resize_job = None
        if app.mode in ('main', 'login') and app.scroll.winfo_exists():
            change_layout(app)

    def resized(event):
        if event.widget is app:
            if app.resize_job:
                app.after_cancel(app.resize_job)
            app.resize_job = app.after(80, run)
    app.bind('<Configure>', resized, add='+')


def stretch(card, narrow):
    """Entry boxes fill the card on a small window, and keep their size on a big one."""
    card.columnconfigure(0, weight=1 if narrow else 0)
    for widget in card.grid_slaves():
        if isinstance(widget, (ttk.Entry, ttk.Combobox)):     # Combobox is also an Entry
            widget.configure(width=10 if narrow else 34)
            widget.grid_configure(sticky='ew' if narrow else 'w')
        elif isinstance(widget, ttk.Label):
            widget.configure(wraplength=240 if narrow else 0)


def main_layout(app, narrow):
    app.right.configure(padding=12 if narrow else 28)
    if narrow:
        app.side.pack_forget()
        app.side.place_forget()
        app.menu.pack(side='left', before=app.status)
    else:
        app.side.place_forget()
        app.side.pack(side='left', fill='y', before=app.right)
        app.menu.pack_forget()

    # dashboard: three boxes in a row, or one under another
    page = app.pages['Dashboard']
    cards = [app.stats[t].master for t in ('Open accounts', 'Total balance', 'Closed accounts')]
    actions = [w for w in page.winfo_children() if w.winfo_class() == 'TButton']
    heading, recent = [w for w in page.winfo_children() if w.winfo_class() == 'TLabel'][1:]
    table_frame = app.recent.master
    for col in range(3):
        page.columnconfigure(col, weight=1 if col == 0 or not narrow else 0,
                             uniform='' if narrow else 'stats')
    for n, card in enumerate(cards):
        card.configure(padding=10 if narrow else 18)
        card.grid_configure(row=1 + n if narrow else 1, column=0 if narrow else n,
                            pady=(0, 8) if narrow else 0)
    heading.grid_configure(row=4 if narrow else 2, pady=(12, 8) if narrow else (28, 8))
    for n, button in enumerate(actions):
        button.grid_configure(row=5 + n if narrow else 3, column=0 if narrow else n,
                              pady=(0, 6) if narrow else 0)
    recent.grid_configure(row=8 if narrow else 4, pady=(12, 8) if narrow else (28, 8))
    table_frame.grid_configure(row=9 if narrow else 5)

    # tables: show only the most useful columns when there is little room
    app.table.configure(displaycolumns=('accno', 'balance') if narrow else '#all')
    app.history.configure(displaycolumns=('0', '3', '5') if narrow else '#all')
    app.recent.configure(displaycolumns=('1', '3') if narrow else '#all')
    for table in (app.table, app.history, app.recent):
        for col in table['columns']:
            if not hasattr(table, 'wide'):
                table.wide = {c: table.column(c, 'width') for c in table['columns']}
            table.column(col, width=90 if narrow else table.wide[col], minwidth=40)

    # "Show account" row on the Transactions page
    row = app.filter.master
    label, export = [w for w in row.winfo_children() if w is not app.filter]
    for widget in (label, app.filter, export):
        widget.pack_forget()
    app.filter.configure(width=10 if narrow else 30)
    if narrow:
        label.pack(anchor='w')
        app.filter.pack(fill='x', pady=4)
        export.pack(anchor='w')
    else:
        label.pack(side='left')
        app.filter.pack(side='left', padx=10)
        export.pack(side='right')

    # forms and long text
    for name in ('Add account', 'Withdraw / Deposit', 'Close account'):
        card = app.pages[name].winfo_children()[0]
        card.configure(padding=(12, 12) if narrow else (30, 16))
        card.pack_configure(fill='x' if narrow else 'none')
        stretch(card, narrow)
    for widget in app.pages['Accounts'].winfo_children():
        if widget.winfo_class() == 'TLabel':
            widget.configure(wraplength=260 if narrow else 0)
    app.hold.set_width(230 if narrow else 300)


def toggle_menu(app):
    if app.side.winfo_ismapped():
        app.side.place_forget()
    else:
        app.side.place(x=0, y=0, relheight=1)
        app.side.lift()


def login_layout(app, narrow):
    card = app.username.master
    signup = app.signing_up
    card.pack_configure(fill='x' if narrow else 'none', padx=8 if narrow else 0)
    app.holder.pack_configure(fill='x' if narrow else 'none', pady=(0, 8))
    app.scroll.pack_configure(pady=(56 if narrow else 0, 0))     # room for the theme button
    if not signup:
        card.configure(padding=14 if narrow else 30)
        stretch(card, narrow)
        return

    card.configure(padding=12 if narrow else (30, 14))
    card.columnconfigure(0, weight=1 if narrow else 0)
    entries = (app.username, app.password, app.confirm, app.email, app.dob)
    labels = sorted((w for w in card.grid_slaves()
                     if isinstance(w, ttk.Label) and str(w.cget('style')) == 'Card.TLabel'),
                    key=lambda w: getattr(w, 'order', int(w.grid_info()['row'])))
    for n, (label, entry) in enumerate(zip(labels, entries)):
        label.order = n + 2
        label.grid_configure(row=10 + n * 2 if narrow else n + 2)
        entry.grid_configure(row=11 + n * 2 if narrow else n + 2, column=0 if narrow else 1,
                             sticky='ew' if narrow else 'w')
        entry.configure(width=10 if narrow else 24)
    # rows 7 to 9 (rules, checkbox, links) move below the boxes
    for widget in card.grid_slaves():
        if widget in labels or widget in entries:
            continue
        if not hasattr(widget, 'home'):
            widget.home = int(widget.grid_info()['row'])
        if widget.home >= 7:
            widget.grid_configure(row=widget.home + 20 if narrow else widget.home)
    for widget in walk(card):
        if isinstance(widget, ttk.Checkbutton):
            widget.configure(text='I accept the Terms and\nthe Privacy Policy' if narrow
                             else 'I accept the Terms and the Privacy Policy')
    rules = app.rule_labels[0].master
    for n, label in enumerate(app.rule_labels):
        label.grid_configure(row=n if narrow else n // 2, column=0 if narrow else n % 2)
    links = [w for w in card.grid_slaves() if getattr(w, 'home', 0) == 9][0]
    for link in links.pack_slaves():
        link.pack_configure(side='top' if narrow else 'left', anchor='w')

    # the step circles shrink to fit
    steps = app.steps_bar
    scale = 0.68 if narrow else 1.0
    old = getattr(steps, 'scale_now', 1.0)
    steps.scale('all', 0, 0, scale / old, 1)
    steps.scale_now = scale
    steps.configure(width=int(420 * scale))
