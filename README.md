# PostPilot

**Write once, publish everywhere.** PostPilot is a social media publishing dashboard. One message goes to every connected platform (Telegram and Discord today) concurrently, and you get a status report for each platform.

**Live demo:** https://post-pilot-lac.vercel.app

## Features
- **Concurrent fan-out:** posts to every platform at the same time with `asyncio.gather`. A failure on one platform never blocks the others.
- **Per-platform results:** success or failure, the error reason, a public post link (for public Telegram channels) and a UTC timestamp.
- **Validation:** messages from 1 to 2,000 characters (Discord's limit), checked by Pydantic before any network call.
- **Pluggable integrations:** adding a platform means one async function plus one line in `PlatformManager`.
- **Dashboard UI:** React 19 + Tailwind CSS 4, with live character count and per-platform result cards.

## Tech stack
| Layer | Tools |
| --- | --- |
| Backend | Python, FastAPI, httpx (async), Pydantic, python-dotenv |
| Frontend | React 19, Vite, Tailwind CSS 4, Axios, lucide-react |
| Testing | pytest + FastAPI TestClient (integrations mocked) |
| Deployment | Vercel (frontend) |

## Architecture
```
React dashboard ──POST /posting──▶ FastAPI ──▶ PlatformManager
                                                 ├─▶ Telegram Bot API
                                                 └─▶ Discord webhook
                                   (asyncio.gather, return_exceptions=True)
```

```
app/
  main.py                  FastAPI app, CORS, health checks
  api/routes.py            POST /posting
  models/schemas.py        request validation
  services/platform_manager.py   concurrent publishing + result aggregation
  integrations/            telegram.py, discord.py
frontend/src/App.jsx       dashboard UI
tests/test_posting.py      API tests
```

## Run locally
**Backend**
```bash
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env           # add your Telegram bot token, chat ID and Discord webhook URL
uvicorn app.main:app --reload  # http://localhost:8000/docs
```

**Frontend**
```bash
cd frontend
npm install
cp .env.example .env           # VITE_API_URL=http://localhost:8000
npm run dev                    # http://localhost:5173
```

`python verify_telegram.py` checks your Telegram bot token and chat ID before you publish.

## API
| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Liveness check |
| `POST` | `/posting` | Body `{"message": "..."}`. Returns `{ success, results: [{ platform, status, error, posted_url, ... }] }` |

## Tests
```bash
pytest
```
The tests replace the real integrations with fakes, so running them never posts anything.

## Roadmap
Publishing history, scheduled posts, and more platforms (Bluesky, LinkedIn).
