from fastapi.testclient import TestClient
from backend.main import app


client = TestClient(app)


def test_classify_endpoint_fallback():
    payload = {"subject":"Interview invitation","body":"Please join us for an interview."}
    r = client.post('/classify-email', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert 'category' in data
    assert 'priority' in data
    assert data['emotion'] == 'Neutral'


def test_classify_detects_sender_emotion():
    payload = {"subject": "Still waiting on this", "body": "I am frustrated by this unresolved issue."}
    data = client.post('/classify-email', json=payload).json()
    assert data['emotion'] == 'Frustrated'
    assert data['emotion_confidence'] > 0


def test_emotion_nlp_handles_negation_and_punctuation():
    payload = {"subject": "Update", "body": "I am not frustrated with the progress."}
    data = client.post('/classify-email', json=payload).json()
    assert data['emotion'] == 'Neutral'


def test_emotion_nlp_detects_intense_frustration():
    payload = {"subject": "Unresolved issue!!!", "body": "This problem is unacceptable."}
    data = client.post('/classify-email', json=payload).json()
    assert data['emotion'] == 'Frustrated'


def test_generate_reply_endpoint():
    payload = {"subject":"Interview invitation","body":"Please join us for an interview.","tone":"professional"}
    r = client.post('/generate-reply', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert 'reply' in data


def test_reply_acknowledges_sender_emotion():
    payload = {"subject": "Urgent payment issue", "body": "This is urgent and overdue.", "tone": "professional"}
    data = client.post('/generate-reply', json=payload).json()
    assert "time-sensitive" in data['reply']


def test_auth_register_login_and_protected_email():
    email = "mvp-user@example.com"
    register = client.post('/auth/register', json={"name": "MVP User", "email": email, "password": "secret123"})
    assert register.status_code in (200, 409)
    token = register.json().get('token') if register.status_code == 200 else client.post('/auth/login', json={"email": email, "password": "secret123"}).json()['token']
    headers = {"Authorization": f"Bearer {token}"}
    saved = client.post('/emails', headers=headers, json={"subject": "Hello", "body": "Thanks for your message."})
    assert saved.status_code == 201
    listed = client.get('/emails', headers=headers)
    assert listed.status_code == 200
    assert any(item['subject'] == 'Hello' for item in listed.json())


def test_protected_email_requires_authentication():
    response = client.get('/emails')
    assert response.status_code == 401


def test_classification_drives_reply_category():
    payload = {"subject": "Invoice payment", "body": "Please review the invoice and confirm payment.", "tone": "concise"}
    classification = client.post('/classify-email', json=payload).json()
    reply = client.post('/generate-reply', json={**payload, "category": classification["category"]}).json()["reply"]
    assert classification["category"] == "Finance"
    assert "Thanks" not in reply
    assert "invoice" in reply.lower() or "payment" in reply.lower() or "noted" in reply.lower()
