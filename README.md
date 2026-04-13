# Home Design AI — Backend

A stateless FastAPI backend that accepts Vietnamese house design descriptions, uses **Groq** to generate an optimized Stable Diffusion prompt, then calls **Replicate** to produce house images.

---

## Architecture

```
Client
  │
  │  POST /api/v1/design/generate
  ▼
FastAPI (port 3010)
  │
  ├─► GroqService    ──► Groq API            (Vietnamese → SD prompt)
  │
  └─► ReplicateService ► Replicate API      (SD prompt → image URLs)
```

---

## Project Structure

```
home-design-be/
├── app/
│   ├── main.py                    # App factory, lifespan, CORS, health endpoint
│   ├── config.py                  # Settings singleton (pydantic-settings)
│   ├── dependencies.py            # FastAPI dependency injectors
│   ├── api/
│   │   └── v1/
│   │       └── routes/
│   │           └── design.py      # POST /api/v1/design/generate
│   ├── schemas/
│   │   └── design.py              # Request / response models (Pydantic v2)
│   ├── services/
│   │   ├── base.py                # Abstract BaseService
│   │   ├── groq.py                # GroqService
│   │   └── replicate.py          # ReplicateService
│   └── core/
│       ├── exceptions.py          # Custom exceptions + global handlers
│       └── logging.py             # Logging configuration
├── .env.example
├── Makefile
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

---

## Requirements

- Python 3.11+
- A [Groq API key](https://console.groq.com/keys)
- A [Replicate API token](https://replicate.com/account/api-tokens)

---

## Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd home-design-be

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
make install

# 4. Configure environment variables
cp .env.example .env
# Edit .env and fill in GROQ_API_KEY and REPLICATE_API_TOKEN
```

---

## Running

```bash
# Development (auto-reload)
make dev

# Production
make run
```

Server starts at `http://localhost:3010`.

---

## API Reference

### `GET /health`

Returns service health status.

**Response**
```json
{ "status": "ok", "version": "1.0.0" }
```

---

### `POST /api/v1/design/generate`

Generates house design images from a Vietnamese description.

**Request body**
```json
{
  "description": "Nhà 3 tầng phong cách hiện đại, có sân vườn, màu trắng",
  "num_outputs": 1
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `description` | string | Yes | Vietnamese house design description (10–2000 chars) |
| `num_outputs` | integer | No | Number of images to generate, 1–4 (default: `1`) |

**Response `200 OK`**
```json
{
  "prompt": "Modern 3-story Vietnamese villa, white facade, lush garden, golden hour lighting, photorealistic, 8k, architectural visualization",
  "image_urls": ["https://replicate.delivery/..."],
  "model": "stable-diffusion"
}
```

**Error responses**

| Status | Code | Cause |
|---|---|---|
| `422` | — | Invalid request body (Pydantic validation) |
| `502` | `GROQ_ERROR` | Groq API unreachable or returned empty result |
| `502` | `REPLICATE_ERROR` | Replicate API unreachable or returned no images |
| `500` | `INTERNAL_ERROR` | Unexpected server error |

---

## Interactive Docs

Once the server is running, visit:

- **Swagger UI** — `http://localhost:3010/docs`
- **ReDoc** — `http://localhost:3010/redoc`

---

## Development

```bash
# Install dev dependencies (includes pytest, ruff)
make install-dev

# Lint
make lint

# Format
make format

# Run tests
make test
```

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | Yes | — | Groq API key |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Groq model name |
| `GROQ_TIMEOUT` | No | `30.0` | Groq request timeout (seconds) |
| `REPLICATE_API_TOKEN` | Yes | — | Replicate API token |
| `REPLICATE_MODEL` | No | `stability-ai/stable-diffusion:db21e45d...` | Replicate model version |
| `REPLICATE_TIMEOUT` | No | `120.0` | Replicate request timeout (seconds) |
| `DEBUG` | No | `false` | Enable debug logging |
| `PORT` | No | `3010` | Server port |
| `ALLOWED_ORIGINS` | No | `["*"]` | CORS allowed origins (JSON list) |
