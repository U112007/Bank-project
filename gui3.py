import tkinter as tk
from tkinter import ttk, messagebox
from bank1 import Bank

METHODS={'Cash':'c','Cheque':'ce','Transfer':'t'}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Bank Manager')
        self.geometry('800x600')

        self.a=Bank.load_all()                      # same data as bank.py
        self.cash=self.a.setdefault(0,Bank('cash',0,0,True))

        status='open' if Bank.is_open_now() else 'closed'
        ttk.Label(self,text=f'The bank is {status} now.').pack(pady=5)

        cols=('accno','name','balance','status')
        self.table=ttk.Treeview(self,columns=cols,show='headings',height=10)
        for col,title in zip(cols,('Account number','Bank name','Balance','Status')):
            self.table.heading(col,text=title)
            self.table.column(col,width=180)
        self.table.pack(fill='both',expand=True,padx=10)
        self.table.bind('<<TreeviewSelect>>',self.pick)

        tabs=ttk.Notebook(self)
        tabs.pack(fill='x',padx=10,pady=10)

        f=self.tab(tabs,'Add account')
        self.new_name=self.field(f,0,'Bank name (without word bank)')
        self.new_accno=self.field(f,1,'Account number (10 digits)')
        self.new_balance=self.field(f,2,'Initial balance')
        ttk.Button(f,text='Add',command=self.add).grid(row=3,column=1,sticky='w',pady=5)

        f=self.tab(tabs,'Withdraw / Deposit')
        self.accno=self.field(f,0,'Account number')
        self.amount=self.field(f,1,'Amount')
        self.method=self.choice(f,2,'Method')
        self.other=self.field(f,3,'Other account (transfer only)')
        ttk.Button(f,text='Withdraw',command=self.withdraw).grid(row=4,column=0,pady=5)
        ttk.Button(f,text='Deposit',command=self.deposit).grid(row=4,column=1,sticky='w')

        f=self.tab(tabs,'Close account')
        self.close_accno=self.field(f,0,'Account number')
        self.close_method=self.choice(f,1,'Take money by')
        self.close_other=self.field(f,2,'Other account (cheque or transfer)')
        ttk.Button(f,text='Close account',command=self.close_account).grid(row=3,column=1,sticky='w',pady=5)

        self.refresh()

    # ---------- layout helpers ----------
    def tab(self,tabs,title):
        frame=ttk.Frame(tabs,padding=10)
        tabs.add(frame,text=title)
        return frame

    def field(self,frame,row,text):
        ttk.Label(frame,text=text).grid(row=row,column=0,sticky='w',padx=5,pady=2)
        entry=ttk.Entry(frame,width=30)
        entry.grid(row=row,column=1,sticky='w')
        return entry

    def choice(self,frame,row,text):
        ttk.Label(frame,text=text).grid(row=row,column=0,sticky='w',padx=5,pady=2)
        box=ttk.Combobox(frame,values=list(METHODS),state='readonly',width=28)
        box.current(0)
        box.grid(row=row,column=1,sticky='w')
        return box

    # ---------- data helpers ----------
    def refresh(self):
        self.table.delete(*self.table.get_children())
        for key,b in self.a.items():
            if key!=0:
                state='Open' if b.is_active else 'Closed'
                self.table.insert('','end',iid=key,values=(key,b.name,f'{b.balance:.2f}',state))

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
