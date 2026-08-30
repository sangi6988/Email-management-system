from fastapi.testclient import TestClient
from backend.main import app
from pathlib import Path

client = TestClient(app)


def test_post_feedback_and_list():
    payload = {
        "subject": "Interview invitation",
        "body": "Please join us for an interview.",
        "category": "Interview",
        "priority": "High",
        "confidence": 0.9,
        "reply": "I confirm.",
        "thumbs": "up"
    }
    r = client.post('/feedback', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert 'id' in data

    r2 = client.get('/feedbacks')
    assert r2.status_code == 200
    arr = r2.json()
    assert isinstance(arr, list)
    assert any(item.get('subject') == 'Interview invitation' for item in arr)
