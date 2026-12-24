import hashlib
import hmac
import os
import sqlite3

DB_FILE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bank.db')

def connect():
    con=sqlite3.connect(DB_FILE)
    con.execute('''CREATE TABLE IF NOT EXISTS accounts(
                       accno TEXT PRIMARY KEY,
                       name TEXT NOT NULL,
                       balance REAL NOT NULL,
                       is_active INTEGER NOT NULL)''')
    return con

def load_rows():
    con=connect()
    rows=con.execute('SELECT accno,name,balance,is_active FROM accounts').fetchall()
    con.close()
    return rows

def save_rows(rows):
    con=connect()
    with con:    # all rows are saved together, or none of them
        con.executemany('INSERT OR REPLACE INTO accounts(accno,name,balance,is_active) VALUES(?,?,?,?)',rows)
    con.close()

# ---------- login ----------
def users_table():
    con=connect()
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

def check_login(username,password):
    con=users_table()
    row=con.execute('SELECT salt,password FROM users WHERE username=?',(username,)).fetchone()
    con.close()
    return row is not None and hmac.compare_digest(row[1],hash_password(password,row[0]))
def settings_table():
    con=connect()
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
