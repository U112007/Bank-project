
from bank1 import * 


running= True 
c=1
print('*********************')
print('     Welcome to       ')
print('     Bank manger     ')
print('*********************')

print('Choose a option:','1. Add a account','2. Remove the closed account',sep='\n')
print('3. Record the withdrawed amount','4. Record the deposited amount ',sep='\n')
a={}
cash=Bank('cash',0,0,True)
a.update({0:cash})
while True:
    while running :
        
        c=input('Enter your choice (1to 4): ')
        if c.isdigit():
            c=int(c)
            if c>0 and c<5:
                break
            else : 
                print('Please enter the choice in between 1 to 4:')
        else:
            print('Invalid')
        match c:
            case 1:
                count=int(input('Enter the number of accounts you want to add : '))
                for i in range(count):
                
                    name=input('Enter your Bank Name without word bank : ')
                    
                    accno=input('Enter your account number : ')
                    while True:
                        if accno.isdigit() and len(accno)==10:
                            break
                        else:
                            print('Please enter a valid account number of 10 digits.')
                            accno=input('Enter your account number : ')
                        
                    balance=float(input('Enter your initial balance : '))
                    while True:
                        if balance>=0:
                            break
                        else:
                            print('Please enter a valid initial balance.')
                            balance=float(input('Enter your initial balance : '))
                    a.update({accno:Bank(name,balance,accno)})
                    
                    a[-1].ca()
                

            case 2 :
                accno=input('Enter the account no. of the bank which you want to close : ')
                while True:
                    if not a.get(accno):
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank which you want to close : ')
                    else:
                        balance=a[accno].balance
                        while True:
                            accno2=input('Enter the account no. of the bank in which you want to transfer the balance : ')
                            if not a.get(accno2):
                                print('Account not found.')
                            else:
                                a[accno].cla(a[accno2])
                                a.pop(accno)
                                break
                    break
                    


            case 3:
                accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                while True:
                    if not a.get(accno):
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                    else:
                        break
                
                a[i].withdraw()
            case 4 :
                a[i].deposit()
        choice=input('Do you want to continue? (y/n)').lower()
        if choice=='n':
                running=False
        
print('Thank you for using our services.')