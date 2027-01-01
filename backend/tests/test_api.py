from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def auth_headers(email="worker@example.com", password="strong-pass-1"):
    client.post("/auth/register", json={"email": email, "password": password})
    token = client.post("/auth/token", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_requires_token():
    assert client.get("/items").status_code == 401


def test_register_login_and_reject_wrong_password():
    headers = auth_headers("login@example.com", "strong-pass-1")
    assert client.get("/items", headers=headers).status_code == 200
    bad = client.post("/auth/token", json={"email": "login@example.com", "password": "wrong-pass"})
    assert bad.status_code == 401


def test_create_item_and_duplicate_sku():
    headers = auth_headers()
    payload = {"sku": "SKU-1", "name": "Printer paper", "unit": "box", "reorder_level": 5}
    created = client.post("/items", json=payload, headers=headers)
    assert created.status_code == 201
    assert created.json()["quantity"] == 0
    assert client.post("/items", json=payload, headers=headers).status_code == 409


def test_movement_updates_quantity_and_blocks_negative():
    headers = auth_headers("moves@example.com")
    item = client.post(
        "/items",
        json={"sku": "SKU-2", "name": "Toner", "unit": "pcs", "reorder_level": 2},
        headers=headers,
    ).json()
    received = client.post(f"/items/{item['id']}/movements", json={"delta": 10, "reason": "GRN-1"}, headers=headers)
    assert received.status_code == 201
    issued = client.post(f"/items/{item['id']}/movements", json={"delta": -4, "reason": "Issue"}, headers=headers)
    assert issued.status_code == 201
    too_much = client.post(f"/items/{item['id']}/movements", json={"delta": -100}, headers=headers)
    assert too_much.status_code == 422
    items = client.get("/items", headers=headers).json()
    assert next(i for i in items if i["sku"] == "SKU-2")["quantity"] == 6


def test_low_stock_report():
    headers = auth_headers("report@example.com")
    client.post("/items", json={"sku": "SKU-3", "name": "Labels", "reorder_level": 4}, headers=headers)
    rows = client.get("/reports/low-stock", headers=headers).json()
    assert any(r["sku"] == "SKU-3" for r in rows)
