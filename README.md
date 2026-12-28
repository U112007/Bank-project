
# Bank Project

A bank account manager written in Python. Use it in a window or a text menu. It saves your data in SQLite.

## Screenshots

![Sign up](docs/signup.png)
![Dashboard](docs/dashboard.png)
![Transactions](docs/transactions.png)

## Features

- Export the transaction history to a CSV file (window only)
- Age check from the full date of birth (18 or older)
- Terms and Privacy Policy in both the window and the text menu
- Add accounts with a 10-digit account number
- Withdraw and deposit by cash, cheque or transfer
- Close an account and move its balance to cash or another account
- Sign up and log in, with separate accounts for each user
- Live password rules: 6+ characters, upper and lower case, and a symbol
- A 2-minute wait after 3 wrong passwords
- Password reset by email code
- Dark and light themes, transaction history and bank hours (10:00 to 17:59)
- Hold to confirm before closing an account

## Email codes (optional)

Turn on Google 2-Step Verification, create an app password, and save this as `mail.json` in the project folder:

```json
{"email": "you@gmail.com", "app_password": "xxxx xxxx xxxx xxxx"}
```

Git ignores this file. Do not share it.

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

## Tests

```bash
python3 -m unittest discover -s tests
```

## Project structure

| File | What it does |
|------|--------------|
| `bank.py` | Text menu and program loop |
| `bank1.py` | `Bank` class with the account logic |
| `Database.py` | Saves and loads accounts (SQLite) |
| `gui3.py` | Window interface (tkinter) |
| `effects.py` | Animations and the hold button |
| `security.py` | Password rules, age check, login lock and email codes |
| `terms.py` | Terms and Privacy text |
| `tests/` | Automated tests |

## How it works

`bank.py` or `gui3.py` takes your input, `Bank` objects change the balances, and `Database.py` writes them to `bank.db`.

https://gitdiagram.com/U112007/Bank-project.md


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

The app creates `bank.db` on the first run, plus one `bank_*.db` file for each later user. Git ignores them. Delete them to start again.

## Known limitations

- Run the menu or the window, not both. One can overwrite the other's changes.
- The app stores balances as floating point numbers, so you may see tiny rounding errors.
- History starts with your first change after you install the update.

This is a learning project. Do not use it for real money.

## Status

Pre-release (V0.2).

## Author

Utkarsh Banaitkar

## License

[MIT](LICENSE)

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/U112007/Bank-project)
