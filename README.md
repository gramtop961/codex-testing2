# Real Estate Commission App

This project provides a minimal full-stack application that allows a real estate team to
track agents, record transactions, and review their commissions. The backend is powered by
[FastAPI](https://fastapi.tiangolo.com/) and persists data to a simple JSON file. The
frontend is a lightweight HTML/CSS/JS experience that communicates with the API.

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

The API will be available at <http://localhost:8000>. Interactive API documentation is
provided by FastAPI at <http://localhost:8000/docs>.

### Frontend

The frontend is plain static content. Open `frontend/index.html` directly in your browser
or serve it with any static file server while the backend is running.

## Running Tests

The backend includes a small pytest suite validating the main commission flow.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## API Overview

| Method | Endpoint             | Description                              |
| ------ | -------------------- | ---------------------------------------- |
| GET    | `/agents`            | List existing agents                     |
| POST   | `/agents`            | Create a new agent                       |
| GET    | `/transactions`      | List recorded transactions               |
| POST   | `/transactions`      | Record a new transaction and commission  |
| GET    | `/reports/summary`   | View total sales and commissions by agent|

Transactions compute commission using the agent's default percentage unless a specific
commission override is provided when logging the sale.
