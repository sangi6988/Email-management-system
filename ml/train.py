import os
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib


BASE = Path(__file__).resolve().parents[1]
MODELDIR = BASE / "ml" / "models"
MODELDIR.mkdir(parents=True, exist_ok=True)


def build_sample_dataset():
    data = [
        ("Interview scheduled for Monday", "We would like to invite you for an interview on Monday at 10 AM. Please confirm.", "Interview"),
        ("Project report required", "Please send the project report by tomorrow.", "Work"),
        ("50% discount this weekend", "Exclusive offer: 50% off on all items.", "Promotion"),
        ("Your bill is due", "Your electricity bill is due on 15th. Please pay.", "Finance"),
        ("Can we meet?", "Can we meet tomorrow to discuss the roadmap?", "Meeting"),
        ("Urgent: submit documents", "Submit your documents today, urgent", "Work"),
        ("Interview confirmation", "This is to confirm your interview scheduled for next Wednesday.", "Interview"),
        ("Invoice for services", "Please find attached the invoice for last month.", "Finance"),
        ("Team sync", "Let's have a quick sync about the deployment.", "Meeting"),
        ("Job offer", "We are pleased to offer you the position.", "Interview"),
        ("Reminder: payment overdue", "Your payment is overdue. Please pay to avoid penalties.", "Finance"),
        ("New promotion available", "Limited time offer on subscriptions.", "Promotion"),
    ]
    df = pd.DataFrame(data, columns=["subject", "body", "category"])
    df["text"] = df["subject"] + " \n " + df["body"]
    return df


def load_dataset_if_exists(path: Path):
    if path.exists():
        try:
            df = pd.read_csv(path)
            if "text" not in df.columns:
                df["text"] = df.get("subject", "") + " \n " + df.get("body", "")
            return df
        except Exception:
            return None
    return None


def train():
    # allow user-supplied dataset at ml/dataset.csv
    user_ds = load_dataset_if_exists(BASE / "ml" / "dataset.csv")
    if user_ds is not None:
        df = user_ds
    else:
        df = build_sample_dataset()
    X = df["text"].values
    y = df["category"].values
    vect = TfidfVectorizer(ngram_range=(1,2), max_df=0.9)
    Xv = vect.fit_transform(X)
    Xtrain, Xtest, ytrain, ytest = train_test_split(Xv, y, test_size=0.25, random_state=42)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(Xtrain, ytrain)
    preds = clf.predict(Xtest)
    print(classification_report(ytest, preds))
    joblib.dump(vect, MODELDIR / "vectorizer.pkl")
    joblib.dump(clf, MODELDIR / "classifier.pkl")
    # save a short evaluation report
    try:
        preds_all = clf.predict(vect.transform(X))
        report = classification_report(y, preds_all)
        with open(MODELDIR / "evaluation.txt", "w", encoding="utf-8") as f:
            f.write(report)
    except Exception:
        pass
    print("Saved vectorizer and classifier to:", MODELDIR)


if __name__ == "__main__":
    train()
