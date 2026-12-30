🌐 [Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/tree/main/2026-12-30-taskflow-api)

# ⭐ TaskFlow API

![Python](https://img.shields.io/badge/Python-3.11+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-API-green) ![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey) ![Tests](https://img.shields.io/badge/tests-pytest-brightgreen)

A star project: a clean task API with demo login, SQLite persistence and automated tests.

## Features
- Register / login with token auth (demo)
- Create and list tasks per user
- SQLite database, no setup
- Interactive docs at `/docs`

## Run
```bash
pip install -r requirements.txt
uvicorn app:app --reload
```
Open http://127.0.0.1:8000/docs

## Test
```bash
pytest -q
```

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/` | Health |
| POST | `/register` | Create demo user |
| POST | `/login` | Get token |
| POST | `/tasks` | Create task |
| GET | `/tasks` | List my tasks |

© Wilmer Prada. All rights reserved.
