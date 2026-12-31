import os
import random
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog
from bank1 import Bank
from Database import (has_user, create_user, check_login, get_setting, set_setting, load_transactions,
                      user_exists, save_profile, get_email, set_password, export_csv)
from effects import HoldButton, circle_reveal, elastic
from liquid import MetalTitle, Pills, AccountCards
from terms import TERMS
import responsive
import security

METHODS={'Cash':'c','Cheque':'ce','Transfer':'t'}

THEMES={
    'dark': dict(NAVY='#070a12',BLUE='#2563eb',BG='#0b1020',CARD='#141b2d',TEXT='#e5e7eb',GREY='#94a3b8',FIELD='#0f1626',LINE='#334155',
                 HOT='#2563eb',BRAND='#ffffff',DOWN='#1d4ed8',HOVER='#24406f',HEAD='#0f1626',HEADFG='#94a3b8',EDGE='#141b2d',OK='#16a34a',RING='#22c55e'),
    'light':dict(NAVY='#14284b',BLUE='#2563eb',BG='#f1f5f9',CARD='#ffffff',TEXT='#0f172a',GREY='#64748b',FIELD='#ffffff',LINE='#cbd5e1',
                 HOT='#2563eb',BRAND='#ffffff',DOWN='#1d4ed8',HOVER='#24406f',HEAD='#ffffff',HEADFG='#64748b',EDGE='#ffffff',OK='#16a34a',RING='#22c55e'),
}
ORDER=('dark','light')              # the theme button switches between these
NAVY,BLUE,BG,CARD,TEXT,GREY=(THEMES['dark'][k] for k in ('NAVY','BLUE','BG','CARD','TEXT','GREY'))
WHITE='#ffffff'                 # text on coloured buttons
FONT='Helvetica'
LOGO_LETTERS=(('U','#e0b052'),('t','#d98e6a'),('k','#3b82f6'))    # gold, copper, blue
HERE=os.path.dirname(os.path.abspath(__file__))
EMAIL=re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
STEPS=('Create login','Add account','Go')
def money(value,sign=False):
    """Indian rupee format, for example ₹12,34,567.50"""
    whole,paise=f'{abs(value):.2f}'.split('.')
    head,tail=whole[:-3],whole[-3:]
    groups=[]
    while head:
        groups.insert(0,head[-2:])
        head=head[:-2]
    mark='-' if value<0 else '+' if sign else ''
    return f"{mark}₹{','.join(groups+[tail])}.{paise}"


def play(name):
    """A short Mac system sound; silent on other computers."""
    path=f'/System/Library/Sounds/{name}.aiff'
    if sys.platform=='darwin' and os.path.exists(path):
        subprocess.Popen(['afplay',path])


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('UTK Manager')
        self.geometry('960x700')
        self.minsize(320,600)                    # smallest size the window can be
        self.theme=get_setting('theme','dark')       # dark is the default
        if self.theme not in THEMES:
            self.theme='dark'
        self.after_id=None
        self.toast=None
        self.toast_id=None
        self.ticket=None
        self.mode='intro'
        self.current='Dashboard'
        self.logo=None
        self.user=None
        self.lock_job=None
        self.glide_job=None
        self.switching=False
        self.signing_up=False
        self.setup_style()
        self.screen=None
        self.narrow=False
        responsive.watch(self)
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
        s.configure('Panel.TFrame',background=CARD,relief='solid',borderwidth=2,
                    bordercolor=t['EDGE'],lightcolor=t['EDGE'],darkcolor=t['EDGE'])
        s.configure('Side.TFrame',background=NAVY)
        s.configure('TLabel',background=BG,foreground=TEXT,font=(FONT,13))
        s.configure('Title.TLabel',font=(FONT,22,'bold'))
        s.configure('Card.TLabel',background=CARD)
        s.configure('Card.TCheckbutton',background=CARD,foreground=TEXT,font=(FONT,11))
        s.map('Card.TCheckbutton',background=[('active',CARD)])
        s.configure('CardTitle.TLabel',background=CARD,font=(FONT,20,'bold'))
        s.configure('Hint.TLabel',background=CARD,foreground=GREY,font=(FONT,11))
        s.configure('Brand.TLabel',background=NAVY,foreground=t['BRAND'],font=(FONT,17,'bold'))
        s.configure('TEntry',padding=7,fieldbackground=t['FIELD'],foreground=TEXT,insertcolor=TEXT,bordercolor=t['LINE'],lightcolor=t['LINE'],darkcolor=t['LINE'])
        s.map('TEntry',fieldbackground=[('disabled',CARD)],foreground=[('disabled',GREY)])
        s.configure('Error.TEntry',padding=7,fieldbackground=t['FIELD'],foreground=TEXT,insertcolor=TEXT,
                    bordercolor='#ef4444',lightcolor='#ef4444',darkcolor='#ef4444')
        s.map('Error.TEntry',bordercolor=[('focus','#ef4444')],lightcolor=[('focus','#ef4444')],
              darkcolor=[('focus','#ef4444')])
        s.configure('Error.TLabel',background=CARD,foreground='#ef4444',font=(FONT,11,'bold'))
        s.configure('Locked.TButton',background=NAVY,foreground='#5b6b8c',anchor='w')
        s.map('Locked.TButton',background=[('active',NAVY)])
        s.configure('TCombobox',padding=7,fieldbackground=t['FIELD'],background=t['FIELD'],foreground=TEXT,arrowcolor=TEXT,bordercolor=t['LINE'])
        s.map('TCombobox',fieldbackground=[('readonly',t['FIELD'])],foreground=[('readonly',TEXT)])
        s.configure('TButton',padding=(16,9),font=(FONT,12,'bold'),borderwidth=0)
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE)
        s.map('Primary.TButton',background=[('active',t['DOWN'])])
        s.configure('Secondary.TButton',background=CARD,foreground=TEXT,borderwidth=1,padding=(6,9),
                    bordercolor=t['LINE'],lightcolor=CARD,darkcolor=CARD)
        s.map('Secondary.TButton',background=[('active',t['FIELD'])])
        s.configure('Side.TButton',background=NAVY,foreground=WHITE,anchor='w')
        s.map('Side.TButton',background=[('active',t['HOVER'])])
        s.configure('Current.TButton',background=t['HOT'],foreground=WHITE,anchor='w')
        s.map('Current.TButton',background=[('active',t['HOT'])])
        s.map('Side.TButton',background=[('disabled',NAVY),('active',t['HOVER'])],
              foreground=[('disabled','#5b6b8c')])
        s.configure('Treeview',rowheight=30,font=(FONT,12),background=CARD,fieldbackground=CARD,foreground=TEXT,bordercolor=t['LINE'])
        s.map('Treeview',background=[('selected',BLUE)],foreground=[('selected',WHITE)])
        s.configure('Treeview.Heading',font=(FONT,11,'bold'),padding=8,background=t['HEAD'],foreground=t['HEADFG'],
                    relief='flat',borderwidth=0)
        s.map('Treeview.Heading',background=[('active',t['HEAD'])],relief=[('active','flat'),('pressed','flat')])
        s.map('Vertical.TScrollbar',background=[('disabled',CARD)],arrowcolor=[('disabled',CARD)])
        s.layout('Treeview',[('Treeview.treearea',{'sticky':'nsew'})])      # no box around tables
        s.configure('Vertical.TScrollbar',background=t['LINE'],troughcolor=CARD,borderwidth=0,
                    arrowcolor=GREY,bordercolor=CARD,lightcolor=t['LINE'],darkcolor=t['LINE'])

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
        self.hide_ticket()
        return self.screen

    def card(self,parent,title,hint):
        card=ttk.Frame(parent,style='Panel.TFrame',padding=30)
        ttk.Label(card,text=title,style='CardTitle.TLabel').grid(row=0,column=0,sticky='w')
        ttk.Label(card,text=hint,style='Hint.TLabel').grid(row=1,column=0,sticky='w',pady=(2,10))
        return card

    def field(self,card,row,text,show=''):
        ttk.Label(card,text=text,style='Card.TLabel').grid(row=row*2,column=0,sticky='w',pady=(8,3))
        entry=ttk.Entry(card,width=34,font=(FONT,13),show=show)
        entry.grid(row=row*2+1,column=0,sticky='w')
        entry.title=text.split(' (')[0]
        return entry

    def choice(self,card,row,text):
        ttk.Label(card,text=text,style='Card.TLabel').grid(row=row*2,column=0,sticky='w',pady=(8,3))
        t=THEMES[self.theme]
        box=Pills(card,METHODS,CARD,t['LINE' if self.theme=='light' else 'FIELD'],BLUE,TEXT)     # pill that glides
        box.grid(row=row*2+1,column=0,sticky='ew')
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
            x=cx+(self.letter-1)*min(170,cx//2)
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
        half=min(200,w//2-20)
        left,right,top,bottom=w//2-half,w//2+half,h-80,h-66
        canvas.create_rectangle(left,top,right,bottom,outline='#374151')
        self.bar=canvas.create_rectangle(left,top,left,bottom,fill='#e0b052',width=0)
        self.loading_text=canvas.create_text(w//2,h-102,text='Loading',font=(FONT,14),fill='#e5e7eb')
        self.progress=0
        self.tick(w,h,left,top,bottom)

    def tick(self,w,h,left,top,bottom):
        self.progress+=1.6
        self.canvas.coords(self.bar,left,top,left+(w-2*left)*min(self.progress,100)/100,bottom)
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
        button=ttk.Button(parent,text=ORDER[(ORDER.index(self.theme)+1)%len(ORDER)].title()+' theme',style='Side.TButton')
        button.configure(command=lambda:self.toggle_theme(button))
        return button

    def toggle_theme(self,button):
        if self.switching:
            return
        self.switching=True
        x=button.winfo_rootx()-self.winfo_rootx()+button.winfo_width()//2
        y=button.winfo_rooty()-self.winfo_rooty()+button.winfo_height()//2
        new=ORDER[(ORDER.index(self.theme)+1)%len(ORDER)]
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
        t=THEMES[self.theme]
        area=ttk.Frame(card,style='Card.TFrame')
        area.pack(fill='both',expand=True,pady=14)
        text=tk.Text(area,width=52,height=18,wrap='word',font=(FONT,12),bg=t['CARD'],fg=t['TEXT'],
                     relief='flat',highlightthickness=0,spacing3=2)
        bar=ttk.Scrollbar(area,command=text.yview)
        text.configure(yscrollcommand=bar.set)
        bar.pack(side='right',fill='y')
        text.pack(side='left',fill='both',expand=True)
        text.tag_configure('head',font=(FONT,12,'bold'),spacing1=6)
        for block in TERMS[title].split('\n\n'):
            first,_,rest=block.partition('\n')
            if rest:
                text.insert('end',first+'\n','head')
            text.insert('end',(rest or first)+'\n\n')
        text.configure(state='disabled')          # read only
        ttk.Button(card,text='Close',style='Primary.TButton',command=box.destroy).pack(anchor='e')

    def show_login(self,signup=False):
        self.mode='login'
        screen=self.new_screen()
        first=signup or not has_user()              # True shows the sign up form
        self.signing_up=first
        self.scroll=responsive.Scroll(screen,BG)
        self.scroll.pack(fill='both',expand=True)
        holder=self.holder=ttk.Frame(self.scroll.inner)
        holder.pack(expand=True)
        self.scroll.height_needed=lambda:holder.winfo_reqheight()+16
        self.theme_button(screen).place(relx=1,x=-16,y=16,anchor='ne')
        if first:
            self.signup_form(holder)
        else:
            self.login_form(holder)
        responsive.change_layout(self)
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
        ttk.Button(card,text='New here? Sign up',style='Secondary.TButton',
                   command=lambda:self.show_login(signup=True)).grid(row=22,column=0,sticky='ew',pady=(8,0))
        self.bind('<Return>',lambda event:self.login())

    def signup_form(self,holder):
        self.steps_bar=self.steps(holder,0)
        self.steps_bar.pack(pady=(0,8))
        card=self.card(holder,'Create your login','Fill in all the fields.')
        card.pack()
        card.configure(padding=(30,14))
        entries=[]
        for row,(text,show) in enumerate((('Username',''),('Password','•'),('Confirm password','•'),
                                          ('Email (for password reset)',''),('Date of birth (DD-MM-YYYY)',''))):
            ttk.Label(card,text=text,style='Card.TLabel',font=(FONT,11)).grid(row=row+2,column=0,sticky='w',padx=(0,12),pady=3)
            entry=ttk.Entry(card,width=24,font=(FONT,12),show=show)
            entry.grid(row=row+2,column=1,sticky='w',pady=3)
            entry.title=text.split(' (')[0]
            entries.append(entry)
        self.username,self.password,self.confirm,self.email,self.dob=entries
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
        dob=self.dob.get().strip()
        if not username:
            return self.fail(self.username,'it is empty. Type a name.')
        if not security.password_ok(password):
            return self.fail(self.password,'missing: '+', '.join(t.lower() for t,ok in security.password_rules(password) if not ok)+'.')
        if password!=self.confirm.get():
            return self.fail(self.confirm,'it is not the same as the password above.')
        if not EMAIL.match(email):
            return self.fail(self.email,'it must look like name@example.com.')
        age=security.age_from(dob)
        if age is None:
            return self.fail(self.dob,'type a real date, like 25-03-2000.')
        if age<security.MIN_AGE:
            return self.fail(self.dob,f'you must be {security.MIN_AGE} or older to use this app.')
        if not self.agree.get():
            return self.error('Please accept the Terms and the Privacy Policy.')
        if user_exists(username):
            return self.fail(self.username,'someone on this computer already uses it.')
        create_user(username,password)
        save_profile(username,email,int(dob[-4:]))      # only the year is saved
        self.user=username
        self.show_main()
        self.success('Login created',(('Username',username),('Next','Add your first account')))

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
            self.fail(self.password,f'wrong username or password. Tries left: {left}')
        else:
            self.countdown(username)

    def countdown(self,username):
        label=self.lock_label
        if self.mode!='login' or not label.winfo_exists():
            return
        wait=security.seconds_locked(username)
        if wait:
            self.hide_toast()
            label.configure(text=f'Too many wrong attempts. Try again in {wait} seconds.')
        else:
            label.configure(text='')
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
            self.success('Password changed',(('Next','Log in now'),))

        ttk.Button(card,text='Change password',style='Primary.TButton',command=reset).grid(row=20,column=0,sticky='ew',pady=(14,0))

    def recovery_email(self):
        box,card=self.dialog('Recovery email')
        entry=self.field(card,0,'Email for password reset codes')
        entry.insert(0,get_email(self.user) or '')
        password=self.field(card,1,'Your password',show='•')
        def save():
            if not EMAIL.match(entry.get().strip()):
                return self.fail(entry,'it must look like name@example.com.')
            if not check_login(self.user,password.get()):
                return self.fail(password,'that is not your password.')
            save_profile(self.user,entry.get().strip())
            box.destroy()
            self.success('Email saved')
        self.button(card,20,'Save',save,sticky='ew')

    # ---------- main window ----------
    def show_main(self):
        self.mode='main'
        self.a=Bank.load_all()                      # same data as bank.py
        self.cash=self.a.setdefault(0,Bank('cash',0,0,True))
        screen=self.new_screen()

        side=self.side=ttk.Frame(screen,style='Side.TFrame',padding=14,width=220)
        side.pack(side='left',fill='y')
        MetalTitle(side,'UTK Manager',NAVY).pack(anchor='w',pady=(6,24),padx=6)

        right=self.right=ttk.Frame(screen,padding=28)
        right.pack(side='left',fill='both',expand=True)
        open_now=Bank.is_open_now()
        top=ttk.Frame(right)
        top.pack(fill='x')
        self.menu=ttk.Button(top,text='Menu',style='Primary.TButton',width=5,
                             command=lambda:responsive.toggle_menu(self))
        self.status=ttk.Label(top,text='● The bank is open now' if open_now else '● The bank is closed now',
                  foreground='#15803d' if open_now else '#b91c1c')
        self.status.pack(side='right')
        self.scroll=responsive.Scroll(right,BG,
                        lambda:self.pages[self.current].winfo_reqheight() if self.pages else 0)
        self.pages={}
        self.scroll.pack(fill='both',expand=True,pady=(8,0))
        self.body=self.scroll.inner

        self.body.rowconfigure(0,weight=1)
        self.body.columnconfigure(0,weight=1)
        self.buttons={}
        for name,build in (('Dashboard',self.page_dashboard),('Add account',self.page_add),('Accounts',self.page_accounts),
                           ('Transactions',self.page_history),
                           ('Withdraw / Deposit',self.page_money),('Close account',self.page_close)):
            self.pages[name]=build()
            self.pages[name].grid(row=0,column=0,sticky='nsew')
            self.buttons[name]=ttk.Button(side,text=name,style='Side.TButton',width=20,
                                          command=lambda n=name:self.open_page(n))
            self.buttons[name].pack(fill='x',pady=3)
        ttk.Button(side,text='Log out',style='Side.TButton',command=self.show_login).pack(side='bottom',fill='x')
        ttk.Button(side,text='Recovery email',style='Side.TButton',command=self.recovery_email).pack(side='bottom',fill='x',pady=(0,6))
        self.theme_button(side).pack(side='bottom',fill='x',pady=(0,6))

        self.refresh()
        self.lock_pages()
        responsive.change_layout(self)
        self.open_page('Dashboard' if self.has_account() else 'Add account')
        self.hide_toast()

    def has_account(self):
        return any(key!=0 for key in self.a)        # key 0 is the cash account

    def lock_pages(self):
        for name,button in self.buttons.items():
            if name!='Add account':
                button.configure(style='Side.TButton' if self.has_account() else 'Locked.TButton')

    def open_page(self,name,animate=True):
        if name!='Add account' and not self.has_account():
            self.notify(f'{name} is locked: add a bank account first.','#b45309')
            name='Add account'
        self.current=name
        if self.narrow:
            self.side.place_forget()                # close the menu
        self.scroll.canvas.yview_moveto(0)
        for other,page in self.pages.items():
            self.buttons[other].configure(style='Side.TButton' if other=='Add account' or self.has_account() else 'Locked.TButton')
        self.pages[name].tkraise()
        self.buttons[name].configure(style='Current.TButton')
        self.unbind('<Return>')
        if name=='Add account':
            self.bind('<Return>',lambda event:self.add())
            self.new_name.focus_set()
        else:
            self.focus_set()
        self.scroll.fit()                           # draw the page right away
        if animate:
            self.glide(self.pages[name])

    def glide(self,page,n=0):
        """The page starts a little lower and eases into place."""
        if self.glide_job:
            self.after_cancel(self.glide_job)
            self.glide_job=None
        if page.winfo_exists():
            page.grid_configure(pady=(round(36*(1-n/16)**3),0))
            if n<16:
                self.glide_job=self.after(15,self.glide,page,n+1)

    def form_page(self,title,hint):
        page=ttk.Frame(self.body)
        card=self.card(page,title,hint)
        card.configure(padding=(30,16))
        card.pack(anchor='n')
        return page,card

    def page_dashboard(self):
        page=ttk.Frame(self.body)
        ttk.Label(page,text='Dashboard',style='Title.TLabel').grid(row=0,column=0,columnspan=3,sticky='w',pady=(0,16))
        self.stats={}
        for col,title in enumerate(('Open accounts','Total balance','Closed accounts')):
            card=ttk.Frame(page,style='Panel.TFrame',padding=18)
            card.grid(row=1,column=col,sticky='nsew',padx=(0,12))
            ttk.Label(card,text=title,style='Hint.TLabel').pack(anchor='w')
            self.stats[title]=ttk.Label(card,style='CardTitle.TLabel')
            self.stats[title].pack(anchor='w',pady=(6,0))
            page.columnconfigure(col,weight=1,uniform='stats')
        ttk.Label(page,text='Quick actions').grid(row=2,column=0,columnspan=3,sticky='w',pady=(28,8))
        for col,name in enumerate(('Add account','Withdraw / Deposit','Accounts')):
            ttk.Button(page,text=name,style='Primary.TButton' if col==0 else 'Secondary.TButton',
                       command=lambda n=name:self.open_page(n)).grid(row=3,column=col,sticky='ew',padx=(0,12))
        ttk.Label(page,text='Recent transactions').grid(row=4,column=0,columnspan=3,sticky='w',pady=(28,8))
        frame,self.recent=self.make_table(page,(('Date and time',140),('Bank',120),('Type',100),('Amount',100)),height=4)
        frame.grid(row=5,column=0,columnspan=3,sticky='nsew',padx=(0,12))
        return page

    def page_add(self):
        page,card=self.form_page('Add account','Create a new bank account.')
        self.new_name=self.field(card,1,'Bank name (without the word bank)')
        self.new_accno=self.field(card,2,'Account number (10 digits)')
        self.new_balance=self.field(card,3,'Initial balance')
        self.button(card,20,'Add account',self.add,sticky='ew')
        return page

    def page_accounts(self):
        page=ttk.Frame(self.body)
        ttk.Label(page,text='Accounts',style='Title.TLabel').pack(anchor='w')
        self.total=ttk.Label(page,foreground=GREY)
        self.total.pack(anchor='w',pady=(2,12))
        self.cards=AccountCards(page,self,THEMES[self.theme])
        self.cards.pack(fill='x')
        cols=('accno','name','balance','status')
        self.table=ttk.Treeview(page,columns=cols,show='headings')
        for col,title,width in zip(cols,('Account number','Bank name','Balance','Status'),(180,170,130,90)):
            self.table.heading(col,text=title,anchor='w')
            self.table.column(col,width=width,anchor='w')
        self.table.tag_configure('closed',foreground=GREY)
        self.table.pack(fill='both',expand=True)
        self.table.bind('<<TreeviewSelect>>',self.pick)
        ttk.Label(page,text='You cannot type over a balance here, so every change stays in the history.\nClick an account, then use Withdraw / Deposit.',
                  foreground=GREY).pack(anchor='w',pady=(8,0))
        return page

    def make_table(self,parent,columns,height=10):
        frame=ttk.Frame(parent)
        ids=[str(n) for n in range(len(columns))]
        table=ttk.Treeview(frame,columns=ids,show='headings',height=height)
        for col,(title,width) in zip(ids,columns):
            table.heading(col,text=title,anchor='w')
            table.column(col,width=width,minwidth=60,anchor='w')
        table.tag_configure('in',foreground='#22a559')
        table.tag_configure('out',foreground='#e5534b')
        bar=ttk.Scrollbar(frame,orient='vertical',command=table.yview)
        table.configure(yscrollcommand=bar.set)
        table.pack(side='left',fill='both',expand=True)
        bar.pack(side='right',fill='y')
        elastic(table)
        return frame,table

    def page_history(self):
        page=ttk.Frame(self.body)
        ttk.Label(page,text='Transactions',style='Title.TLabel').pack(anchor='w')
        row=ttk.Frame(page)
        row.pack(fill='x',pady=(6,12))
        ttk.Label(row,text='Show account',foreground=GREY).pack(side='left')
        self.filter=ttk.Combobox(row,state='readonly',width=30,font=(FONT,12))
        self.filter.pack(side='left',padx=10)
        self.filter.bind('<<ComboboxSelected>>',lambda event:self.show_history())
        ttk.Button(row,text='Export CSV',style='Secondary.TButton',command=self.export).pack(side='right')
        frame,self.history=self.make_table(page,(('Date and time',140),('Account',100),('Bank',90),('Type',75),
                                                 ('Method',80),('Amount',115),('Balance',115)))
        frame.pack(fill='both',expand=True)
        return page

    def fill(self,table,rows,full=True):
        table.delete(*table.get_children())
        for when,accno,name,kind,method,amount,balance in rows:
            tags=('in',) if amount>0 else ('out',) if amount<0 else ()
            if full:
                values=(when,accno,name,kind,method or '-',money(amount,True),money(balance))
            else:
                values=(when,name,kind,money(amount,True))
            table.insert('','end',values=values,tags=tags)

    def chosen_account(self):
        choice=self.filter.get().split(' ')[0]
        return None if choice in ('','All') else choice      # None means every account

    def show_history(self):
        self.fill(self.history,load_transactions(self.chosen_account()))

    def export(self):
        path=filedialog.asksaveasfilename(parent=self,title='Export history',defaultextension='.csv',
                                          initialfile='history.csv',filetypes=[('CSV file','*.csv')])
        if not path:                                        # Cancel was pressed
            return
        try:
            count=export_csv(path,self.chosen_account())
        except OSError as error:
            return self.error(f'Could not save: {error.strerror}')
        self.success('History exported',(('Rows',str(count)),('File',os.path.basename(path)[-30:])))

    def page_money(self):
        page,card=self.form_page('Withdraw / Deposit','Move money in or out of an account.')
        self.accno=self.field(card,1,'Account number')
        self.amount=self.field(card,2,'Amount')
        self.method=self.choice(card,3,'Method')
        self.other=self.field(card,4,'Other account')
        self.lock_other(card,9,self.method,self.other,('t',),'Locked: only a Transfer uses a second account.')
        row=ttk.Frame(card,style='Card.TFrame')
        row.grid(row=20,column=0,sticky='w')
        ttk.Button(row,text='Withdraw',style='Secondary.TButton',command=self.withdraw).grid(row=0,column=0,pady=(18,0))
        ttk.Label(row,text='  ',style='Card.TLabel').grid(row=0,column=1)
        self.button(row,0,'Deposit',self.deposit,column=2)
        return page

    def lock_other(self,card,row,method,entry,needed,why):
        entry.grid_configure(row=row)
        note=ttk.Label(card,style='Hint.TLabel')
        note.grid(row=row+1,column=0,sticky='w')
        value=tk.StringVar(self,value=method.get())
        method.configure(textvariable=value)
        method.value=value                       # keep the variable alive

        def update(*_):
            open_=METHODS[value.get()] in needed
            entry.state(['!disabled'] if open_ else ['disabled'])
            note.configure(text='Type the other account number.' if open_ else why)
            if not open_:
                self.clear_error(card)
        value.trace_add('write',update)
        update()

    def page_close(self):
        page,card=self.form_page('Close account','The balance is moved out before closing.')
        self.close_accno=self.field(card,1,'Account number')
        self.close_method=self.choice(card,2,'Take money by')
        self.close_other=self.field(card,3,'Other account')
        self.lock_other(card,7,self.close_method,self.close_other,('ce','t'),'Locked: cash goes to you, not to another account.')
        self.hold=HoldButton(card,'close account',self.close_account,'#dc2626',CARD)
        self.hold.grid(row=20,column=0,sticky='w',pady=(18,0))
        return page

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        count,total=0,0
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                tags=() if b.is_active else ('closed',)
                self.table.insert('','end',iid=key,values=(key,b.name,money(b.balance),state),tags=tags)
                if b.is_active:
                    count+=1
                    total+=b.balance
        self.stats['Open accounts'].configure(text=str(count))
        self.stats['Total balance'].configure(text=money(total))
        closed=sum(1 for key,b in self.a.items() if key!=0 and not b.is_active)
        self.stats['Closed accounts'].configure(text=str(closed))
        self.fill(self.recent,load_transactions()[:5],full=False)
        current=self.filter.get()
        choices=['All accounts']+[f'{key}  {b.name}' for key,b in self.a.items() if key!=0]
        self.filter.configure(values=choices)
        self.filter.set(current if current in choices else 'All accounts')
        self.show_history()
        self.total.configure(text=f'Open accounts: {count}     Total balance: {money(total)}')
        self.show_cards()

    def show_cards(self):
        key=f'favourites_{self.user}'
        favourites=set(filter(None,get_setting(key,'').split(',')))
        def save(number,liked):
            favourites.add(number) if liked else favourites.discard(number)
            set_setting(key,','.join(sorted(favourites)))
            self.show_cards()                     # favourites move to the front
            self.scroll.fit()
        accounts=[(k,b.name,b.balance) for k,b in self.a.items() if k!=0 and b.is_active]
        self.cards.show(accounts,load_transactions(),favourites,money,save)

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,title,lines,method='',count=None):
        for entry in (self.new_name,self.accno,self.close_accno):
            self.clear_error(entry.master)
        Bank.save_all(self.a,method)
        self.refresh()
        self.success(title,lines,count)

    def error(self,message):
        self.notify('✕  '+message,'#b91c1c')

    def fail(self,entry,why):
        """Red border on the wrong field, with the field's name and the reason at the top of the form."""
        self.hide_toast()
        self.clear_error(entry.master)
        card=entry.master
        entry.configure(style='Error.TEntry')
        label=ttk.Label(card,text=f'✕ {entry.title}: {why}',style='Error.TLabel',wraplength=330,justify='left')
        # the message takes the hint's place under the title, so the form does not grow off screen
        card.hint=next((w for w in card.grid_slaves(row=1,column=0)
                        if w.winfo_class()=='TLabel' and str(w.cget('style'))=='Hint.TLabel'),None)
        if card.hint:
            card.hint.grid_remove()
        label.grid(row=1 if card.hint else 40,column=0,columnspan=2,sticky='w',pady=(2,6))
        card.error=(entry,label)
        entry.bind('<KeyPress>',lambda event:event.keysym not in ('Return','KP_Enter') and self.clear_error(card))
        entry.focus_set()
        play('Basso')
        self.shake(entry,[14,0,11,0,8,0,5,0,2,0])

    def shake(self,entry,moves):
        if moves and entry.winfo_exists():
            entry.grid_configure(padx=(moves[0],0))
            self.after(35,self.shake,entry,moves[1:])

    def clear_error(self,card):
        entry,label=getattr(card,'error',(None,None))
        if entry and entry.winfo_exists():
            entry.configure(style='TEntry')
            label.destroy()
            if card.hint:
                card.hint.grid()
        card.error=(None,None)

    def success(self,title,lines=(),count=None):
        """A ticket that bounces in, draws a tick and throws confetti. count=(from, to) rolls the last amount."""
        self.hide_toast()
        self.hide_ticket()
        w,h=min(440,self.winfo_width()-16),250+28*len(lines)
        ticket=self.ticket=tk.Canvas(self,width=w,height=h,bg=CARD,highlightthickness=2,
                                     highlightbackground=THEMES[self.theme]['RING'],cursor='hand2')
        ticket.place(relx=.5,rely=1.5,anchor='center')

        def rise(n=1):
            if ticket.winfo_exists():
                t=n/22-1
                ease=1+t*t*(2.4*t+1.4)                    # goes a little past, then settles
                ticket.place_configure(rely=1.5-ease)
                if n<22:
                    ticket.after(16,rise,n+1)
        rise()
        ticket.create_oval(w/2-52,24,w/2+52,128,fill=THEMES[self.theme]['OK'],outline='')
        ticket.create_text(w/2,160,text=title,font=(FONT,22,'bold'),fill=TEXT)
        ticket.create_line(20,190,w-20,190,dash=(6,5),fill=GREY)
        for x in (0,w):                                   # the two notches of a ticket
            ticket.create_oval(x-14,176,x+14,204,fill=BG,outline='')
        for n,(name,value) in enumerate(lines):
            y=216+n*28
            ticket.create_text(36,y,text=name,anchor='w',font=(FONT,12),fill=GREY)
            last=ticket.create_text(w-36,y,text=value,anchor='e',font=(FONT,13,'bold'),fill=TEXT)
        ticket.create_text(w/2,h-20,text='Click to close',font=(FONT,10),fill=GREY)
        tick=ticket.create_line(w/2-26,78,w/2-26,78,width=10,fill=WHITE,capstyle='round',joinstyle='round')
        start,mid,end=(w/2-26,78),(w/2-8,96),(w/2+28,58)

        def draw(n=1):
            if not ticket.winfo_exists():
                return
            a=min(n/6,1)
            points=[*start,start[0]+(mid[0]-start[0])*a,start[1]+(mid[1]-start[1])*a]
            if n>6:
                b=(n-6)/8
                points+=[mid[0]+(end[0]-mid[0])*b,mid[1]+(end[1]-mid[1])*b]
            ticket.coords(tick,*points)
            if n<14:
                ticket.after(28,draw,n+1)
            else:
                play('Glass')
                confetti()

        def confetti():
            bits=[]
            for _ in range(70):
                x,y=w/2,76
                bit=ticket.create_rectangle(x-3,y-5,x+3,y+5,width=0,
                        fill=random.choice(('#e0b052','#d98e6a','#3b82f6','#22c55e','#ec4899')))
                bits.append((bit,random.uniform(-9,9),random.uniform(-7,5)))

            def fall(n=0):
                if not ticket.winfo_exists():
                    return
                for bit,dx,dy in bits:
                    ticket.move(bit,dx*(1-n/45),dy+n*.45)
                if n<40:
                    ticket.after(25,fall,n+1)
                else:
                    for bit,_,_ in bits:
                        ticket.delete(bit)
            fall()

        def roll(n=0):
            if ticket.winfo_exists():
                a,b=count
                done=1-(1-n/30)**3
                ticket.itemconfigure(last,text=money(a+(b-a)*done))
                if n<30:
                    ticket.after(30,roll,n+1)
        if count:
            roll()
        ticket.after(250,draw)          # tick starts as the ticket lands
        ticket.bind('<Button-1>',lambda event:self.hide_ticket())
        self.after(4500,lambda:ticket.winfo_exists() and ticket.destroy())

    def hide_ticket(self):
        if self.ticket and self.ticket.winfo_exists():
            self.ticket.destroy()
        self.ticket=None

    def notify(self,message,colour):
        # a banner drawn inside the window: no pop-up to steal the mouse or keyboard
        self.hide_toast()
        self.toast=tk.Label(self,text=message,bg=colour,fg=WHITE,font=(FONT,13,'bold'),padx=18,pady=10,
                            wraplength=max(240,self.winfo_width()-60))
        self.toast.place(relx=.5,y=8,anchor='n')     # top, so it covers no content
        self.toast.lift()
        self.toast_id=self.after(3500,self.hide_toast)
        self.update_idletasks()

    def hide_toast(self):
        if self.toast_id:
            self.after_cancel(self.toast_id)
            self.toast_id=None
        if self.toast:
            self.toast.destroy()
            self.toast=None

    def get_account(self,entry):
        number=entry.get().strip()
        account=self.a.get(number)
        if not number:
            return self.fail(entry,'it is empty.')
        if not account:
            return self.fail(entry,f'there is no account {number}. Check the Accounts page.')
        if not account.is_active:
            return self.fail(entry,f'{number} is closed, so it cannot be changed.')
        return account

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            return self.fail(entry,'it is the same account. Choose a different one.')
        return other

    def get_amount(self,entry):
        text=entry.get().strip()
        try:
            value=float(text)
        except ValueError:
            return self.fail(entry,'it is empty.' if not text else f'"{text}" is not a number. Use digits only, no commas.')
        if not 0<=value<float('inf'):
            return self.fail(entry,'it cannot be below zero.')
        return round(value,2)

    # ---------- menu actions ----------
    def add(self):
        name=self.new_name.get().strip()
        accno=self.new_accno.get().strip()
        if not name:
            return self.fail(self.new_name,'it is empty.')
        if not accno.isdecimal():
            return self.fail(self.new_accno,'use digits only.' if accno else 'it is empty.')
        if len(accno)!=10:
            return self.fail(self.new_accno,f'it needs 10 digits, you typed {len(accno)}.')
        if accno in self.a:
            return self.fail(self.new_accno,'this number is already saved.')
        balance=self.get_amount(self.new_balance)
        if balance is None:
            return
        self.a[accno]=Bank(name,balance,accno,True)
        for entry in (self.new_name,self.new_accno,self.new_balance):
            entry.delete(0,'end')
        self.lock_pages()                           # other pages open up now
        self.done('Account added',(('Bank',name),('Account',accno),('Balance',money(balance))))

    def withdraw(self):
        self.transaction(deposit=False)

    def deposit(self):
        self.transaction(deposit=True)

    def transaction(self,deposit):
        account=self.get_account(self.accno)
        if not account:
            return
        amount=self.get_amount(self.amount)
        if amount is None:
            return
        if amount==0:
            return self.fail(self.amount,'it must be more than zero.')
        choice=METHODS[self.method.get()]
        other=None
        if choice=='t':
            other=self.get_other(self.other,account)
            if not other:
                return
        source=other if deposit else account        # where the money leaves
        if source and (not deposit or choice=='t') and amount>source.balance:
            return self.fail(self.amount,f'{source.name} has only {money(source.balance)}, you asked for {money(amount)}.')
        before=account.balance
        if choice=='c':
            self.cash.balance+=amount               # same as bank.py
            account.balance+=amount if deposit else -amount
        elif deposit:
            account.deposit(other,amount,choice)
        else:
            account.withdraw(other,amount,choice)
        self.amount.delete(0,'end')
        self.done('Money deposited' if deposit else 'Money withdrawn',
                  (('Bank',account.name),('Amount',money(amount)),('Method',self.method.get()),
                   ('New balance',money(account.balance))),self.method.get(),count=(before,account.balance))

    def close_account(self):
        account=self.get_account(self.close_accno)
        if not account:
            return
        choice=METHODS[self.close_method.get()]
        other=None
        if choice!='c':
            other=self.get_other(self.close_other,account)
            if not other:
                return
        moved=account.balance
        if choice=='c':
            self.cash.balance+=account.balance
            account.balance=0
        else:
            account.cla(other,choice)
        account.is_active=False
        self.done('Account closed',(('Bank',account.name),('Money moved',money(moved))),self.close_method.get())

if __name__=='__main__':
    App().mainloop()
