import re
from typing import Tuple


_TOKEN_PATTERN = re.compile(r"[a-z]+(?:'[a-z]+)?|!+|\?+")
_NEGATIONS = {"not", "no", "never", "cannot", "can't", "isn't", "won't", "don't", "didn't"}
_POSITIVE = {
    "appreciate": 2.0,
    "appreciated": 2.0,
    "congratulations": 2.0,
    "excited": 2.0,
    "glad": 1.5,
    "great": 1.5,
    "happy": 1.5,
    "pleased": 1.5,
    "thanks": 1.0,
    "thank": 1.0,
    "wonderful": 2.0,
}
_NEGATIVE = {
    "angry": 2.0,
    "complaint": 2.0,
    "disappointed": 2.0,
    "frustrated": 2.0,
    "issue": 1.0,
    "problem": 1.0,
    "unacceptable": 2.0,
    "waiting": 1.0,
}
_URGENT = {
    "asap": 2.0,
    "deadline": 2.0,
    "immediately": 2.0,
    "overdue": 2.0,
    "urgent": 2.0,
}


def _score_tokens(tokens: list[str], vocabulary: dict[str, float]) -> float:
    score = 0.0
    for index, token in enumerate(tokens):
        if token not in vocabulary:
            continue
        value = vocabulary[token]
        previous = tokens[max(0, index - 3):index]
        score += -value if any(item in _NEGATIONS for item in previous) else value
    return score


def detect_emotion(text: str) -> Tuple[str, float]:
    """Classify the sender's emotional state from normalized email language."""
    tokens = [token for token in _TOKEN_PATTERN.findall(text.lower()) if token.isalpha() or "'" in token]
    if not tokens:
        return "Neutral", 0.6

    urgency = _score_tokens(tokens, _URGENT)
    positive = _score_tokens(tokens, _POSITIVE)
    negative = _score_tokens(tokens, _NEGATIVE)
    exclamation_count = len(re.findall(r"!+", text))

    if urgency > 0:
        return "Urgent", min(0.99, 0.72 + urgency * 0.08 + exclamation_count * 0.03)
    if negative > positive and negative > 0:
        return "Frustrated", min(0.99, 0.72 + negative * 0.08 + exclamation_count * 0.03)
    if positive > negative and positive > 0:
        return "Positive", min(0.99, 0.72 + positive * 0.08)
    return "Neutral", 0.7
