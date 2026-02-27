# Vyapari POC

A proof-of-concept for an **AI-powered B2B matchmaking platform**. Vyapari connects businesses with complementary needs — matching suppliers to buyers, service providers to clients, and partners to collaborators — using intelligent recommendation algorithms.

## Tech Stack

| Layer    | Technology                  | Notes                              |
|----------|-----------------------------|------------------------------------|
| Backend  | FastAPI (Python 3.11)       | Async REST API                     |
| Frontend | React Native (Expo)         | Cross-platform mobile app          |
| Database | SQLite                      | POC only — will migrate to PostgreSQL |

## Project Structure

```
vyapari-poc/
├── backend/            # FastAPI application
│   ├── app/
│   │   ├── main.py     # App entry point
│   │   ├── config.py   # Settings & configuration
│   │   ├── models/     # SQLAlchemy ORM models
│   │   ├── schemas/    # Pydantic request/response schemas
│   │   ├── routers/    # API route handlers
│   │   ├── services/   # Business logic layer
│   │   └── db/         # Database engine & session management
│   ├── requirements.txt
│   └── .venv/          # Python virtual environment
└── frontend/           # Expo React Native application
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Expo CLI (`npm install -g expo-cli`)

### Backend

```bash
cd backend
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npx expo start
```

Scan the QR code with the Expo Go app on your device, or press `i` for iOS simulator / `a` for Android emulator.

## Status

This is a **proof of concept**. Not intended for production use. The SQLite database will be replaced with PostgreSQL in the production version.
