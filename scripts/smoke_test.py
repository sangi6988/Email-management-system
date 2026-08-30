import httpx, json
r = httpx.post('http://127.0.0.1:8001/classify-email', json={'subject':'Interview invite','body':'We would like to invite you for interview on Monday.'})
print(r.status_code)
print(json.dumps(r.json(), indent=2))
