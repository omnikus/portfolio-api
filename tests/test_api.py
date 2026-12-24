import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_state

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state():
    reset_state()
    yield
    reset_state()


def make_account(account_id, balance = "0"):
    return client.post("/accounts", json={"id": account_id, "balance": balance})


def test_healthcheck():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_transfer_moves_money():
    make_account("ivan", "100")
    make_account("borya", "0")

    response = client.post(
        "/transfers", json={"source": "ivan", "destination": "borya", "amount": "41.55"}
    )

    assert response.status_code == 201

    assert client.get("/accounts/ivan").json()["balance"] == "58.45"
    assert client.get("/accounts/borya").json()["balance"] == "41.55"


def test_transfer_can_be_fecthed():
    make_account("ivan", "10")
    make_account("borya")
    created = client.post(
        "/transfers", json={"source": "ivan", "destination": "borya", "amount": "5"}
    ).json()
    fetched = client.get(f"/transfers/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["amount"] == "5"


def test_insufficient_funds_is_rejected():
    make_account("ivan", "10")
    make_account("borya")
    response = client.post(
        "/transfers", json={"source": "ivan", "destination": "borya", "amount": "11"}
    )
    assert response.status_code == 409

def test_unknown_account_is_rejected():
    make_account("ivan", "10")
    response = client.post(
        "/transfers", json={"source": "ivan", "destination": "ghost", "amount": "1"}
    )
    assert response.status_code == 404


def test_same_account_is_rejected():
    make_account("ivan", "10")
    response = client.post(
        "/transfers", json={"source": "ivan", "destination": "ivan", "amount": "1"}
    )
    assert response.status_code == 422


def test_non_positive_amount_is_rejected():
    make_account("ivan", "10")
    make_account("borya")
    response = client.post(
        "/transfers", json={"source": "ivan", "destination": "borya", "amount": "0"}
    )
    assert response.status_code == 422


def test_duplicate_account_is_rejected():
    assert make_account("ivan").status_code == 201
    assert make_account("ivan").status_code == 409


def test_metrics_exposed():
    make_account("ivan", "10")
    make_account("borya")
    client.post("/transfers", json={"source": "ivan", "destination": "borya", "amount": "1"})
    body = client.get("/metrics").text
    assert "ledger_transfers_total" in body
