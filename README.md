# Reading Shower

AI時代の未読処理ツール。読むべき文書を、浴びる。
URL/PDF/Text/MarkdownをRSVP向けストリームに変換し、高速表示する。

## Architecture

- `frontend`: Next.js / React / TypeScript / Tailwind CSS
- `api`: FastAPI backend for authenticated account upsert and document intake
- `worker`: Python document processing worker modules for cracking, cleaning, segmentation, and RSVP JSON generation
- `auth`: Clerk for frontend auth, protected app routes, and API user identity
- `billing`: Stripe Checkout / Customer Portal (planned integration points are scaffolded)
- `storage`: Azure Blob Storage (paths defined for original, cracked, cleaned, and RSVP artifacts)
- `database`: Azure SQL (MVP schema is represented in service contracts; migrations are a next step)
- `queue`: Azure Queue Storage (planned for async worker jobs)
- `AI`: Azure OpenAI for non-summarizing cleaning, configured only through environment variables

## Local Setup

1. Copy `.env.example` to `.env` and fill keys as needed. `.env` and `.env.local` are ignored by git. For local API-only development, `DEV_AUTH_ENABLED=true` allows `X-Clerk-User-Id` / `X-User-Email` headers when Clerk JWKS is not configured.
2. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Install Python dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r api/requirements.txt -r worker/requirements.txt
   ```
4. Start the API:
   ```bash
   uvicorn api.app.main:app --reload --port 8000
   ```
5. Start the frontend:
   ```bash
   npm --prefix frontend run dev
   ```
6. Open `http://localhost:3000`, sign in through Clerk, and submit Text/Markdown from `/app/new`.

If port `3000` is already in use, run the frontend on `3001`. The default API CORS config allows both `localhost` and `127.0.0.1` on ports `3000` and `3001`.

## LLM Cleaner

The cleaner can use an OpenAI-compatible LiteLLM proxy by setting these in `.env`:

```bash
LLM_PROVIDER=openai
LLM_OPENAI_BASE_URL=
LLM_OPENAI_API_KEY=
LLM_OPENAI_MODEL=
LLM_OPENAI_CHAT_PATH=/v1/chat/completions
```

If your proxy exposes a different chat-completions path, change `LLM_OPENAI_CHAT_PATH`.

## MVP Flow

Text/PDF/URL/Markdown
→ Cracking
→ Cleaning with Azure OpenAI
→ Segmentation
→ RSVP JSON
→ Reader

## Current Implementation Status

This repository now contains the Phase 0 / early Phase 1 scaffold requested by the product specification:

- Monorepo directories for `frontend`, `api`, and `worker`.
- Clerk provider, sign-in/sign-up routes, protected `/app` routes, and account status UI.
- Synchronous authenticated API endpoints for URL/Text/Markdown-to-RSVP conversion to validate the pipeline without Queue/Blob dependencies.
- URL cracking with `httpx` and BeautifulSoup, including article/main extraction and body fallback.
- Local SQLite-backed user upsert and processed document metadata persistence for the first account flow.
- Reusable worker segmentation, flag detection, display-time, and RSVP builder modules covered by tests.

## Useful Commands

```bash
pytest api/tests worker/tests
npm --prefix frontend run lint
npm --prefix frontend run build
uvicorn api.app.main:app --reload --port 8000
npm --prefix frontend run dev
```

## Azure Deployment

The repository includes GitHub Actions for reproducible deployment:

- `.github/workflows/ci.yml`: tests, lint, and static frontend build.
- `.github/workflows/deploy-azure.yml`: deploys the Python Azure Functions API, then deploys the exported Next.js frontend to Azure Static Web Apps.

Required GitHub repository secrets:

```text
AZURE_FUNCTIONAPP_PUBLISH_PROFILE
AZURE_STATIC_WEB_APPS_API_TOKEN
NEXT_PUBLIC_API_BASE_URL
```

Current Azure demo values:

```text
NEXT_PUBLIC_API_BASE_URL=https://reading-shower-api-w-05311533.azurewebsites.net
Frontend=https://agreeable-sand-0b1b58810.7.azurestaticapps.net
```

Do not commit publish profiles, deployment tokens, or LLM API keys.
