# AI-Powered Banking Automation (Base Project)

A simple Flask project demonstrating AI in banking:

| Feature | Technique | Endpoint |
|---|---|---|
| Fraud detection (auto-holds suspicious transactions) | Isolation Forest | `POST /api/accounts/<id>/transactions` |
| Banking chatbot | TF-IDF + Logistic Regression (intent classification) | `POST /api/chat` |
| Loan eligibility | Random Forest | `POST /api/loan/eligibility` |
| Accounts & history | SQLite | `POST /api/accounts`, `GET /api/accounts/<id>`, `GET /api/accounts/<id>/transactions` |

> Models are trained on **synthetic data** at startup. Replace with real data for any real use.

## Run
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```
Open http://127.0.0.1:5000

## Test
```bash
pytest
```

## Structure
```
run.py
app/
  __init__.py      app factory
  routes.py        REST API
  database.py      SQLite setup
  ai/fraud.py      fraud model
  ai/chatbot.py    intent chatbot
  ai/loan.py       loan model
  templates/index.html   demo UI
tests/test_basic.py
```

## Ideas to extend
Authentication (JWT), real datasets, OTP/KYC checks, email/SMS alerts, an admin page to review held transactions, Docker.
