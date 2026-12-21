import base64

from backend.app.core.config import clerk_issuer_from_key


def test_issuer_from_publishable_key():
    key = "pk_test_" + base64.b64encode(b"valid-basilisk-23.clerk.accounts.dev$").decode().rstrip("=")
    assert clerk_issuer_from_key(key) == "https://valid-basilisk-23.clerk.accounts.dev"
    assert clerk_issuer_from_key("") == ""
    assert clerk_issuer_from_key("garbage") == ""
