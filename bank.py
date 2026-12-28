import sys
from bank1 import *

if '--text' not in sys.argv:     # the window opens by default; --text gives the menu
    try:
        from gui3 import App
        window=App()
    except Exception as error:   # no tkinter installed, or no screen
        print('The window cannot open here (',error,'). Using the text menu instead.')
    else:
        window.mainloop()
        sys.exit()

from getpass import getpass                      # hides the password while typing
from Database import has_user,create_user,check_login
import security
from terms import TERMS

def login():
    if not has_user():
        print('Create your login (first time only).')
        for title,text in TERMS.items():
            print(f'\n===== {title} =====\n{text}')
        if input('\nDo you accept the Terms and the Privacy Policy? (y/n) : ').strip().lower()!='y':
            sys.exit('You must accept them to use this app.')
        username=input('Username : ').strip()
        while not username:
            username=input('Username : ').strip()
        age=security.age_from(input('Date of birth (DD-MM-YYYY) : ').strip())
        while age is None:
            age=security.age_from(input('Type a real date, like 25-03-2000 : ').strip())
        if age<security.MIN_AGE:
            sys.exit(f'You must be {security.MIN_AGE} or older to use this app.')
        while True:
            password=getpass('Password (6+, with upper, lower case and a symbol) : ')
            if not security.password_ok(password):
                print('The password does not meet the rules.')
            elif password!=getpass('Confirm password : '):
                print('The passwords do not match.')
            else:
                create_user(username,password)
                return
    while True:
        username=input('Username : ').strip()
        wait=security.seconds_locked(username)
        if wait:
            sys.exit(f'Too many wrong attempts. Try again in {wait} seconds.')
        if check_login(username,getpass('Password : ')):
            security.clear_attempts(username)
            return
        print('Wrong username or password.')
        if not security.wrong_attempt(username):
            sys.exit('Too many wrong attempts. Wait 2 minutes.')

login()



c=1
print('*********************')
print('     Welcome to       ')
print('     Bank manager     ')
print('*********************')

print('Choose a option:','1. Add a account','2. Remove the closed account',sep='\n')
print('3. Record the withdrawn amount','4. Record the deposited amount ','5. Exit',sep='\n')
a=Bank.load_all()
cash=a.setdefault(0,Bank('cash',0,0,True))
i=0 if len(a)==1 else 1      # ask to add accounts first only when none are saved

def get_amount(msg):
    while True:
        try:
            value=float(input(msg))
            if 0<=value<float('inf'):
                return round(value,2)
        except ValueError:
            pass
        print('Please enter a valid amount.')

def get_other(msg,own):
    while True:
        no=input(msg)
        if no=='':
            return None
        if no==own:
            print('You cannot use the same account.')
        elif not a.get(no) or not a[no].is_active:
            print('Account not found.')
        else:
            return a[no]

def get_choice(msg):
    while True:
        choice=input(msg).lower()
        if choice in ('c','ce','t','e'):
            return choice
        print('Please enter a valid option.')
while True:
    if i>=1:


        c=input('Enter your choice (1 to 5): ')
        while True:
            if c.isdecimal():
                c=int(c)
                if c>0 and c<6:
                    break
                else :
                    print('Please enter the choice in between 1 to 5 :')
                    c=input('Enter your choice (1 to 5): ')
            else:
                print('Invalid')
                c=input('Enter your choice (1 to 5): ')


    else:
        c=1
        i+=1
    match c:
            case 1:
                count=input('Enter the number of accounts you want to add : ')
                while True:
                    if count.isdecimal() and int(count)>0:
                        for x in range(int(count)):

                            name=input('Enter your Bank Name without word bank : ')

                            accno=input('Enter your account number : ')
                            while True:
                                if accno.isdecimal() and len(accno)==10 and not a.get(accno):
                                    break
                                else:
                                    print('Please enter a valid account number of 10 digits.')
                                    accno=input('Enter your account number : ')

                            balance=get_amount('Enter your initial balance : ')
                            a.update({accno:Bank(name,balance,accno,True)})
                            Bank.save_all(a)

                            a[accno].ca()
                        break
                    else:
                        print("Invalid Input")
                        count=input('Enter the number of accounts you want to add : ')


            case 2 :
                accno=input('Enter the account no. of the bank which you want to close : ')
                while True:
                    if accno=='':
                        break
                    if not a.get(accno) or not a[accno].is_active:
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank which you want to close : ')
                    else:
                        balance=a[accno].balance
                        c=get_choice('how do you take your money? (c : cash/ce : cheque/t : transfer/e : Exit)')
                        if c =='c':
                            cash.balance+=balance
                            a[accno].balance=0
                            a[accno].is_active=False
                        elif c!='e':

                            other=get_other('Enter the acc. no of the bank in which you have (Enter to cancel): ',accno)
                            if other:
                                a[accno].cla(other,c)
                                a[accno].is_active=False

                        break




            case 3:
                accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                while True:
                    if accno=='':
                        break
                    if not a.get(accno) or not a[accno].is_active:
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank in which you want to withdraw : ')
                    else:
                        if a[accno].balance<=0:
                            print('insufficient balance')
                            break
                        while True:

                            balance=a[accno].balance
                            amount=get_amount('Enter the amount you want to withdraw: ')
                            if amount>balance:
                                print('insufficient balance')
                            else:
                                break
                        choice=get_choice('how do you take your money? (c : cash/ ce : cheque/ t : transfer/ e : Exit)')
                        if choice=='c':
                                cash.balance+=amount
                                a[accno].balance-=amount
                        elif choice=='ce':
                            a[accno].withdraw(None,amount,choice)
                        elif choice=='t':
                            other=get_other('Write acc no. of a bank where you have to put money (Enter to cancel):',accno)
                            if other:
                                a[accno].withdraw(other,amount,choice)
                        break
            case 4 :
                accno=input('Enter the account no. of the bank in which you want to deposit: ')
                while True:
                    if accno=='':
                        break
                    if not a.get(accno) or not a[accno].is_active:
                        print('Account not found.')
                        accno=input('Enter the account no. of the bank in which you want to deposit: ')
                    else:

                        amount=get_amount(f'How much amount to deposit in the account of bank {a[accno].name}: ')

                        choice=get_choice('how do you give your money? (c : cash/ ce : cheque/ t : transfer/ e : Exit)')
                        if choice=='c':
                            cash.balance+=amount
                            a[accno].balance+=amount
                        elif choice=='ce':
                            a[accno].deposit(None,amount,choice)
                        elif choice=='t':
                            other=get_other('Write acc no. of a bank from where the money comes (Enter to cancel):',accno)
                            if other:


                                a[accno].deposit(other,amount,choice)
                        break
            case 5 :
                break

    Bank.save_all(a)
    c=input('Enter your choice to continue or not (y : yes /n: no) ').lower()
    while c not in ('y','n'):
        c=input('Please enter y or n : ').lower()
    if c=='n':
        break
    if c=='y':
        print('Choose a option:','1. Add a account','2. Remove the closed account',sep='\n')
        print('3. Record the withdrawn amount','4. Record the deposited amount ','5. Exit',sep='\n')



print('Thank you for using our services.')
