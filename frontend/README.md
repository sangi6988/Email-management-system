# Frontend (MailMind)

Quick steps:

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Run dev server (proxies `/api` to backend at `http://localhost:8000`):

```bash
npm run dev
```

The Vite proxy is configured in `vite.config.js` so `fetch('/api/classify-email')` will reach the FastAPI backend.
