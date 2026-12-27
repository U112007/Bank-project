import os
import random
import re
import threading
import time
import tkinter as tk
from tkinter import ttk
from bank1 import Bank
from Database import (has_user, create_user, check_login, get_setting, set_setting, load_transactions,
                      user_exists, save_profile, get_email, set_password)
from effects import HoldButton, circle_reveal, elastic, particles, skeleton
import security

METHODS={'Cash':'c','Cheque':'ce','Transfer':'t'}

THEMES={
    'dark': dict(NAVY='#070a12',BLUE='#2563eb',BG='#0b1020',CARD='#141b2d',TEXT='#e5e7eb',GREY='#94a3b8',FIELD='#0f1626',LINE='#334155'),
    'light':dict(NAVY='#14284b',BLUE='#2563eb',BG='#f1f5f9',CARD='#ffffff',TEXT='#0f172a',GREY='#64748b',FIELD='#ffffff',LINE='#cbd5e1'),
}
NAVY,BLUE,BG,CARD,TEXT,GREY=(THEMES['dark'][k] for k in ('NAVY','BLUE','BG','CARD','TEXT','GREY'))
WHITE='#ffffff'                 # text on coloured buttons
FONT='Helvetica'
LOGO_LETTERS=(('U','#e0b052'),('t','#d98e6a'),('k','#3b82f6'))    # gold, copper, blue
HERE=os.path.dirname(os.path.abspath(__file__))
EMAIL=re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
STEPS=('Create login','Add account','Go')
TERMS={
    'Terms and Conditions':
        'UTK Manager is a learning project, not a bank. Do not use it for real money.\n\n'
        'You must be %d or older. Keep your password to yourself. If you enter a wrong password 3 times, '
        'you wait 2 minutes.\n\nYou use this software without any warranty (MIT License).'
        % security.MIN_AGE,
    'Privacy Policy':
        'UTK Manager keeps your data in database files on this computer.\n\n'
        'It stores a salted hash of your password, not the password. It does NOT encrypt your account numbers, '
        'balances, email or birth year. Anyone who can open the files can read them.\n\n'
        'For a password reset, the app sends a code to your email through Gmail. To erase your data, '
        'delete the .db files.',
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('UTK Manager')
        self.geometry('960x700')
        self.minsize(860,660)
        self.theme=get_setting('theme','dark')       # dark is the default
        if self.theme not in THEMES:
            self.theme='dark'
        self.after_id=None
        self.toast=None
        self.toast_id=None
        self.mode='intro'
        self.current='Dashboard'
        self.logo=None
        self.user=None
        self.lock_job=None
        self.skeleton=None
        self.switching=False
        self.signing_up=False
        self.setup_style()
        self.screen=None
        self.show_splash()

    # ---------- look ----------
    def setup_style(self):
        global NAVY,BLUE,BG,CARD,TEXT,GREY
        t=THEMES[self.theme]
        NAVY,BLUE,BG,CARD,TEXT,GREY=(t[k] for k in ('NAVY','BLUE','BG','CARD','TEXT','GREY'))
        self.configure(bg=BG)
        self.option_add('*TCombobox*Listbox.background',t['FIELD'])
        self.option_add('*TCombobox*Listbox.foreground',TEXT)
        s=ttk.Style(self)
        s.theme_use('clam')                 # lets colours work on a Mac too
        s.configure('TFrame',background=BG)
        s.configure('Card.TFrame',background=CARD)
        s.configure('Side.TFrame',background=NAVY)
        s.configure('TLabel',background=BG,foreground=TEXT,font=(FONT,13))
        s.configure('Title.TLabel',font=(FONT,22,'bold'))
        s.configure('Card.TLabel',background=CARD)
        s.configure('Card.TCheckbutton',background=CARD,foreground=TEXT,font=(FONT,11))
        s.map('Card.TCheckbutton',background=[('active',CARD)])
        s.configure('CardTitle.TLabel',background=CARD,font=(FONT,20,'bold'))
        s.configure('Hint.TLabel',background=CARD,foreground=GREY,font=(FONT,11))
        s.configure('Brand.TLabel',background=NAVY,foreground=WHITE,font=(FONT,17,'bold'))
        s.configure('TEntry',padding=7,fieldbackground=t['FIELD'],foreground=TEXT,insertcolor=TEXT,bordercolor=t['LINE'],lightcolor=t['LINE'],darkcolor=t['LINE'])
        s.configure('TCombobox',padding=7,fieldbackground=t['FIELD'],background=t['FIELD'],foreground=TEXT,arrowcolor=TEXT,bordercolor=t['LINE'])
        s.map('TCombobox',fieldbackground=[('readonly',t['FIELD'])],foreground=[('readonly',TEXT)])
        s.configure('TButton',padding=(16,9),font=(FONT,12,'bold'),borderwidth=0)
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE)
        s.map('Primary.TButton',background=[('active','#1d4ed8')])
        s.configure('Side.TButton',background=NAVY,foreground=WHITE,anchor='w')
        s.map('Side.TButton',background=[('active','#24406f')])
        s.configure('Current.TButton',background=BLUE,foreground=WHITE,anchor='w')
        s.map('Current.TButton',background=[('active',BLUE)])
        s.map('Side.TButton',background=[('disabled',NAVY),('active','#24406f')],
              foreground=[('disabled','#5b6b8c')])
        s.configure('Treeview',rowheight=30,font=(FONT,12),background=CARD,fieldbackground=CARD,foreground=TEXT,bordercolor=t['LINE'])
        s.map('Treeview',background=[('selected',BLUE)],foreground=[('selected',WHITE)])
        s.configure('Treeview.Heading',font=(FONT,12,'bold'),padding=7,background=t['FIELD'],foreground=TEXT)

    def new_screen(self):
        if self.screen:
            self.screen.destroy()
        if self.after_id:
            self.after_cancel(self.after_id)         # stop any running animation
            self.after_id=None
        self.unbind('<Return>')
        self.unbind('<Key>')
        self.screen=ttk.Frame(self)
        self.screen.pack(fill='both',expand=True)
        self.hide_toast()
        return self.screen

    def card(self,parent,title,hint):
        card=ttk.Frame(parent,style='Card.TFrame',padding=30)
        ttk.Label(card,text=title,style='CardTitle.TLabel').grid(row=0,column=0,sticky='w')
        ttk.Label(card,text=hint,style='Hint.TLabel').grid(row=1,column=0,sticky='w',pady=(2,10))
        return card

    def field(self,card,row,text,show=''):
        ttk.Label(card,text=text,style='Card.TLabel').grid(row=row*2,column=0,sticky='w',pady=(8,3))
        entry=ttk.Entry(card,width=34,font=(FONT,13),show=show)
        entry.grid(row=row*2+1,column=0,sticky='w')
        return entry

    def choice(self,card,row,text):
        ttk.Label(card,text=text,style='Card.TLabel').grid(row=row*2,column=0,sticky='w',pady=(8,3))
        box=ttk.Combobox(card,values=list(METHODS),state='readonly',width=32,font=(FONT,13))
        box.current(0)
        box.grid(row=row*2+1,column=0,sticky='w')
        return box

    def button(self,card,row,text,command,column=0,sticky='w'):
        ttk.Button(card,text=text,style='Primary.TButton',command=command).grid(
            row=row,column=column,sticky=sticky,pady=(18,0))

    # ---------- intro: logo, then loading ----------
    def show_splash(self):
        self.mode='intro'
        screen=self.new_screen()
        self.canvas=tk.Canvas(screen,bg='black',highlightthickness=0)
        self.canvas.pack(fill='both',expand=True)
        self.bind('<Key>',self.skip_intro)
        self.canvas.bind('<Button-1>',self.skip_intro)
        self.update_idletasks()
        self.letter=0
        self.size=8
        self.grow()

    def centre(self):
        return (self.canvas.winfo_width() or 960)//2,(self.canvas.winfo_height() or 640)//2

    def grow(self):
        # the letters U, t and k each grow from small to big, one after another
        cx,cy=self.centre()
        if self.letter<len(LOGO_LETTERS):
            char,colour=LOGO_LETTERS[self.letter]
            x=cx+(self.letter-1)*170
            tag=f'letter{self.letter}'
            self.canvas.delete(tag)
            self.canvas.create_text(x+3,cy-37,text=char,font=(FONT,self.size,'bold'),fill='#241c0c',tags=tag)
            self.canvas.create_text(x,cy-40,text=char,font=(FONT,self.size,'bold'),fill=colour,tags=tag)
            self.size+=12
            if self.size>126:
                self.letter+=1
                self.size=8
            self.after_id=self.after(35,self.grow)
        else:
            self.canvas.create_text(cx+60,cy+70,text='manager',font=(FONT,34,'bold'),fill='#c7c7c7')
            self.blink(True)

    def blink(self,visible):
        # all letters are shown: the animation stops and only this prompt blinks until you press
        cx,cy=self.centre()
        self.canvas.delete('prompt')
        if visible:
            self.canvas.create_text(cx,cy*2-60,text='Click or press any key to continue',
                                    font=(FONT,14),fill='#9ca3af',tags='prompt')
        self.after_id=self.after(600,lambda:self.blink(not visible))

    def skip_intro(self,event=None):
        if self.mode=='intro':                       # ignore a second click or key
            self.show_loading()

    def show_loading(self):
        self.mode='loading'
        screen=self.new_screen()
        canvas=self.canvas=tk.Canvas(screen,bg='black',highlightthickness=0)
        canvas.pack(fill='both',expand=True)
        self.update_idletasks()
        w=canvas.winfo_width() or 960
        h=canvas.winfo_height() or 640
        try:
            logo=tk.PhotoImage(file=os.path.join(HERE,'logo.png'))
            self.logo=logo.subsample(max(1,-(-logo.height()//300)))     # shrink to about 300 px tall
            canvas.create_image(w//2,h//2-50,image=self.logo)
        except tk.TclError:                          # no logo.png next to this file
            self.logo=None
            canvas.create_text(w//2,h//2-50,text='UTK manager',font=(FONT,48,'bold'),fill='#e0b052')
        self.money=[]
        for n in range(20):                          # coins and notes falling down
            x=random.randint(30,w-30)
            y=random.randint(-h,0)
            tag=f'money{n}'
            if n%3:
                canvas.create_oval(x-15,y-15,x+15,y+15,fill='#e0b052',outline='#a67c1f',width=2,tags=tag)
                canvas.create_text(x,y,text='$',font=(FONT,15,'bold'),fill='#7a5a10',tags=tag)
            else:
                canvas.create_rectangle(x-28,y-15,x+28,y+15,fill='#3f8f4f',outline='#cfe8d3',width=2,tags=tag)
                canvas.create_oval(x-9,y-9,x+9,y+9,outline='#cfe8d3',tags=tag)
                canvas.create_text(x,y,text='$',font=(FONT,12,'bold'),fill='#e7f5ea',tags=tag)
            self.money.append((tag,random.randint(4,9)))
        left,right,top,bottom=w//2-200,w//2+200,h-80,h-66
        canvas.create_rectangle(left,top,right,bottom,outline='#374151')
        self.bar=canvas.create_rectangle(left,top,left,bottom,fill='#e0b052',width=0)
        self.loading_text=canvas.create_text(w//2,h-102,text='Loading',font=(FONT,14),fill='#e5e7eb')
        self.progress=0
        self.tick(w,h,left,top,bottom)

    def tick(self,w,h,left,top,bottom):
        self.progress+=1.6
        self.canvas.coords(self.bar,left,top,left+4*min(self.progress,100),bottom)
        self.canvas.itemconfigure(self.loading_text,text='Loading'+'.'*(int(self.progress/8)%4))
        for tag,speed in self.money:
            self.canvas.move(tag,0,speed)
            box=self.canvas.bbox(tag)
            if box and box[1]>h:
                self.canvas.move(tag,0,-(h+100+random.randint(0,150)))
        if self.progress>=100:
            self.show_login()
        else:
            self.after_id=self.after(40,lambda:self.tick(w,h,left,top,bottom))

    # ---------- theme ----------
    def theme_button(self,parent):
        button=ttk.Button(parent,text='Light theme' if self.theme=='dark' else 'Dark theme',style='Side.TButton')
        button.configure(command=lambda:self.toggle_theme(button))
        return button

    def toggle_theme(self,button):
        if self.switching:
            return
        self.switching=True
        x=button.winfo_rootx()-self.winfo_rootx()+button.winfo_width()//2
        y=button.winfo_rooty()-self.winfo_rooty()+button.winfo_height()//2
        new='light' if self.theme=='dark' else 'dark'
        circle_reveal(self,x,y,THEMES[new]['BG'],lambda:self.apply_theme(new))

    def apply_theme(self,new):
        self.theme=new
        self.switching=False
        set_setting('theme',new)
        self.setup_style()
        if self.mode=='main':
            page=self.current
            self.show_main()
            self.open_page(page,animate=False)
        elif self.mode=='login':
            self.show_login(signup=self.signing_up)

    # ---------- login ----------
    def steps(self,parent,done):
        """Create login -> Add account -> Go, with the current step highlighted."""
        row=tk.Canvas(parent,width=420,height=58,bg=BG,highlightthickness=0)
        for n,name in enumerate(STEPS):
            x=60+n*150
            colour='#22c55e' if n<done else BLUE if n==done else '#64748b'
            if n:
                row.create_line(x-135,18,x-15,18,width=3,fill='#22c55e' if n<=done else '#64748b')
            row.create_oval(x-13,5,x+13,31,fill=colour,outline='')
            row.create_text(x,18,text='✓' if n<done else str(n+1),fill=WHITE,font=(FONT,11,'bold'))
            row.create_text(x,47,text=name,fill=TEXT,font=(FONT,11))
        return row

    def link(self,parent,text,command):
        label=ttk.Label(parent,text=text,style='Card.TLabel',foreground='#3b82f6',cursor='hand2',
                        font=(FONT,11,'underline'))
        label.bind('<Button-1>',lambda event:command())
        return label

    def dialog(self,title):
        box=tk.Toplevel(self,bg=CARD)
        box.title(title)
        box.transient(self)
        box.resizable(False,False)
        card=ttk.Frame(box,style='Card.TFrame',padding=24)
        card.pack(fill='both',expand=True)
        box.bind('<Escape>',lambda event:box.destroy())
        box.after(50,lambda:box.winfo_exists() and box.grab_set())
        return box,card

    def show_terms(self,title):
        box,card=self.dialog(title)
        ttk.Label(card,text=title,style='CardTitle.TLabel').pack(anchor='w')
        ttk.Label(card,text=TERMS[title],style='Card.TLabel',wraplength=430,justify='left').pack(anchor='w',pady=14)
        ttk.Button(card,text='Close',style='Primary.TButton',command=box.destroy).pack(anchor='e')

    def show_login(self,signup=False):
        self.mode='login'
        screen=self.new_screen()
        first=signup or not has_user()              # True shows the sign up form
        self.signing_up=first
        holder=ttk.Frame(screen)
        holder.place(relx=.5,rely=.5,anchor='center')
        self.theme_button(screen).place(relx=1,x=-16,y=16,anchor='ne')
        if first:
            self.signup_form(holder)
        else:
            self.login_form(holder)
        self.username.focus_set()

    def login_form(self,holder):
        card=self.card(holder,'UTK Manager','Log in to continue.')
        card.pack()
        self.username=self.field(card,1,'Username')
        self.password=self.field(card,2,'Password',show='•')
        self.link(card,'Forgot password?',self.forgot).grid(row=6,column=0,sticky='e',pady=(6,0))
        self.button(card,20,'Log in',self.login,sticky='ew')
        self.lock_label=ttk.Label(card,style='Hint.TLabel')
        self.lock_label.grid(row=21,column=0,pady=(6,0))
        ttk.Button(card,text='New here? Sign up',style='Primary.TButton',
                   command=lambda:self.show_login(signup=True)).grid(row=22,column=0,sticky='ew',pady=(8,0))
        self.bind('<Return>',lambda event:self.login())

    def signup_form(self,holder):
        self.steps(holder,0).pack(pady=(0,8))
        card=self.card(holder,'Create your login','Fill in all the fields.')
        card.pack()
        card.configure(padding=(30,14))
        entries=[]
        for row,(text,show) in enumerate((('Username',''),('Password','•'),('Confirm password','•'),
                                          ('Email (for password reset)',''),('Birth year (YYYY)',''))):
            ttk.Label(card,text=text,style='Card.TLabel',font=(FONT,11)).grid(row=row+2,column=0,sticky='w',padx=(0,12),pady=3)
            entry=ttk.Entry(card,width=24,font=(FONT,12),show=show)
            entry.grid(row=row+2,column=1,sticky='w',pady=3)
            entries.append(entry)
        self.username,self.password,self.confirm,self.email,self.year=entries
        rules=ttk.Frame(card,style='Card.TFrame')
        rules.grid(row=7,column=0,columnspan=2,sticky='w',pady=(6,0))
        self.rule_labels=[ttk.Label(rules,style='Card.TLabel',font=(FONT,11)) for _ in range(5)]
        for n,label in enumerate(self.rule_labels):
            label.grid(row=n//2,column=n%2,sticky='w',padx=(0,18))
        for entry in (self.password,self.confirm):
            entry.bind('<KeyRelease>',lambda event:self.check_rules())
        self.check_rules()
        self.agree=tk.BooleanVar(value=False)
        ttk.Checkbutton(card,text='I accept the Terms and the Privacy Policy',variable=self.agree,
                        style='Card.TCheckbutton').grid(row=8,column=0,columnspan=2,sticky='w',pady=(8,0))
        links=ttk.Frame(card,style='Card.TFrame')
        links.grid(row=9,column=0,columnspan=2,sticky='w')
        for title in TERMS:
            self.link(links,title,lambda t=title:self.show_terms(t)).pack(side='left',padx=(0,16))
        self.button(card,20,'Create login',self.register,sticky='ew')
        card.grid_slaves(row=20)[0].grid_configure(columnspan=2,pady=(10,0))
        if has_user():
            self.link(links,'Back to log in',self.show_login).pack(side='left')
        self.bind('<Return>',lambda event:self.register())

    def check_rules(self):
        password=self.password.get()
        rules=security.password_rules(password)
        rules.append(('Passwords match',bool(password) and password==self.confirm.get()))
        for label,(text,ok) in zip(self.rule_labels,rules):
            label.configure(text=('✓ ' if ok else '✗ ')+text,foreground='#22a559' if ok else '#e5534b')

    def register(self):
        username=self.username.get().strip()
        password=self.password.get()
        email=self.email.get().strip()
        year=self.year.get().strip()
        if not username:
            return self.error('Please enter a username.')
        if not security.password_ok(password):
            return self.error('Your password misses a rule marked ✗.')
        if password!=self.confirm.get():
            return self.error('The passwords do not match.')
        if not EMAIL.match(email):
            return self.error('Please enter a valid email.')
        this_year=time.localtime().tm_year
        if not (year.isdecimal() and 1900<=int(year)<=this_year):
            return self.error('Please enter your birth year, like 2000.')
        if this_year-int(year)<security.MIN_AGE:
            return self.error(f'You must be {security.MIN_AGE} or older.')
        if not self.agree.get():
            return self.error('Please accept the Terms and the Privacy Policy.')
        if user_exists(username):
            return self.error('That username is already taken.')
        create_user(username,password)
        save_profile(username,email,int(year))
        self.user=username
        self.show_main()
        particles(self,self.winfo_width()//2,self.winfo_height()//2)

    def login(self):
        username=self.username.get().strip()
        if security.seconds_locked(username):
            return self.countdown(username)
        if check_login(username,self.password.get()):
            security.clear_attempts(username)
            self.user=username
            return self.show_main()
        self.password.delete(0,'end')
        left=security.wrong_attempt(username)
        if left:
            self.error(f'Wrong username or password. Tries left: {left}')
        else:
            self.countdown(username)

    def countdown(self,username):
        label=self.lock_label
        if self.mode!='login' or not label.winfo_exists():
            return
        wait=security.seconds_locked(username)
        if wait:
            self.hide_toast()
       ',tags=tag)
            else:
                canvas.create_rectangle(x-28,y-15,x+28,y+15,fill='#3f8f4f',outline='#cfe8d3',width=2,tags=tag)
                canvas.create_oval(x-9,y-9,x+9,y+9,outline='#cfe8d3',tags=tag)
                canvas.create_text(x,y,text='$',font=(FONT,12,'bold'),fill='#e7f5ea',tags=tag)
            self.money.append((tag,random.randint(4,9)))
        left,right,top,bottom=w//2-200,w//2+200,h-80,h-66
        canvas.create_rectangle(left,top,right,bottom,outline='#374151')
        self.bar=canvas.create_rectangle(left,top,left,bottom,fill='#e0b052',width=0)
        self.loading_text=canvas.create_text(w//2,h-102,text='Loading',font=(FONT,14),fill='#e5e7eb')
        self.progress=0
        self.tick(w,h,left,top,bottom)

    def tick(self,w,h,left,top,bottom):
        self.progress+=1.6
        self.canvas.coords(self.bar,left,top,left+4*min(self.progress,100),bottom)
        self.canvas.itemconfigure(self.loading_text,text='Loading'+'.'*(int(self.progress/8)%4))
        for tag,speed in self.money:
            self.canvas.move(tag,0,speed)
            box=self.canvas.bbox(tag)
            if box and box[1]>h:
                self.canvas.move(tag,0,-(h+100+random.randint(0,150)))
        if self.progress>=100:
            self.show_login()
        else:
            self.after_id=self.after(40,lambda:self.tick(w,h,left,top,bottom))

    # ---------- theme ----------
    def theme_button(self,parent):
        button=ttk.Button(parent,text='Light theme' if self.theme=='dark' else 'Dark theme',style='Side.TButton')
        button.configure(command=lambda:self.toggle_theme(button))
        return button

    def toggle_theme(self,button):
        if self.switching:
            return
        self.switching=True
        x=button.winfo_rootx()-self.winfo_rootx()+button.winfo_width()//2
        y=button.winfo_rooty()-self.winfo_rooty()+button.winfo_height()//2
        new='light' if self.theme=='dark' else 'dark'
        circle_reveal(self,x,y,THEMES[new]['BG'],lambda:self.apply_theme(new))

    def apply_theme(self,new):
        self.theme=new
        self.switching=False
        set_setting('theme',new)
        self.setup_style()
        if self.mode=='main':
            page=self.current
            self.show_main()
            self.open_page(page,animate=False)
        elif self.mode=='login':
            self.show_login(signup=self.signing_up)

    # ---------- login ----------
    def steps(self,parent,done):
        """Create login -> Add account -> Go, with the current step highlighted."""
        row=tk.Canvas(parent,width=420,height=58,bg=BG,highlightthickness=0)
        for n,name in enumerate(STEPS):
            x=60+n*150
            colour='#22c55e' if n<done else BLUE if n==done else '#64748b'
            if n:
                row.create_line(x-135,18,x-15,18,width=3,fill='#22c55e' if n<=done else '#64748b')
            row.create_oval(x-13,5,x+13,31,fill=colour,outline='')
            row.create_text(x,18,text='✓' if n<done else str(n+1),fill=WHITE,font=(FONT,11,'bold'))
            row.create_text(x,47,text=name,fill=TEXT,font=(FONT,11))
        return row

    def link(self,parent,text,command):
        label=ttk.Label(parent,text=text,style='Card.TLabel',foreground='#3b82f6',cursor='hand2',
                        font=(FONT,11,'underline'))
        label.bind('<Button-1>',lambda event:command())
        return label

    def dialog(self,title):
        box=tk.Toplevel(self,bg=CARD)
        box.title(title)
        box.transient(self)
        box.resizable(False,False)
        card=ttk.Frame(box,style='Card.TFrame',padding=24)
        card.pack(fill='both',expand=True)
        box.bind('<Escape>',lambda event:box.destroy())
        box.after(50,lambda:box.winfo_exists() and box.grab_set())
        return box,card

    def show_terms(self,title):
        box,card=self.dialog(title)
        ttk.Label(card,text=title,style='CardTitle.TLabel').pack(anchor='w')
        ttk.Label(card,text=TERMS[title],style='Card.TLabel',wraplength=430,justify='left').pack(anchor='w',pady=14)
        ttk.Button(card,text='Close',style='Primary.TButton',command=box.destroy).pack(anchor='e')

    def show_login(self,signup=False):
        self.mode='login'
        screen=self.new_screen()
        first=signup or not has_user()              # True shows the sign up form
        self.signing_up=first
        holder=ttk.Frame(screen)
        holder.place(relx=.5,rely=.5,anchor='center')
        self.theme_button(screen).place(relx=1,x=-16,y=16,anchor='ne')
        if first:
            self.signup_form(holder)
        else:
            self.login_form(holder)
        self.username.focus_set()

    def login_form(self,holder):
        card=self.card(holder,'UTK Manager','Log in to continue.')
        card.pack()
        self.username=self.field(card,1,'Username')
        self.password=self.field(card,2,'Password',show='•')
        self.link(card,'Forgot password?',self.forgot).grid(row=6,column=0,sticky='e',pady=(6,0))
        self.button(card,20,'Log in',self.login,sticky='ew')
        self.lock_label=ttk.Label(card,style='Hint.TLabel')
        self.lock_label.grid(row=21,column=0,pady=(6,0))
        ttk.Button(card,text='New here? Sign up',style='Primary.TButton',
                   command=lambda:self.show_login(signup=True)).grid(row=22,column=0,sticky='ew',pady=(8,0))
        self.bind('<Return>',lambda event:self.login())

    def signup_form(self,holder):
        self.steps(holder,0).pack(pady=(0,8))
        card=self.card(holder,'Create your login','Fill in all the fields.')
        card.pack()
        card.configure(padding=(30,14))
        entries=[]
        for row,(text,show) in enumerate((('Username',''),('Password','•'),('Confirm password','•'),
                                          ('Email (for password reset)',''),('Birth year (YYYY)',''))):
            ttk.Label(card,text=text,style='Card.TLabel',font=(FONT,11)).grid(row=row+2,column=0,sticky='w',padx=(0,12),pady=3)
            entry=ttk.Entry(card,width=24,font=(FONT,12),show=show)
            entry.grid(row=row+2,column=1,sticky='w',pady=3)
            entries.append(entry)
        self.username,self.password,self.confirm,self.email,self.year=entries
        rules=ttk.Frame(card,style='Card.TFrame')
        rules.grid(row=7,column=0,columnspan=2,sticky='w',pady=(6,0))
        self.rule_labels=[ttk.Label(rules,style='Card.TLabel',font=(FONT,11)) for _ in range(5)]
        for n,label in enumerate(self.rule_labels):
            label.grid(row=n//2,column=n%2,sticky='w',padx=(0,18))
        for entry in (self.password,self.confirm):
            entry.bind('<KeyRelease>',lambda event:self.check_rules())
        self.check_rules()
        self.agree=tk.BooleanVar(value=False)
        ttk.Checkbutton(card,text='I accept the Terms and the Privacy Policy',variable=self.agree,
                        style='Card.TCheckbutton').grid(row=8,column=0,columnspan=2,sticky='w',pady=(8,0))
        links=ttk.Frame(card,style='Card.TFrame')
        links.grid(row=9,column=0,columnspan=2,sticky='w')
        for title in TERMS:
            self.link(links,title,lambda t=title:self.show_terms(t)).pack(side='left',padx=(0,16))
        self.button(card,20,'Create login',self.register,sticky='ew')
        card.grid_slaves(row=20)[0].grid_configure(columnspan=2,pady=(10,0))
        if has_user():
            self.link(links,'Back to log in',self.show_login).pack(side='left')
        self.bind('<Return>',lambda event:self.register())

    def check_rules(self):
        password=self.password.get()
        rules=security.password_rules(password)
        rules.append(('Passwords match',bool(password) and password==self.confirm.get()))
        for label,(text,ok) in zip(self.rule_labels,rules):
            label.configure(text=('✓ ' if ok else '✗ ')+text,foreground='#22a559' if ok else '#e5534b')

    def register(self):
        username=self.username.get().strip()
        password=self.password.get()
        email=self.email.get().strip()
        year=self.year.get().strip()
        if not username:
            return self.error('Please enter a username.')
        if not security.password_ok(password):
            return self.error('Your password misses a rule marked ✗.')
        if password!=self.confirm.get():
            return self.error('The passwords do not match.')
        if not EMAIL.match(email):
            return self.error('Please enter a valid email.')
        this_year=time.localtime().tm_year
        if not (year.isdecimal() and 1900<=int(year)<=this_year):
            return self.error('Please enter your birth year, like 2000.')
        if this_year-int(year)<security.MIN_AGE:
            return self.error(f'You must be {security.MIN_AGE} or older.')
        if not self.agree.get():
            return self.error('Please accept the Terms and the Privacy Policy.')
        if user_exists(username):
            return self.error('That username is already taken.')
        create_user(username,password)
        save_profile(username,email,int(year))
        self.user=username
        self.show_main()
        particles(self,self.winfo_width()//2,self.winfo_height()//2)

    def login(self):
        username=self.username.get().strip()
        if security.seconds_locked(username):
            return self.countdown(username)
        if check_login(username,self.password.get()):
            security.clear_attempts(username)
            self.user=username
            return self.show_main()
        self.password.delete(0,'end')
        left=security.wrong_attempt(username)
        if left:
            self.error(f'Wrong username or password. Tries left: {left}')
        else:
            self.countdown(username)

    def countdown(self,username):
        label=self.lock_label
        if self.mode!='login' or not label.winfo_exists():
            return
        wait=security.seconds_locked(username)
        if wait:
            self.hide_toast()
                if self.lock_job:
            self.after_cancel(self.lock_job)
        self.lock_job=self.after(500,self.countdown,username) if wait else None

    # ---------- forgot password ----------
    def forgot(self):
        box,card=self.dialog('Reset password')
        ttk.Label(card,text='Reset password',style='CardTitle.TLabel').grid(row=0,column=0,sticky='w')
        name=self.field(card,1,'Username')
        name.insert(0,self.username.get().strip())
        info=ttk.Label(card,style='Hint.TLabel',wraplength=320)
        info.grid(row=30,column=0,sticky='w',pady=(10,0))
        state={'code':None,'user':None,'until':0,'tries':0,'sent':0}

        def send():
            user=name.get().strip()
            email=get_email(user)
            if not email:
                return info.configure(text='That username has no recovery email.')
            if time.time()-state['sent']<60:
                return info.configure(text='Please wait a minute before asking again.')
            state['sent']=time.time()
            code,result=security.new_otp(),[]
            def work():
                try:
                    security.send_otp(email,code)
                    result.append(None)
                except Exception as error:
                    result.append(str(error))
            def check():
                if not box.winfo_exists():
                    return
                if not result:
                    return box.after(200,check)
                if result[0]:
                    state['sent']=0
                    return info.configure(text='Could not send: '+result[0])
                state.update(code=code,user=user,until=time.time()+security.OTP_SECONDS,tries=3)
                info.configure(text=f'Code sent to {email[:2]}***@{email.split("@")[1]}. It works for 5 minutes.')
            info.configure(text='Sending...')
            threading.Thread(target=work,daemon=True).start()
            check()

        ttk.Button(card,text='Send code',style='Primary.TButton',command=send).grid(row=4,column=0,sticky='ew',pady=(10,0))
        code_entry=self.field(card,3,'6 digit code')
        new=self.field(card,4,'New password (6+, upper, lower, symbol)',show='•')

        def reset():
            if not state['code'] or time.time()>state['until'] or state['tries']<1:
                return info.configure(text='Ask for a new code first.')
            if code_entry.get().strip()!=state['code']:
                state['tries']-=1
                return info.configure(text=f'Wrong code. Tries left: {state["tries"]}')
            if not security.password_ok(new.get()):
                return info.configure(text='Use 6+ characters with upper, lower case and a symbol.')
            set_password(state['user'],new.get())
            security.clear_attempts(state['user'])
            box.destroy()
            self.notify('✓  Password changed. Log in now.','#15803d')

        ttk.Button(card,text='Change password',style='Primary.TButton',command=reset).grid(row=20,column=0,sticky='ew',pady=(14,0))

    def recovery_email(self):
        box,card=self.dialog('Recovery email')
        entry=self.field(card,0,'Email for password reset codes')
        entry.insert(0,get_email(self.user) or '')
        password=self.field(card,1,'Your password',show='•')
        def save():
            if not EMAIL.match(entry.get().strip()):
                return self.error('Please enter a valid email.')
            if not check_login(self.user,password.get()):
                return self.error('Wrong password.')
            save_profile(self.user,entry.get().strip())
            box.destroy()
            self.notify('✓  Recovery email saved.','#15803d')
        self.button(card,20,'Save',save,sticky='ew')

    # ---------- main window ----------
    def show_main(self):
        self.mode='main'
        self.a=Bank.load_all()
        self.cash=self.a.setdefault(0,Bank('cash',0,0,True))
        screen=self.new_screen()
        # ... continues through line 870 ...
       
