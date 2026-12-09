# OpsBoard Backend

Backend REST API for the OpsBoard application, built with **FastAPI, Python, SQLAlchemy, and PostgreSQL**.

When a user creates or updates a task in the React frontend, the frontend communicates with this API. FastAPI validates the request, SQLAlchemy interacts with PostgreSQL, and the API returns the result.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Run Locally](#run-locally)
- [Database Migrations](#database-migrations)
- [Run with Docker Compose](#run-with-docker-compose)
- [API Documentation](#api-documentation)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [Continuous Integration](#continuous-integration)
- [Troubleshooting](#troubleshooting)
- [Development Notes](#development-notes)

---

## Features

- RESTful task management API.
- Create, retrieve, update, and delete tasks.
- PostgreSQL database integration.
- SQLAlchemy ORM for database operations.
- Pydantic request validation and response serialization.
- Task filtering by completion status.
- Case-insensitive task search.
- Sorting by ID, title, and completion status.
- Pagination with configurable limits.
- Database schema versioning using Alembic.
- Automated tests using Pytest.
- Code linting and formatting using Ruff.
- Docker containerization.
- GitHub Actions CI pipeline.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| PostgreSQL 17 | Relational database |
| SQLAlchemy | ORM and database access |
| Alembic | Database migrations |
| Pydantic | Data validation and settings |
| Pytest | Automated testing |
| Ruff | Linting and formatting |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| GitHub Actions | Continuous integration |

## Project Structure

```text
opsboard-backend/
│
├── .github/
│   └── workflows/
│       └── backend-ci.yml
│
├── alembic/
│   ├── versions/
│   │   ├── d44d496d8245_baseline_existing_schema.py
│   │   └── dd28679075f0_add_completed_flag_to_tasks.py
│   ├── env.py
│   └── script.py.mako
│
├── app/
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   └── database.py
│   │
│   ├── models/
│   │   └── task.py
│   │
│   ├── routes/
│   │   └── tasks.py
│   │
│   ├── schemas/
│   │   └── task.py
│   │
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── test_database.py
│   ├── test_health.py
│   └── test_tasks.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Prerequisites

Install the following tools before starting:

| Tool | Purpose |
|---|---|
| Git | Clone the repository |
| Python 3.14 | Run the application |
| PostgreSQL 17 | Database |
| Docker Engine / Docker Desktop | Container execution |
| Docker Compose | Multi-container management |

You can use Docker Compose to run PostgreSQL without installing PostgreSQL separately.

## Getting Started

Clone the repository:

```bash
git clone https://github.com/thehulkhunts/opsboard-backend.git
```

Enter the project directory:

```bash
cd opsboard-backend
```

Create your environment configuration file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder database password with a strong local development password.

## Environment Configuration

The application reads its database configuration from environment variables and the `.env` file.

Example:

```env
POSTGRES_DB=opsboard
POSTGRES_USER=opsboard_user
POSTGRES_PASSWORD=replace-with-a-strong-local-password
```

The application also supports these optional database connection settings:

```env
DB_HOST=localhost
DB_PORT=5432
```

For local development, the defaults are:

- Database: `opsboard`
- Username: `opsboard_user`
- Host: `localhost`
- Port: `5432`

**Important:**

- Never commit `.env` to Git.
- Never commit production database credentials.
- `.env.example` contains placeholders only.
- When running inside Docker Compose, the backend connects to PostgreSQL using the service hostname `postgres`.

## Run Locally

This approach runs FastAPI on your machine and PostgreSQL in Docker.

### Step 1: Create a Python virtual environment

Linux / macOS / Codespaces:

```bash
python3.14 -m venv .venv
```

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
```

### Step 2: Activate the virtual environment

Linux / macOS / Codespaces:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Python dependencies

```bash
python -m pip install --upgrade pip
```

```bash
python -m pip