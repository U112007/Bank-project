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
