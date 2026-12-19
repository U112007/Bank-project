import datetime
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
    def cla(self,other,choice):
       
                   
               if choice=='ce':
                   
                           other.balance+=self.balance
                           self.balance=0
                           print('The amount is withdrawn recorded successfully.')
                   
                           
               elif choice=='t':
                          
       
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
                                       other.balance+=self.balance
                                       self.balance=0
                                       
                                       print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                                       print('Thank you for doing transcation.') 
               elif choice=='e':
                   pass            
                      
               else:
                   print('Please enter a valid option.')
                   choice=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)').lower()
    def withdraw(self,other,amount,choice):
        
            
        if choice=='ce':
            if amount<=self.balance:
                    self.balance-=amount
                    print('The amount is withdrawn recorded successfully.')
            else:
                    print('Insufficient balance.')
                    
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
            pass            
               
        else:
            print('Please enter a valid option.')
            choice=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)').lower()
        
    def deposit(self,amount,choice):
          if choice=='ce':
                     
            self.balance+=amount
            print('The amount is deposited recorded successfully.')
                   
                             
          elif choice=='t':
                       
         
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
                                         self.balance+=amount
                                         other.balance-=amount
                                         print(f'The balance id{amount} is transfered to {n} successfully.')
                                         print(f'Balances : \n {self.name} : {self.balance}\n{other.name} : {other.balance}')
                                         print('Thank you for doing transcation.') 
          elif choice=='e':
                     pass            
                        
          else:
                     print('Please enter a valid option.')
                     choice=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)').lower()
                 
         
        

