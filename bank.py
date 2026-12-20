
from bank1 import * 



c=1
print('*********************')
print('     Welcome to       ')
print('     Bank manger     ')
print('*********************')

print('Choose a option:','1. Add a account','2. Remove the closed account',sep='\n')
print('3. Record the withdrawed amount','4. Record the deposited amount ','5. Exit',sep='\n')
a={}
cash=Bank('cash',0,0,True)
i=0
a.update({0:cash})
while True:
    if i>=1:
       
            
        c=input('Enter your choice (1to 5): ')
        while True:
            if c.isdigit():
                c=int(c)
                if c>0 and c<6:
                    break
                else : 
                    print('Please enter the choice in between 1 to 5 :')
            else:
                print('Invalid')
                c=input('Enter your choice (1to 5): ')

                
    else:
        c=1
        i+=1
    match c:
            case 1:
                count=int(input('Enter the number of accounts you want to add : '))
                while True:
                    if count.isdigit() and count>0:
                        for x in range(count):
                        
                            name=input('Enter your Bank Name without word bank : ')
                            
                            accno=input('Enter your account number : ')
                            while True:
                                if accno.isalnum() and len(accno)==10 and not a.get(accno):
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
                            a.update({accno:Bank(name,balance,accno,True)})
                            
                            a[accno].ca()
                            break
                    else:
                        print("Invalid Input")
                        count=int(input('Enter the number of accounts you want to add : '))
                        

            case 2 :
                accno=input('Enter the account no. of the bank which you want to close : ')
                while True:
                    if not a.get(accno):
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank which you want to close : ')
                    else:
                        balance=a[accno].balance
                        c=input('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit').lower()
                        if c =='c':
                            cash.balance+=balance
                            balance=0
                            a[accno].is_active=False
                        else:

                            accno2=input('Enter the acc. no of the bank in which you have ')
                            a[accno].cla(a[accno2])
                                
                        break
                    
                    


            case 3:
                accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                while True:
                    if not a.get(accno):
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                    else:
                        while True:
                                                
                            balance=a[accno].balance
                            amount=float(input('Enter the amount you want to withdraw: '))
                            if amount>balance:
                                print('insufficient balance')
                            else:
                                break
                        choice=input('how do you take your money? (c : cash/ ce : cheque/ t : transfer/ e : Exit)').lower()
                        if choice=='c':
                                cash.balance+=amount
                                balance=balance-amount
                        else:
                            accno2=input('Write acc no. of a bank where you have to put money :')
                            a[accno].withdraw(a[accno2],amount,choice)
            case 4 :
                accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                while True:
                    if not a.get(accno):
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank in which you want to deposit: ')
                    else:
                    
                        amount=float(input(f'How much amount to with draw from the account of bank{a[accno].name}'))

                        choice=input('how do you take your money? (c : cash/ ce : cheque/ t : transfer/ e : Exit)').lower()
                        if choice=='c':
                            cash.balance+=amount
                            balance=balance-amount
                        else:
                            accno2=input('Write acc no. of a bank where you have to put money :')
                            
                
                
                            a[accno].deposit(a[accno2],amount,choice)
            case 5 :
                pass
                
    c=input('Enter your choice to continue or not (y : yes /n: no) ')
    if c=='n':
        break
    if c=='y':
        print('Choose a option:','1. Add a account','2. Remove the closed account',sep='\n')
        print('3. Record the withdrawed amount','4. Record the deposited amount ',sep='\n')
        

        
print('Thank you for using our services.')
