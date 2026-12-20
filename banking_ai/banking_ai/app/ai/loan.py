"""Loan eligibility scoring (Random Forest trained on synthetic applicants)."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier


class LoanModel:
    def __init__(self):
        rng = np.random.default_rng(7)
        n = 3000
        income = rng.uniform(15000, 200000, n)          # annual
        credit = rng.uniform(300, 850, n)
        amount = rng.uniform(1000, 150000, n)
        age = rng.uniform(21, 65, n)
        dti = amount / income
        score = (credit - 300) / 550 * 0.6 + (1 - np.clip(dti, 0, 1.5) / 1.5) * 0.4
        approved = (score + rng.normal(0, 0.05, n) > 0.5).astype(int)
        X = np.column_stack([income, credit, amount, age])
        self.model = RandomForestClassifier(n_estimators=100, random_state=7).fit(X, approved)

    def predict(self, income, credit_score, loan_amount, age) -> dict:
        p = float(self.model.predict_proba([[income, credit_score, loan_amount, age]])[0][1])
        return {"approved": p >= 0.5, "approval_probability": round(p, 3)}
