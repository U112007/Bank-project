import os
import random
import tkinter as tk
from tkinter import ttk, messagebox
from bank1 import Bank
from Database import has_user, create_user, check_login, get_setting, set_setting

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

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Bank Manager')
        self.geometry('960x640')
        self.minsize(860,560)
        self.theme=get_setting('theme','dark')       # dark is the default
        if self.theme not in THEMES:
            self.theme='dark'
        self.after_id=None
        self.mode='intro'
        self.current='Dashboard'
        self.logo=None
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
        return ttk.Button(parent,text='Light theme' if self.theme=='dark' else 'Dark theme',
                          style='Side.TButton',command=self.toggle_theme)

    def toggle_theme(self):
        self.theme='light' if self.theme=='dark' else 'dark'
        set_setting('theme',self.theme)
        self.setup_style()
        if self.mode=='main':
            page=self.current
            self.show_main()
            self.open_page(page)
        else:
            self.show_login()

    # ---------- login ----------
    def show_login(self):
        self.mode='login'
        screen=self.new_screen()
        first=not has_user()
        if first:
            card=self.card(screen,'Create your login','First time only: choose a username and password.')
        else:
            card=self.card(screen,'Bank Manager','Log in to continue.')
        card.place(relx=.5,rely=.5,anchor='center')
        self.theme_button(screen).place(relx=1,x=-16,y=16,anchor='ne')
        self.username=self.field(card,1,'Username')
        self.password=self.field(card,2,'Password',show='•')
        if first:
            self.confirm=self.field(card,3,'Confirm password',show='•')
        action=self.register if first else self.login
        self.button(card,20,'Create login' if first else 'Log in',action,sticky='ew')
        self.bind('<Return>',lambda event:action())
        self.username.focus_set()

    def register(self):
        username=self.username.get().strip()
        password=self.password.get()
        if not username:
            return self.error('Please enter a username.')
        if len(password)<6:
            return self.error('The password needs at least 6 characters.')
        if password!=self.confirm.get():
            return self.error('The passwords do not match.')
        create_user(username,password)
        self.show_main()

    def login(self):
        if check_login(self.username.get().strip(),self.password.get()):
            return self.show_main()
        self.password.delete(0,'end')
        self.error('Wrong username or password.')

    # ---------- main window ----------
    def show_main(self):
        self.mode='main'
        self.a=Bank.load_all()                      # same data as bank.py
        self.cash=self.a.setdefault(0,Bank('cash',0,0,True))
        screen=self.new_screen()

        side=ttk.Frame(screen,style='Side.TFrame',padding=14,width=220)
        side.pack(side='left',fill='y')
        ttk.Label(side,text='Bank Manager',style='Brand.TLabel').pack(anchor='w',pady=(6,24),padx=6)

        right=ttk.Frame(screen,padding=28)
        right.pack(side='left',fill='both',expand=True)
        open_now=Bank.is_open_now()
        ttk.Label(right,text='● The bank is open now' if open_now else '● The bank is closed now',
                  foreground='#15803d' if open_now else '#b91c1c').pack(anchor='e')
        self.body=ttk.Frame(right)
        self.body.pack(fill='both',expand=True)

        self.pages={}
        self.buttons={}
        for name,build in (('Dashboard',self.page_dashboard),('Add account',self.page_add),('Accounts',self.page_accounts),
                           ('Withdraw / Deposit',self.page_money),('Close account',self.page_close)):
            self.pages[name]=build()
            self.buttons[name]=ttk.Button(side,text=name,style='Side.TButton',width=20,
                                          command=lambda n=name:self.open_page(n))
            self.buttons[name].pack(fill='x',pady=3)
        ttk.Button(side,text='Log out',style='Side.TButton',command=self.show_login).pack(side='bottom',fill='x')
        self.theme_button(side).pack(side='bottom',fill='x',pady=(0,6))

        self.refresh()
        self.lock_pages()
        self.open_page('Dashboard' if self.has_account() else 'Add account')

    def has_account(self):
        return any(key!=0 for key in self.a)        # key 0 is the cash account

    def lock_pages(self):
        state=['!disabled'] if self.has_account() else ['disabled']
        for name,button in self.buttons.items():
            if name!='Add account':
                button.state(state)

    def open_page(self,name):
        if name!='Add account' and not self.has_account():
            name='Add account'                      # add an account first
        self.current=name
        for other,page in self.pages.items():
            page.pack_forget()
            self.buttons[other].configure(style='Side.TButton')
        self.pages[name].pack(fill='both',expand=True)
        self.buttons[name].configure(style='Current.TButton')
        self.unbind('<Return>')
        if name=='Add account':
            self.bind('<Return>',lambda event:self.add())
            self.new_name.focus_set()

    def form_page(self,title,hint):
        page=ttk.Frame(self.body)
        card=self.card(page,title,hint)
        card.pack(anchor='n',pady=20)
        return page,card

    def page_dashboard(self):
        page=ttk.Frame(self.body)
        ttk.Label(page,text='Dashboard',style='Title.TLabel').grid(row=0,column=0,columnspan=3,sticky='w',pady=(0,16))
        self.stats={}
        for col,title in enumerate(('Open accounts','Total balance','Closed accounts')):
            card=ttk.Frame(page,style='Card.TFrame',padding=18)
            card.grid(row=1,column=col,sticky='nsew',padx=(0,12))
            ttk.Label(card,text=title,style='Hint.TLabel').pack(anchor='w')
            self.stats[title]=ttk.Label(card,style='CardTitle.TLabel')
            self.stats[title].pack(anchor='w',pady=(6,0))
            page.columnconfigure(col,weight=1,uniform='stats')
        ttk.Label(page,text='Quick actions').grid(row=2,column=0,columnspan=3,sticky='w',pady=(28,8))
        for col,name in enumerate(('Add account','Withdraw / Deposit','Accounts')):
            ttk.Button(page,text=name,style='Primary.TButton',
                       command=lambda n=name:self.open_page(n)).grid(row=3,column=col,sticky='ew',padx=(0,12))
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
        cols=('accno','name','balance','status')
        self.table=ttk.Treeview(page,columns=cols,show='headings')
        for col,title,width in zip(cols,('Account number','Bank name','Balance','Status'),(180,170,130,90)):
            self.table.heading(col,text=title,anchor='w')
            self.table.column(col,width=width,anchor='w')
        self.table.tag_configure('closed',foreground=GREY)
        self.table.pack(fill='both',expand=True)
        self.table.bind('<<TreeviewSelect>>',self.pick)
        ttk.Label(page,text='Click an account to fill in its number on the other pages.',
                  foreground=GREY).pack(anchor='w',pady=(8,0))
        return page

    def page_money(self):
        page,card=self.form_page('Withdraw / Deposit','Move money in or out of an account.')
        self.accno=self.field(card,1,'Account number')
        self.amount=self.field(card,2,'Amount')
        self.method=self.choice(card,3,'Method')
        self.other=self.field(card,4,'Other account (transfer only)')
        row=ttk.Frame(card,style='Card.TFrame')
        row.grid(row=20,column=0,sticky='w')
        self.button(row,0,'Withdraw',self.withdraw)
        ttk.Label(row,text='  ',style='Card.TLabel').grid(row=0,column=1)
        self.button(row,0,'Deposit',self.deposit,column=2)
        return page

    def page_close(self):
        page,card=self.form_page('Close account','The balance is moved out before closing.')
        self.close_accno=self.field(card,1,'Account number')
        self.close_method=self.choice(card,2,'Take money by')
        self.close_other=self.field(card,3,'Other account (cheque or transfer)')
        self.button(card,20,'Close account',self.close_account,sticky='ew')
        return page

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        count,money=0,0
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                tags=() if b.is_active else ('closed',)
                self.table.insert('','end',iid=key,values=(key,b.name,f'{b.balance:.2f}',state),tags=tags)
                if b.is_active:
                    count+=1
                    money+=b.balance
        self.stats['Open accounts'].configure(text=str(count))
        self.stats['Total balance'].configure(text=f'{money:.2f}')
        closed=sum(1 for key,b in self.a.items() if key!=0 and not b.is_active)
        self.stats['Closed accounts'].configure(text=str(closed))
        self.total.configure(text=f'Open accounts: {count}     Total balance: {money:.2f}')

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,message):
        Bank.save_all(self.a)
        self.refresh()
        messagebox.showinfo('Done',message)

    def error(self,message):
        messagebox.showerror('Error',message)

    def get_account(self,entry):
        account=self.a.get(entry.get().strip())
        if account and account.is_active:
            return account
        self.error('Account not found.')

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            self.error('You cannot use the same account.')
            return None
        return other

    def get_amount(self,e(page,text='Click an account to fill in its number on the other pages.',
                  foreground=GREY).pack(anchor='w',pady=(8,0))
        return page

    def page_money(self):
        page,card=self.form_page('Withdraw / Deposit','Move money in or out of an account.')
        self.accno=self.field(card,1,'Account number')
        self.amount=self.field(card,2,'Amount')
        self.method=self.choice(card,3,'Method')
        self.other=self.field(card,4,'Other account (transfer only)')
        row=ttk.Frame(card,style='Card.TFrame')
        row.grid(row=20,column=0,sticky='w')
        self.button(row,0,'Withdraw',self.withdraw)
        ttk.Label(row,text='  ',style='Card.TLabel').grid(row=0,column=1)
        self.button(row,0,'Deposit',self.deposit,column=2)
        return page

    def page_close(self):
        page,card=self.form_page('Close account','The balance is moved out before closing.')
        self.close_accno=self.field(card,1,'Account number')
        self.close_method=self.choice(card,2,'Take money by')
        self.close_other=self.field(card,3,'Other account (cheque or transfer)')
        self.button(card,20,'Close account',self.close_account,sticky='ew')
        return page

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        count,money=0,0
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                tags=() if b.is_active else ('closed',)
                self.table.insert('','end',iid=key,values=(key,b.name,f'{b.balance:.2f}',state),tags=tags)
                if b.is_active:
                    count+=1
                    money+=b.balance
        self.stats['Open accounts'].configure(text=str(count))
        self.stats['Total balance'].configure(text=f'{money:.2f}')
        closed=sum(1 for key,b in self.a.items() if key!=0 and not b.is_active)
        self.stats['Closed accounts'].configure(text=str(closed))
        self.total.configure(text=f'Open accounts: {count}     Total balance: {money:.2f}')

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,message):
        Bank.save_all(self.a)
        self.refresh()
        messagebox.showinfo('Done',message)

    def error(self,message):
        messagebox.showerror('Error',message)

    def get_account(self,entry):
        account=self.a.get(entry.get().strip())
        if account and account.is_active:
            return account
        self.error('Account not found.')

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            self.error('You cannot use the same account.')
            return None
        return other

    def get_amount(self,entry):
        try:
            value=float(entry.get())
            if 0<=value<float('inf'):
                return round(value,2)
        except ValueError:
            pass
        self.error('Please enter a valid amount.')

    # ---------- menu actions ----------
    def add(self):
        name=self.new_name.get().strip()
        accno=self.new_accno.get().strip()
        if not name:
            return self.error('Please enter the bank name.')
        if not (accno.isdecimal() and len(accno)==10 and accno not in self.a):
            return self.error('Please enter a new account number of 10 digits.')
        balance=self.get_amount(self.new_balance)
        if balance is None:
            return
        self.a[accno]=Bank(name,balance,accno,True)
        for entry in (self.new_name,self.new_accno,self.new_balance):
            entry.delete(0,'end')
        self.lock_pages()                           # other pages open up now
        self.done('Your account is added successfully.')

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
        choice=METHODS[self.method.get()]
        other=None
        if choice=='t':
            other=self.get_other(self.other,account)
            if not other:
                return
        source=other if deposit else account        # where the money leaves
        if source and (not deposit or choice=='t') and amount>source.balance:
            return self.error('Insufficient balance.')
        if choice=='c':
            self.cash.balance+=amount               # same as bank.py
            account.balance+=amount if deposit else -amount
        elif deposit:
            account.deposit(other,amount,choice)
        else:
            account.withdraw(other,amount,choice)
        self.amount.delete(0,'end')
        self.done('Deposit recorded.' if deposit else 'Withdrawal recorded.')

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
        if not messagebox.askyesno('Close account',f'Close the account in {account.name}?'):
            return
        if choice=='c':
            self.cash.balance+=account.balance
            account.balance=0
        else:
            account.cla(other,choice)
        account.is_active=False
        self.done('Account closed.')

if __name__=='__main__':
    App().mainloop()
(page,text='Click an account to fill in its number on the other pages.',
                  foreground=GREY).pack(anchor='w',pady=(8,0))
        return page

    def page_money(self):
        page,card=self.form_page('Withdraw / Deposit','Move money in or out of an account.')
        self.accno=self.field(card,1,'Account number')
        self.amount=self.field(card,2,'Amount')
        self.method=self.choice(card,3,'Method')
        self.other=self.field(card,4,'Other account (transfer only)')
        row=ttk.Frame(card,style='Card.TFrame')
        row.grid(row=20,column=0,sticky='w')
        self.button(row,0,'Withdraw',self.withdraw)
        ttk.Label(row,text='  ',style='Card.TLabel').grid(row=0,column=1)
        self.button(row,0,'Deposit',self.deposit,column=2)
        return page

    def page_close(self):
        page,card=self.form_page('Close account','The balance is moved out before closing.')
        self.close_accno=self.field(card,1,'Account number')
        self.close_method=self.choice(card,2,'Take money by')
        self.close_other=self.field(card,3,'Other account (cheque or transfer)')
        self.button(card,20,'Close account',self.close_account,sticky='ew')
        return page

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        count,money=0,0
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                tags=() if b.is_active else ('closed',)
                self.table.insert('','end',iid=key,values=(key,b.name,f'{b.balance:.2f}',state),tags=tags)
                if b.is_active:
                    count+=1
                    money+=b.balance
        self.stats['Open accounts'].configure(text=str(count))
        self.stats['Total balance'].configure(text=f'{money:.2f}')
        closed=sum(1 for key,b in self.a.items() if key!=0 and not b.is_active)
        self.stats['Closed accounts'].configure(text=str(closed))
        self.total.configure(text=f'Open accounts: {count}     Total balance: {money:.2f}')

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,message):
        Bank.save_all(self.a)
        self.refresh()
        messagebox.showinfo('Done',message)

    def error(self,message):
        messagebox.showerror('Error',message)

    def get_account(self,entry):
        account=self.a.get(entry.get().strip())
        if account and account.is_active:
            return account
        self.error('Account not found.')

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            self.error('You cannot use the same account.')
            return None
        return other

    def get_amount(self,entry):
        try:
            value=float(entry.get())
            if 0<=value<float('inf'):
                return round(value,2)
        except ValueError:
            pass
        self.error('Please enter a valid amount.')

    # ---------- menu actions ----------
    def add(self):
        name=self.new_name.get().strip()
        accno=self.new_accno.get().strip()
        if not name:
            return self.error('Please enter the bank name.')
        if not (accno.isdecimal() and len(accno)==10 and accno not in self.a):
            return self.error('Please enter a new account number of 10 digits.')
        balance=self.get_amount(self.new_balance)
        if balance is None:
            return
        self.a[accno]=Bank(name,balance,accno,True)
        for entry in (self.new_name,self.new_accno,self.new_balance):
            entry.delete(0,'end')
        self.lock_pages()                           # other pages open up now
        self.done('Your account is added successfully.')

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
        choice=METHODS[self.method.get()]
        other=None
        if choice=='t':
            other=self.get_other(self.other,account)
            if not other:
                return
        source=other if deposit else account        # where the money leaves
        if source and (not deposit or choice=='t') and amount>source.balance:
            return self.error('Insufficient balance.')
        if choice=='c':
            self.cash.balance+=amount               # same as bank.py
            account.balance+=amount if deposit else -amount
        elif deposit:
            account.deposit(other,amount,choice)
        else:
            account.withdraw(other,amount,choice)
        self.amount.delete(0,'end')
        self.done('Deposit recorded.' if deposit else 'Withdrawal recorded.')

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
        if not messagebox.askyesno('Close account',f'Close the account in {account.name}?'):
            return
        if choice=='c':
            self.cash.balance+=account.balance
            account.balance=0
        else:
            account.cla(other,choice)
        account.is_active=False
        self.done('Account closed.')

if __name__=='__main__':
    App().mainloop()
el(row,text='  ',style='Card.TLabel').grid(row=0,column=1)
        self.button(row,0,'Deposit',self.deposit,column=2)
        return page

    def page_close(self):
        page,card=self.form_page('Close account','The balance is moved out before closing.')
        self.close_accno=self.field(card,1,'Account number')
        self.close_method=self.choice(card,2,'Take money by')
        self.close_other=self.field(card,3,'Other account (cheque or transfer)')
        self.button(card,20,'Close account',self.close_account,sticky='ew')
        return page

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        count,money=0,0
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                tags=() if b.is_active else ('closed',)
                self.table.insert('','end',iid=key,values=(key,b.name,f'{b.balance:.2f}',state),tags=tags)
                if b.is_active:
                    count+=1
                    money+=b.balance
        self.stats['Open accounts'].configure(text=str(count))
        self.stats['Total balance'].configure(text=f'{money:.2f}')
        closed=sum(1 for key,b in self.a.items() if key!=0 and not b.is_active)
        self.stats['Closed accounts'].configure(text=str(closed))
        self.total.configure(text=f'Open accounts: {count}     Total balance: {money:.2f}')

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,message):
        Bank.save_all(self.a)
        self.refresh()
        messagebox.showinfo('Done',message)

    def error(self,message):
        messagebox.showerror('Error',message)

    def get_account(self,entry):
        account=self.a.get(entry.get().strip())
        if account and account.is_active:
            return account
        self.error('Account not found.')

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            self.error('You cannot use the same account.')
            return None
        return other

    def get_amount(self,entry):
        try:
            value=float(entry.get())
            if 0<=value<float('inf'):
                return round(value,2)
        except ValueError:
            pass
        self.error('Please enter a valid amount.')

    # ---------- menu actions ----------
    def add(self):
        name=self.new_name.get().strip()
        accno=self.new_accno.get().strip()
        if not name:
            return self.error('Please enter the bank name.')
        if not (accno.isdecimal() and len(accno)==10 and accno not in self.a):
            return self.error('Please enter a new account number of 10 digits.')
        balance=self.get_amount(self.new_balance)
        if balance is None:
            return
        self.a[accno]=Bank(name,balance,accno,True)
        for entry in (self.new_name,self.new_accno,self.new_balance):
            entry.delete(0,'end')
        self.done('Your account is added successfully.')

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
        choice=METHODS[self.method.get()]
        other=None
        if choice=='t':
            other=self.get_other(self.other,account)
            if not other:
                return
        source=other if deposit else account        # where the money leaves
        if source and (not deposit or choice=='t') and amount>source.balance:
            return self.error('Insufficient balance.')
        if choice=='c':
            self.cash.balance+=amount               # same as bank.py
            account.balance+=amount if deposit else -amount
        elif deposit:
            account.deposit(other,amount,choice)
        else:
            account.withdraw(other,amount,choice)
        self.amount.delete(0,'end')
        self.done('Deposit recorded.' if deposit else 'Withdrawal recorded.')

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
        if not messagebox.askyesno('Close account',f'Close the account in {account.name}?'):
            return
        if choice=='c':
            self.cash.balance+=account.balance
            account.balance=0
        else:
            account.cla(other,choice)
        account.is_active=False
        self.done('Account closed.')

if __name__=='__main__':
    App().mainloop()
ure(text=f'Open accounts: {count}     Total balance: {money:.2f}')

    def pick(self,event):
        selected=self.table.selection()
        if selected:
            for entry in (self.accno,self.close_accno):
                entry.delete(0,'end')
                entry.insert(0,selected[0])

    def done(self,message):
        Bank.save_all(self.a)
        self.refresh()
        messagebox.showinfo('Done',message)

    def error(self,message):
        messagebox.showerror('Error',message)

    def get_account(self,entry):
        account=self.a.get(entry.get().strip())
        if account and account.is_active:
            return account
        self.error('Account not found.')

    def get_other(self,entry,account):
        other=self.get_account(entry)
        if other is account:
            self.error('You cannot use the same account.')
            return None
        return other

    def get_amount(self,entry):
        try:
            value=float(entry.get())
            if 0<=value<float('inf'):
                return round(value,2)
        except ValueError:
            pass
        self.error('Please enter a valid amount.')

    # ---------- menu actions ----------
    def add(self):
        name=self.new_name.get().strip()
        accno=self.new_accno.get().strip()
        if not name:
            return self.error('Please enter the bank name.')
        if not (accno.isdecimal() and len(accno)==10 and accno not in self.a):
            return self.error('Please enter a new account number of 10 digits.')
        balance=self.get_amount(self.new_balance)
        if balance is None:
            return
        self.a[accno]=Bank(name,balance,accno,True)
        for entry in (self.new_name,self.new_accno,self.new_balance):
            entry.delete(0,'end')
        self.done('Your account is added successfully.')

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
        choice=METHODS[self.method.get()]
        other=None
        if choice=='t':
            other=self.get_other(self.other,account)
            if not other:
                return
        source=other if deposit else account        # where the money leaves
        if source and (not deposit or choice=='t') and amount>source.balance:
            return self.error('Insufficient balance.')
        if choice=='c':
            self.cash.balance+=amount               # same as bank.py
            account.balance+=amount if deposit else -amount
        elif deposit:
            account.deposit(other,amount,choice)
        else:
            account.withdraw(other,amount,choice)
        self.amount.delete(0,'end')
        self.done('Deposit recorded.' if deposit else 'Withdrawal recorded.')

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
        if not messagebox.askyesno('Close account',f'Close the account in {account.name}?'):
            return
        if choice=='c':
            self.cash.balance+=account.balance
            account.balance=0
        else:
            account.cla(other,choice)
        account.is_active=False
        self.done('Account closed.')

if __name__=='__main__':
    App().mainloop()
    
