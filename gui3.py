import tkinter as tk
from tkinter import ttk, messagebox
from bank1 import Bank
from Database import has_user, create_user, check_login

METHODS={'Cash':'c','Cheque':'ce','Transfer':'t'}

NAVY='#14284b'
BLUE='#2563eb'
BG='#f1f5f9'
WHITE='#ffffff'
TEXT='#0f172a'
GREY='#64748b'
FONT='Helvetica'

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Bank Manager')
        self.geometry('960x640')
        self.minsize(860,560)
        self.configure(bg=BG)
        self.setup_style()
        self.screen=None
        self.show_login()

    # ---------- look ----------
    def setup_style(self):
        s=ttk.Style(self)
        s.theme_use('clam')                 # lets colours work on a Mac too
        s.configure('TFrame',background=BG)
        s.configure('Card.TFrame',background=WHITE)
        s.configure('Side.TFrame',background=NAVY)
        s.configure('TLabel',background=BG,foreground=TEXT,font=(FONT,13))
        s.configure('Title.TLabel',font=(FONT,22,'bold'))
        s.configure('Card.TLabel',background=WHITE)
        s.configure('CardTitle.TLabel',background=WHITE,font=(FONT,20,'bold'))
        s.configure('Hint.TLabel',background=WHITE,foreground=GREY,font=(FONT,11))
        s.configure('Brand.TLabel',background=NAVY,foreground=WHITE,font=(FONT,17,'bold'))
        s.configure('TEntry',padding=7)
        s.configure('TCombobox',padding=7)
        s.configure('TButton',padding=(16,9),font=(FONT,12,'bold'),borderwidth=0)
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE)
        s.map('Primary.TButton',background=[('active','#1d4ed8')])
        s.configure('Side.TButton',background=NAVY,foreground=WHITE,anchor='w')
        s.map('Side.TButton',background=[('active','#24406f')])
        s.configure('Current.TButton',background=BLUE,foreground=WHITE,anchor='w')
        s.map('Current.TButton',background=[('active',BLUE)])
        s.map('Side.TButton',background=[('disabled',NAVY),('active','#24406f')],
              foreground=[('disabled','#5b6b8c')])
        s.configure('Treeview',rowheight=30,font=(FONT,12),background=WHITE,fieldbackground=WHITE)
        s.configure('Treeview.Heading',font=(FONT,12,'bold'),padding=7)

    def new_screen(self):
        if self.screen:
            self.screen.destroy()
        self.unbind('<Return>')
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

    # ---------- login ----------
    def show_login(self):
        screen=self.new_screen()
        first=not has_user()
        if first:
            card=self.card(screen,'Create your login','First time only: choose a username and password.')
        else:
            card=self.card(screen,'Bank Manager','Log in to continue.')
        card.place(relx=.5,rely=.5,anchor='center')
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
    
