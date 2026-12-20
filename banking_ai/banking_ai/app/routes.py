from flask import Blueprint, current_app, jsonify, render_template, request

from .ai.chatbot import BankingChatbot
from .ai.fraud import FraudDetector
from .ai.loan import LoanModel
from .database import get_conn

bp = Blueprint("bank", __name__)

fraud = FraudDetector()
chatbot = BankingChatbot()
loan_model = LoanModel()


def db():
    return get_conn(current_app.config["DB_PATH"])


@bp.get("/")
def index():
    return render_template("index.html")


@bp.post("/api/accounts")
def create_account():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    opening = float(data.get("opening_balance", 0))
    if not name or opening < 0:
        return jsonify(error="valid name and non-negative opening_balance required"), 400
    conn = db()
    cur = conn.execute("INSERT INTO accounts (name, balance) VALUES (?, ?)", (name, opening))
    conn.commit()
    acc_id = cur.lastrowid
    conn.close()
    return jsonify(id=acc_id, name=name, balance=opening), 201


@bp.get("/api/accounts/<int:acc_id>")
def get_account(acc_id):
    conn = db()
    row = conn.execute("SELECT * FROM accounts WHERE id=?", (acc_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify(error="account not found"), 404
    return jsonify(dict(row))


@bp.post("/api/accounts/<int:acc_id>/transactions")
def make_transaction(acc_id):
    data = request.get_json(force=True)
    ttype = data.get("type")
    try:
        amount = float(data.get("amount", 0))
        hour = int(data.get("hour", 12))
    except (TypeError, ValueError):
        return jsonify(error="amount and hour must be numbers"), 400
    if ttype not in ("deposit", "withdraw") or amount <= 0 or not 0 <= hour <= 23:
        return jsonify(error="type must be deposit/withdraw, amount > 0, hour 0-23"), 400

    conn = db()
    acc = conn.execute("SELECT * FROM accounts WHERE id=?", (acc_id,)).fetchone()
    if not acc:
        conn.close()
        return jsonify(error="account not found"), 404

    result = fraud.score(amount, hour)
    status = "completed"
    if ttype == "withdraw" and amount > acc["balance"]:
        status = "rejected_insufficient_funds"
    elif result["flagged"]:
        status = "held_for_review"          # automation: auto-hold suspicious activity

    if status == "completed":
        delta = amount if ttype == "deposit" else -amount
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id=?", (delta, acc_id))

    conn.execute(
        "INSERT INTO transactions (account_id, type, amount, hour, status, fraud_score) "
        "VALUES (?,?,?,?,?,?)", (acc_id, ttype, amount, hour, status, result["risk"]))
    conn.commit()
    balance = conn.execute("SELECT balance FROM accounts WHERE id=?", (acc_id,)).fetchone()[0]
    conn.close()
    return jsonify(status=status, fraud=result, balance=balance), 201


@bp.get("/api/accounts/<int:acc_id>/transactions")
def list_transactions(acc_id):
    conn = db()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE account_id=? ORDER BY id DESC LIMIT 20", (acc_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@bp.post("/api/loan/eligibility")
def loan_eligibility():
    d = request.get_json(force=True)
    try:
        vals = [float(d[k]) for k in ("income", "credit_score", "loan_amount", "age")]
    except (KeyError, TypeError, ValueError):
        return jsonify(error="income, credit_score, loan_amount, age are required numbers"), 400
    return jsonify(loan_model.predict(*vals))


@bp.post("/api/chat")
def chat():
    msg = (request.get_json(force=True).get("message") or "").strip()
    if not msg:
        return jsonify(error="message required"), 400
    return jsonify(chatbot.reply(msg))
