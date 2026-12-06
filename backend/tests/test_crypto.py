import pytest
from cryptography.fernet import Fernet, InvalidToken

from app import crypto, security


def test_text_round_trip():
    token = crypto.encrypt_text("BSAI25013")
    assert "BSAI25013" not in token
    assert crypto.decrypt_text(token) == "BSAI25013"


def test_blind_index_is_stable_and_normalised():
    assert crypto.blind_index("bsai 25013") == crypto.blind_index(" BSAI25013 ")
    assert crypto.blind_index("BSAI25013") != crypto.blind_index("BSAI25014")
    assert len(crypto.blind_index("BSAI25013")) == 64


def test_user_and_ballot_keys_are_separate():
    token = crypto.seal_choice(7, 1_700_000_000)
    with pytest.raises(InvalidToken):
        crypto.user_box.decrypt(token.encode())
    with pytest.raises(InvalidToken):
        crypto.ballot_box.decrypt(crypto.encrypt_text("7").encode())


def test_choice_round_trip_and_fixed_timestamp():
    a, b = crypto.seal_choice(7, 1_700_000_000), crypto.seal_choice(8, 1_700_000_000)
    assert crypto.open_choice(a) == 7 and crypto.open_choice(b) == 8
    assert crypto.ballot_box.extract_timestamp(a.encode()) == 1_700_000_000
    assert crypto.ballot_box.extract_timestamp(b.encode()) == 1_700_000_000


def test_wrong_key_and_tamper_rejected():
    token = crypto.seal_choice(7, 1_700_000_000)
    with pytest.raises(InvalidToken):
        Fernet(Fernet.generate_key()).decrypt(token.encode())
    with pytest.raises(InvalidToken):
        crypto.open_choice(token[:-4] + "AAAA")


def test_password_rules():
    h = security.hash_password("a" * 72)
    assert h.startswith("$2b$12$")
    assert security.check_password("a" * 72, h)
    assert not security.check_password("a" * 73, h)
    assert not security.check_password("x", "not a hash")
    with pytest.raises(ValueError):
        security.hash_password("é" * 37)
