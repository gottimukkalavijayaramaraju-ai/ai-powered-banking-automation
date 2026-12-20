import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import create_app


@pytest.fixture
def client():
    path = tempfile.mktemp(suffix=".db")
    app = create_app(path)
    yield app.test_client()
    os.remove(path)


def test_account_and_transaction(client):
    acc = client.post("/api/accounts", json={"name": "Ravi", "opening_balance": 1000}).get_json()
    r = client.post(f"/api/accounts/{acc['id']}/transactions",
                    json={"type": "deposit", "amount": 100, "hour": 14}).get_json()
    assert r["status"] == "completed" and r["balance"] == 1100


def test_insufficient_funds(client):
    acc = client.post("/api/accounts", json={"name": "A", "opening_balance": 50}).get_json()
    r = client.post(f"/api/accounts/{acc['id']}/transactions",
                    json={"type": "withdraw", "amount": 60, "hour": 12}).get_json()
    assert r["status"] == "rejected_insufficient_funds"


def test_fraud_flagged(client):
    acc = client.post("/api/accounts", json={"name": "B", "opening_balance": 1000000}).get_json()
    r = client.post(f"/api/accounts/{acc['id']}/transactions",
                    json={"type": "withdraw", "amount": 500000, "hour": 3}).get_json()
    assert r["status"] == "held_for_review"


def test_chat_and_loan(client):
    assert client.post("/api/chat", json={"message": "please block my lost card"}).get_json()["intent"] == "card_block"
    good = client.post("/api/loan/eligibility", json={"income": 120000, "credit_score": 800, "loan_amount": 10000, "age": 35}).get_json()
    bad = client.post("/api/loan/eligibility", json={"income": 20000, "credit_score": 350, "loan_amount": 140000, "age": 25}).get_json()
    assert good["approved"] and not bad["approved"]
