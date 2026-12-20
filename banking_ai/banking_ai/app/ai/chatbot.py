"""Intent-classifying banking assistant (TF-IDF + Logistic Regression)."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

TRAINING = {
    "balance": ["what is my balance", "check balance", "how much money do i have",
                "show my account balance", "available funds"],
    "loan": ["i want a loan", "how do i apply for a loan", "loan eligibility",
             "can i get a personal loan", "home loan interest"],
    "card_block": ["block my card", "i lost my debit card", "card stolen",
                   "freeze my credit card", "my card was lost"],
    "transactions": ["show recent transactions", "transaction history",
                     "last payments", "mini statement", "what did i spend"],
    "greeting": ["hello", "hi there", "good morning", "hey", "good evening"],
    "hours": ["what are your working hours", "when does the bank open",
              "branch timings", "is the bank open today"],
}

RESPONSES = {
    "balance": "You can check your balance at GET /api/accounts/<id>.",
    "loan": "Use POST /api/loan/eligibility with income, credit_score, loan_amount and age.",
    "card_block": "For your safety, please call the 24x7 helpline to block your card immediately.",
    "transactions": "Recent activity is available at GET /api/accounts/<id>/transactions.",
    "greeting": "Hello! I'm your banking assistant. How can I help?",
    "hours": "Branches are open Mon-Sat, 10:00 AM to 4:00 PM.",
}


class BankingChatbot:
    def __init__(self):
        texts, labels = [], []
        for intent, examples in TRAINING.items():
            texts += examples
            labels += [intent] * len(examples)
        self.model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2)),
            LogisticRegression(max_iter=1000, C=10),
        ).fit(texts, labels)

    def reply(self, message: str) -> dict:
        probs = self.model.predict_proba([message])[0]
        idx = probs.argmax()
        intent, conf = self.model.classes_[idx], float(probs[idx])
        if conf < 0.3:
            return {"intent": "unknown", "confidence": round(conf, 2),
                    "reply": "Sorry, I didn't understand. Could you rephrase?"}
        return {"intent": intent, "confidence": round(conf, 2), "reply": RESPONSES[intent]}
