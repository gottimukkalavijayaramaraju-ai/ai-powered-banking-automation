"""Fraud detection using an Isolation Forest trained on synthetic 'normal' transactions."""
import numpy as np
from sklearn.ensemble import IsolationForest


class FraudDetector:
    def __init__(self):
        rng = np.random.default_rng(42)
        amounts = rng.lognormal(mean=4.5, sigma=0.8, size=2000)   # mostly small/medium
        hours = rng.normal(14, 4, size=2000).clip(0, 23)          # mostly daytime
        X = np.column_stack([amounts, hours])
        self.model = IsolationForest(contamination=0.02, random_state=42).fit(X)

    def score(self, amount: float, hour: int) -> dict:
        """Return fraud risk 0..1 (higher = riskier) and a flag."""
        raw = -self.model.score_samples([[amount, hour]])[0]  # ~0.35 normal .. 0.7+ odd
        risk = float(np.clip((raw - 0.4) / 0.3, 0, 1))
        flagged = bool(self.model.predict([[amount, hour]])[0] == -1)
        return {"risk": round(risk, 3), "flagged": flagged}
