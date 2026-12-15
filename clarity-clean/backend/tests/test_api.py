import jwt
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.tests.pdfs import CBC, HBA1C, LIPID, make_pdf


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def upload(client, tmp_path, lines, name="r.pdf"):
    path = make_pdf(tmp_path / name, "Lab", lines)
    with open(path, "rb") as f:
        return client.post("/reports/upload", files={"file": (name, f, "application/pdf")})


def test_upload_history_detail_delete(client, tmp_path):
    r = upload(client, tmp_path, CBC + HBA1C)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["low_count"] == 2 and body["high_count"] == 2
    assert {b["test_name"] for b in body["attention_required"]} >= {"HbA1c", "Platelet Count"}
    assert all(b["disclaimer"] for b in body["attention_required"])  # works without an LLM key

    rid = body["report_id"]
    assert client.get("/reports/history").json()[0]["id"] == rid
    detail = client.get(f"/reports/{rid}").json()
    assert detail["normal_count"] == body["normal_count"]

    trends = client.get("/analytics/trends").json()
    assert any(t["test_name"] == "HbA1c" and len(t["points"]) == 1 for t in trends)

    assert client.delete(f"/reports/{rid}").status_code == 204
    assert client.get(f"/reports/{rid}").status_code == 404


def test_unsupported_report_is_rejected_not_called_normal(client, tmp_path):
    r = upload(client, tmp_path, LIPID)
    assert r.status_code == 422
    assert "No supported results" in r.json()["detail"]


def test_upload_validation(client, tmp_path):
    bad = client.post("/reports/upload", files={"file": ("a.txt", b"hello", "text/plain")})
    assert bad.status_code == 400
    fake = client.post("/reports/upload", files={"file": ("a.pdf", b"not a pdf", "application/pdf")})
    assert fake.status_code == 400


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_auth_required_and_jwt_checked(client, tmp_path, monkeypatch):
    from backend.app.core import auth
    from backend.app.core.config import settings
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(settings, "clerk_issuer", "https://clerk.test")
    monkeypatch.setattr(auth, "_signing_key", lambda token: key.public_key())

    assert client.get("/reports/history").status_code == 401

    def token(sub, **extra):
        claims = {"sub": sub, "iss": "https://clerk.test", "exp": 4102444800, **extra}
        return jwt.encode(claims, key, algorithm="RS256")

    a = {"Authorization": f"Bearer {token('user_a')}"}
    b = {"Authorization": f"Bearer {token('user_b')}"}
    path = make_pdf(tmp_path / "a.pdf", "Lab", HBA1C)
    with open(path, "rb") as f:
        rid = client.post("/reports/upload", files={"file": ("a.pdf", f, "application/pdf")}, headers=a).json()["report_id"]

    assert client.get("/reports/history", headers=a).json()[0]["id"] == rid
    assert client.get("/reports/history", headers=b).json() == []          # isolation
    assert client.get(f"/reports/{rid}", headers=b).status_code == 404
    assert client.delete(f"/reports/{rid}", headers=b).status_code == 404
    assert client.get("/reports/history", headers={"Authorization": f"Bearer {token('u', iss='x')}"}).status_code == 401
    assert client.get("/reports/history", headers={"Authorization": f"Bearer {token('u', azp='https://evil.site')}"}).status_code == 401
