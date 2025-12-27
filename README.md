# MCP Bank Server

Simple Python FastAPI banking server for ArmorIQ Intern Assignment.

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/accounts` | Create new account |
| POST | `/accounts/{id}/deposit` | Deposit funds |
| POST | `/accounts/{id}/withdraw` | Withdraw funds |
| GET | `/accounts/{id}/balance` | Check balance |
| GET | `/accounts/{id}/transactions` | View transaction history |

## Tech Stack
- Python 3.11
- FastAPI
- SQLite
- SQLAlchemy
- Uvicorn

## Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## API Docs
Once running, visit: `http://localhost:8000/docs`
