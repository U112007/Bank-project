"""Password rules, age check, login lock, recovery email and OTP sending."""
import datetime
import json
import os
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage

from Database import get_setting, set_setting

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_TRIES = 3
LOCK_SECONDS = 120
MIN_AGE = 18
OTP_SECONDS = 300


def password_rules(password):
    """Each rule with True/False, for live feedback."""
    return [('At least 6 characters', len(password) >= 6),
            ('An upper case letter', any(c.isupper() for c in password)),
            ('A lower case letter', any(c.islower() for c in password)),
            ('A symbol such as @ # ! ?',
             any(not c.isalnum() and not c.isspace() for c in password))]


def password_ok(password):
    return all(ok for _, ok in password_rules(password))


def age_from(text):
    """Full years from a DD-MM-YYYY date of birth until today, or None if it is not a real past date."""
    try:
        born = datetime.datetime.strptime(text, '%d-%m-%Y').date()
    except ValueError:
        return None
    today = datetime.date.today()
    if born > today or born.year < 1900:
        return None
    # take away 1 if this year's birthday has not come yet
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


# ---------- 3 wrong passwords, then wait 2 minutes (kept after a restart) ----------
def seconds_locked(username):
    until = float(get_setting('lock:' + username, '0'))
    return max(0, int(until - time.time() + 0.999))


def wrong_attempt(username):
    """Count a failure and return the tries left (0 means locked now)."""
    count = int(get_setting('fails:' + username, '0')) + 1
    if count >= MAX_TRIES:
        set_setting('lock:' + username, str(time.time() + LOCK_SECONDS))
        count = 0
        set_setting('fails:' + username, '0')
        return 0
    set_setting('fails:' + username, str(count))
    return MAX_TRIES - count


def clear_attempts(username):
    set_setting('fails:' + username, '0')
    set_setting('lock:' + username, '0')


# ---------- email OTP ----------
def mail_config():
    address = os.environ.get('UTK_MAIL')
    password = os.environ.get('UTK_MAIL_PASSWORD')
    if not (address and password):
        try:
            with open(os.path.join(HERE, 'mail.json'), encoding='utf-8') as file:
                data = json.load(file)
            address, password = data['email'], data['app_password']
        except (OSError, ValueError, KeyError, TypeError):
            return None
    return address, password.replace(' ', '')


def new_otp():
    return f'{secrets.randbelow(1000000):06d}'


def send_otp(to, code):
    config = mail_config()
    if not config:
        raise RuntimeError('Email is not set up yet (see mail.json).')
    message = EmailMessage()
    message['Subject'] = 'UTK Manager password reset code'
    message['From'], message['To'] = config[0], to
    message.set_content(f'Your code is {code}. It works for 5 minutes.\n'
                        'If you did not ask for it, ignore this email.')
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=15,
                          context=ssl.create_default_context()) as server:
        server.login(*config)
        server.send_message(message)
