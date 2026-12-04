import secrets

from cryptography.fernet import Fernet

print("JWT_SECRET=" + secrets.token_urlsafe(48))
print("INDEX_KEY=" + secrets.token_urlsafe(48))
print("FERNET_KEY=" + Fernet.generate_key().decode())
print("BALLOT_KEY=" + Fernet.generate_key().decode())
