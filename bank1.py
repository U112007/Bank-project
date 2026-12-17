import datetime
from bank import cash
class Bank:
    account={}
    
    def __init__  (self,name,balance,accno,is_active):
        self.name=name
        self.balance=balance
        self.accno=accno
        self.is_active=is_active
        
    
    
    def ca(self):
        print('Your account is added successfully.')

        c=input('Do you want to check the bank is open or closed? (y/n)').lower()
        if c=='y':
            if 10<=datetime.datetime.now().hour<=17:
            
                print('The bank is on now.')
            else:
                
                print('The Bank is closed now.')
    def cla(self,other=cash):
        if self.self.balance>=0:
            other.balance+=self.balance
            self.balance=0
            self.is_active=False
            print('The account is closed successfully.')
    def withdraw(self,other):
        amount=float(input('Enter the amount you want to withdraw: '))
        choice=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)').lower()
        while True:
            if choice=='c':
                if amount<=self.balance:
                    self.balance-=amount
                    print('The amount is withdrawn recorded successfully.')
                else:
                    print('Insufficient balance.')
                break
            elif choice=='ce':
                if amount<=self.balance:
                    self.balance-=amount
                    print('The amount is withdrawn recorded successfully.')
                else:
                    print('Insufficient balance.')
                break
            elif choice=='t':
                if amount<=self.balance:    

                    n=input('Enter the name of the bank in which you want to transfer the money : ')
                    while True:
                        if not Bank.account.get(n):
                            print('Account not found.')
                            n=input('Enter the name of the bank in which you want to transfer the money : ')
                        
                            
                            if n == self.name:
                                print('You cannot transfer money to your own account.')
                                n=input('Enter the name of the bank in which you want to transfer the money : ')
                            else:

                                other=Bank.account.get(n) 
                                self.balance-=amount
                                other.balance+=amount
                                print(f'The balance id{amount} is transfered to {n} successfully.')
                                print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                                print('Thank you for doing transcation.') 
            elif choice=='e':
                break            
               
            else:
                print('Please enter a valid option.')
                choice=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)').lower()
        
    def deposit(self):
        pass