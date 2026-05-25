# ConductAI Testbed — Python/FastAPI Blog API

A sample engineering blog API built with FastAPI and SQLAlchemy. This project serves as a testbed for AI agents (dependency updates, security scanning, CI failure detection, code review) and is intentionally structured to look like a real engineering team's codebase.

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.100.0 |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite (dev) |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| Tests | pytest + httpx |

## Setup

```bash
# 1. Create and activate a virtualenv
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed the database with sample engineering blog posts
python seed.py

# 4. Start the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## API Endpoints

### Posts

| Method | Endpoint | Description |
|---|---|---|
| GET | `/posts/` | List all posts |
| POST | `/posts/` | Create a new post |
| GET | `/posts/{id}` | Get a single post with comments |
| PATCH | `/posts/{id}` | Update a post (partial) |
| DELETE | `/posts/{id}` | Delete a post |
| GET | `/posts/search?q=term` | Search posts by title |

### Comments

| Method | Endpoint | Description |
|---|---|---|
| GET | `/posts/{post_id}/comments/` | List comments on a post |
| POST | `/posts/{post_id}/comments/` | Add a comment to a post |
| GET | `/posts/{post_id}/comments/{id}` | Get a single comment |
| DELETE | `/posts/{post_id}/comments/{id}` | Delete a comment |

### Utility

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service info |
| GET | `/healthz` | Health check |

## Running Tests

```bash
pytest tests/ -v
```

## Seed Data

The `seed.py` script populates the database with five realistic engineering blog posts covering:

1. Migrating a monolith to microservices
2. Zero-downtime deployments with feature flags
3. Cutting CI pipeline time from 18 minutes to 4
4. The hidden cost of ORMs at scale
5. On-call rotation redesign retrospective

Each post has 3–5 comments from realistic engineering personas.

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Ensure the test suite passes: `pytest tests/ -v`
5. Open a pull request against `main`

Please follow the existing code style. New endpoints require tests. All schema changes should include a migration strategy comment.

## Project Structure

```
app/
  main.py          — FastAPI app and router registration
  database.py      — SQLAlchemy engine and session factory
  models.py        — ORM models (Post, Comment)
  schemas.py       — Pydantic request/response schemas
  routers/
    posts.py       — Post CRUD endpoints
    comments.py    — Comment CRUD endpoints
tests/
  conftest.py      — pytest fixtures (test DB, test client)
  test_posts.py    — Post endpoint tests
  test_comments.py — Comment endpoint tests
seed.py            — Database seeding script
```
