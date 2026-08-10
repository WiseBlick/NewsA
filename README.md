# NewsA

![CI](https://github.com/WiseBlick/NewsA/actions/workflows/quality.yml/badge.svg)

NewsA is a console application for working with NewsAPI.

The application allows users to fetch, filter, sort, cache, translate, save, and export news with pagination support.

---

## Features

- Integration with NewsAPI
- Search news by keywords
- Filtering and sorting news
- Pagination support
- News buffering system
- Handling NewsAPI limitations
- Multiple news scenarios
- SQLite database integration
- Save articles
- Export to CSV and JSON
- Translation of news to Ukrainian
- Daily usage statistics

---

## Tech Stack

- Python
- SQLite
- Requests
- deep-translator
- python-dotenv
- pytest
- pytest-cov
- Ruff
- Mypy
- GitHub Actions

---

## Project Status

Active development.

Implemented:

- Console interface
- NewsAPI integration
- SQLite storage
- File export
- News translation
- Unit tests
- Integration tests
- Dependency Injection
- Static type checking with Mypy
- Code quality checks with Ruff
- Automated quality checks with GitHub Actions

Planned:

- Django web interface

---

## Installation

Clone the repository:

```bash
git clone https://github.com/WiseBlick/NewsA.git
cd NewsA
```

Create a virtual environment.

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment Setup

Create a local `.env` file from `.env.example`.

Windows:

```bash
copy .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

Add the required environment variables to `.env`.

Example:

```env
API_KEY=your_api_key_here
MAIL=your_api_key_here
```

A NewsAPI API key can be obtained from the NewsAPI website.

Do not commit your `.env` file or API keys to Git.

---

## Running the Application

Run the application from the project root:

```bash
python main.py
```

---

## Running Tests

Run all tests:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov
```

---

## Code Quality

Run Ruff:

```bash
ruff check .
```

Run Mypy:

```bash
mypy .
```

The same quality checks are automatically executed by GitHub Actions.

---

### Main Components

- `backend/` – core application and service logic
- `cli/` – console interface, custom exceptions, and output
- `config/` – application configuration, constants, and logging
- `models/` – application data models and typed data structures
- `storage/` – SQLite database, file storage, and news buffering
- `translation/` – news translation functionality
- `tests/` – unit and integration tests
- `main.py` – application entry point

---

## Continuous Integration

GitHub Actions automatically runs quality checks on the project.

The CI pipeline includes:

- Ruff linting
- Mypy static type checking
- Pytest test suite

This helps ensure that changes pass linting, type checking, and automated tests before being accepted.