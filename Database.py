import csv
import datetime
import hashlib
import hmac
import os
import sqlite3

DB_FILE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bank.db')

data_file=DB_FILE              # accounts of the person who is logged in

def use_user(username):
    # the first login keeps bank.db; everyone who signs up later gets a separate file
    global data_file
    con=users_table()
    first=con.execute('SELECT username FROM users ORDER BY rowid').fetchone()
    con.close()
    if first and first[0]==username:
        data_file=DB_FILE
    else:
        code=hashlib.sha256(username.encode()).hexdigest()[:12]
        data_file=os.path.join(os.path.dirname(DB_FILE),f'bank_{code}.db')

def connect(path=None):
    con=sqlite3.connect(path or data_file)
    con.execute('''CREATE TABLE IF NOT EXISTS accounts(
                       accno TEXT PRIMARY KEY,
                       name TEXT NOT NULL,
                       balance REAL NOT NULL,
                       is_active INTEGER NOT NULL)''')
    con.execute('''CREATE TABLE IF NOT EXISTS transactions(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       time TEXT NOT NULL,
                       accno TEXT NOT NULL,
                       name TEXT NOT NULL,
                       kind TEXT NOT NULL,
                       method TEXT NOT NULL,
                       amount REAL NOT NULL,
                       balance REAL NOT NULL)''')
    return con

def load_rows():
    con=connect()
    rows=con.execute('SELECT accno,name,balance,is_active FROM accounts').fetchall()
    con.close()
    return rows

def save_rows(rows,method=''):
    con=connect()
    with con:    # accounts and history are saved together, or not at all
        old={r[0]:(r[1],r[2]) for r in con.execute('SELECT accno,balance,is_active FROM accounts')}
        now=datetime.datetime.now().strftime('%d-%m-%Y %H:%M')
        for accno,name,balance,is_active in rows:
            if accno=='0':                  # the cash account is not listed
                continue
            before,was_active=old.get(accno,(0,None))
            change=round(balance-before,2)
            if was_active is None:
                kind='Opened'
            elif was_active and not is_active:
                kind='Closed'
            elif change:
                kind='Deposit' if change>0 else 'Withdrawal'
            else:
                continue                    # nothing changed
            con.execute('INSERT INTO transactions(time,accno,name,kind,method,amount,balance) VALUES(?,?,?,?,?,?,?)',
                        (now,accno,name,kind,method,change,balance))
        con.executemany('INSERT OR REPLACE INTO accounts(accno,name,balance,is_active) VALUES(?,?,?,?)',rows)
    con.close()

def load_transactions(accno=None):
    con=connect()
    sql='SELECT time,accno,name,kind,method,amount,balance FROM transactions'
    if accno:
        rows=con.execute(sql+' WHERE accno=? ORDER BY id DESC',(accno,)).fetchall()
    else:
        rows=con.execute(sql+' ORDER BY id DESC').fetchall()
    con.close()
    return rows

def export_csv(path,accno=None):
    """Write the history to a CSV file and return how many rows were written."""
    rows=load_transactions(accno)
    with open(path,'w',newline='',encoding='utf-8-sig') as file:     # utf-8-sig so Excel reads it
        writer=csv.writer(file)
        writer.writerow(('Date and time','Account','Bank','Type','Method','Amount','Balance'))
        for row in rows:
            row=list(row)
            if row[2].startswith(('=','+','-','@')):     # stop a bank name running as a spreadsheet formula
                row[2]="'"+row[2]
            writer.writerow(row)
    return len(rows)

# ---------- login ----------
def users_table():
    con=connect(DB_FILE)
    con.execute('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, salt BLOB NOT NULL, password BLOB NOT NULL)')
    return con

def hash_password(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,200000)

def has_user():
    con=users_table()
    row=con.execute('SELECT 1 FROM users').fetchone()
    con.close()
    return row is not None

def create_user(username,password):
    salt=os.urandom(16)
    con=users_table()
    with con:    # the password itself is never stored, only its hash
        con.execute('INSERT INTO users VALUES(?,?,?)',(username,salt,hash_password(password,salt)))
    con.close()
    use_user(username)

def user_exists(username):
    con=users_table()
    row=con.execute('SELECT 1 FROM users WHERE username=?',(username,)).fetchone()
    con.close()
    return row is not None

def check_login(username,password):
    con=users_table()
    row=con.execute('SELECT salt,password FROM users WHERE username=?',(username,)).fetchone()
    con.close()
    if row is None or not hmac.compare_digest(row[1],hash_password(password,row[0])):
        return False
    use_user(username)
    return True
def settings_table():
    con=connect(DB_FILE)
    con.execute('CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    return con

def get_setting(key,default):
    con=settings_table()
    row=con.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone()
    con.close()
    return row[0] if row else default

def set_setting(key,value):
    con=settings_table()
    with con:
        con.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(key,value))
    con.close()

# ---------- profile (recovery email) and password reset ----------
def profile_table():
    con=users_table()
    con.execute('''CREATE TABLE IF NOT EXISTS profiles(
                       username TEXT PRIMARY KEY, email TEXT NOT NULL,
                       birth_year INTEGER, terms_at TEXT)''')
    return con

def save_profile(username,email,birth_year=None):
    con=profile_table()
    with con:
        # a new email must not erase the birth year or the date the terms were accepted
        con.execute('''INSERT INTO profiles VALUES(?,?,?,?)
                       ON CONFLICT(username) DO UPDATE SET email=excluded.email''',
                    (username,email,birth_year,
                     datetime.datetime.now().isoformat(timespec='minutes') if birth_year else None))   # only sign up accepts the terms
    con.close()

def get_email(username):
    con=profile_table()
    row=con.execute('SELECT email FROM profiles WHERE username=?',(username,)).fetchone()
    con.close()
    return row[0] if row else None

def set_password(username,password):
    salt=os.urandom(16)
    con=users_table()
    with con:    # UPDATE keeps the user's row, so their bank file stays the same
        con.execute('UPDATE users SET salt=?,password=? WHERE username=?',
                    (salt,hash_password(password,salt),username))
    con.close()
