import hashlib
import hmac
import re

from cryptography.fernet import Fernet

from app.config import settings

user_box = Fernet(settings.fernet_key.encode())
ballot_box = Fernet(settings.ballot_key.encode())


def clean_student_id(text):
    return re.sub(r"\s+", "", text).upper()


def encrypt_text(text):
    return user_box.encrypt(text.encode()).decode()


def decrypt_text(token):
    return user_box.decrypt(token.encode()).decode()


def blind_index(text):
    msg = clean_student_id(text).encode()
    return hmac.new(settings.index_key.encode(), msg, hashlib.sha256).hexdigest()


def seal_choice(candidate_id, stamp):
    return ballot_box.encrypt_at_time(str(candidate_id).encode(), int(stamp)).decode()


def open_choice(token):
    return int(ballot_box.decrypt(token.encode()))
