import datetime
from Database import load_rows,save_rows
class Bank:
    account={}

    def __init__  (self,name,balance,accno,is_active):
        self.name=name
        self.balance=balance
        self.accno=accno
        self.is_active=is_active

    @classmethod
    def load_all(cls):
        accounts={}
        for accno,name,balance,is_active in load_rows():
            key=0 if accno=='0' else accno      # 0 is the cash account
            accounts[key]=cls(name,balance,key,bool(is_active))
        return accounts

    @staticmethod
    def save_all(accounts,method=''):
        for b in accounts.values():
            b.balance=round(b.balance,2)    # keep money to 2 decimals
        save_rows([(str(key),b.name,b.balance,int(b.is_active)) for key,b in accounts.items()],method)



    @staticmethod
    def is_open_now():
        return 10<=datetime.datetime.now().hour<=17

    def ca(self):
        print('Your account is added successfully.')

        c=input('Do you want to check the bank is open or closed? (y/n)').lower()
        if c=='y':
            if Bank.is_open_now():

                print('The bank is on now.')
            else:

                print('The Bank is closed now.')
    def cla(self,other,choice):


               if choice=='ce':

                           other.balance+=self.balance
                           self.balance=0
                           print('The amount is withdrawn recorded successfully.')


               elif choice=='t':


                           other.balance+=self.balance
                           self.balance=0

                           print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                           print('Thank you for doing transcation.')
               elif choice=='e':
                   pass

               else:
                   print('Please enter a valid option.')
    def withdraw(self,other,amount,choice):


        if choice=='ce':
            if amount<=self.balance:
                    self.balance-=amount
                    print('The amount is withdrawn recorded successfully.')
            else:
                    print('Insufficient balance.')

        elif choice=='t':
                if amount<=self.balance:

                    self.balance-=amount
                    other.balance+=amount
                    print(f'The balance of {amount} is transfered to {other.name} successfully.')
                    print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                    print('Thank you for doing transcation.')
                else:
                    print('Insufficient balance.')
        elif choice=='e':
            pass

        else:
            print('Please enter a valid option.')

    def deposit(self,other,amount,choice):
          if choice=='ce':

            self.balance+=amount
            print('The amount is deposited recorded successfully.')


          elif choice=='t':


                             if amount<=other.balance:
                                 self.balance+=amount
                                 other.balance-=amount
                                 print(f'The balance of {amount} is transfered to {self.name} successfully.')
                                 print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                                 print('Thank you for doing transcation.')
                             else:
                                 print('Insufficient balance.')
          elif choice=='e':
                     pass

          else:
                     print('Please enter a valid option.')



