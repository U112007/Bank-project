# Bank Project
 
A bank account manager written in Python, with a text menu, a window (GUI) and a SQLite database.
 
## Features
 
- Add accounts with a 10-digit account number
- Withdraw and deposit by cash, cheque or transfer
- Close an account (balance goes to cash or another account)
- Accounts and balances are saved in a local database
- Login and sign up, with separate accounts for each user
- Dark and light themes
- Transaction history in the window
- Shows whether the bank is open (10:00 to 17:59)
 
## Requirements
 
- Python 3.10 or newer (the menu uses `match`)
- `tkinter`, needed only for the window
 
No packages to install with `pip`.
 
## How to run
 
```bash
git clone https://github.com/U112007/Bank-project.git
cd Bank-project
python3 bank.py          # window (same as: python3 gui3.py)
python3 bank.py --text   # text menu
```
 
## Project structure
 
| File | What it does |
|------|--------------|
| `bank.py` | Text menu and program loop |
| `bank1.py` | `Bank` class with the account logic |
| `Database.py` | Saves and loads accounts (SQLite) |
| `gui3.py` | Window interface (tkinter) |
| `Bank-Project-Diagram.svg` | Flow diagram of the text menu |
 
## How it works
 
`bank.py` or `gui3.py` takes your input, `Bank` objects change the balances, and `Database.py` writes them to `bank.db`.
 
![Bank project diagram](Bank-Project-Diagram.svg)
 
## Menu options
 
| Option | Action |
|--------|--------|
| 1 | Add accounts |
| 2 | Close an account |
| 3 | Withdraw |
| 4 | Deposit |
| 5 | Exit |
 
On a prompt for an existing account number, press Enter on an empty line to go back.
 
## Data
 
`bank.db` is created on first run. It holds your account data, so keep it out of Git by adding `bank.db` to `.gitignore`. Delete the file to start again.
 
## Known limitations
 
- Do not run the menu and the window at the same time; one can overwrite the other's changes.
- Balances are stored as decimal (floating point) numbers, so tiny rounding errors are possible.
- Transaction history starts from the first change saved after this update.
 
This is a learning project, not for real money.
 
## Status
 
Pre-release (V0.2).
 
## Author
 
Utkarsh Banaitkar
 
## License
 
[MIT](LICENSE)
 
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/U112007/Bank-project)