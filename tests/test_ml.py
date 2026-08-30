import os
from pathlib import Path
import joblib


def test_train_creates_models():
    # run training
    import ml.train as train_mod
    train_mod.train()
    base = Path(__file__).resolve().parents[1] / 'ml' / 'models'
    assert (base / 'vectorizer.pkl').exists()
    assert (base / 'classifier.pkl').exists()
