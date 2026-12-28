"""Terms and Privacy text, shown by both the window and the text menu."""
import security

TERMS_DATE='28 December 2026'

TERMS={
    'Terms and Conditions': f"""Last updated: {TERMS_DATE}

1. What this is
UTK Manager is a student learning project by Utkarsh Banaitkar. It is not a bank and is not linked to any bank. It only records what you type. No real money moves.

2. Who can use it
You confirm that you are {security.MIN_AGE} or older and that the details you give are correct.

3. What not to enter
Do not type real account numbers, or passwords you use elsewhere. Use made-up details.

4. Your login
Keep your password private. After {security.MAX_TRIES} wrong passwords, that username is locked for {security.LOCK_SECONDS//60} minutes.

5. Fair use
Only open accounts and data that are yours, or that the owner allowed you to see.

6. No warranty
The app is free under the MIT License and comes "as is". It may have mistakes or lose data. Do not rely on it for money decisions. As far as the law allows, the author is not responsible for any loss.

7. Changes
These terms may change with new versions. The date above shows the latest change.

8. Questions
Open an issue at github.com/U112007/Bank-project""",

    'Privacy Policy': f"""Last updated: {TERMS_DATE}

What is saved on this computer
Your username, a salted hash of your password (not the password), your email, your birth year, when you accepted these terms, your accounts and transaction history, and a count of wrong password tries.

What is not protected
The database files are not encrypted. Anyone who can open them can read your email, birth year, account numbers and balances.

What leaves this computer
Only a password reset sends anything: your email address and a {security.OTP_SECONDS//60}-minute code go through Gmail. The sending mailbox can see that it was sent. The app has no ads or tracking.

Deleting your data
Close the app, then delete bank.db and every bank_*.db file in the app folder. This erases ALL users of the app on this computer. Emails already sent stay in Gmail until deleted there.

Exported files
A CSV file you export is not encrypted and is not removed with the app's data. Delete it yourself.

Questions
Open an issue at github.com/U112007/Bank-project (issues are public, so do not post personal details).""",
}
