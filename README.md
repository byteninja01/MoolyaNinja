# Moolya AI — Multilingual Shopping Intelligence Platform

Short Video at : https://www.youtube.com/@AlphaX_16

How BUILT : 

Moolya AI is a multilingual shopping intelligence platform.
It is **not** an e-commerce marketplace and does **not** own product inventory.

Instead, customers describe what they want in natural language (English, Hindi, or Hinglish) via **text or voice**. Moolya extracts structured shopping intent, searches across external e-commerce discovery providers, performs cross-merchant entity resolution and exact price calculations, explains product value with auditable specification evidence, synthesizes Indic spoken audio, and safely redirects customers to verified merchants.

---

## 1. System Architecture — Phase 1 & Phase 2

```
                              +---------------------------------------+
                              |         Shopper Input (Audio / Text)  |
                              |        English, Hindi, or Hinglish     |
                              +-------------------+-------------------+
                                                  |
                                                  v
                              +---------------------------------------+
                              |         Gnani STT Transcription       |
                              |         Model: prisma-v3.0            |
                              |         (POST /api/v1/voice/transcribe)|
                              +-------------------+-------------------+
                                                  |
                                                  v
                              +---------------------------------------+
                              |       Gemini Intent Extraction        |
                              |     Structured ShoppingIntent Model   |
                              +-------------------+-------------------+
                                                  |
                                                  v
                              +---------------------------------------+
                              |         Gemini Query Planner          |
                              |  - Category-specific search keywords  |
                              |  - Budget & priority guardrails       |
                              |  - Provider-specific query variants   |
                              +-------------------+-------------------+
                                                  |
                                                  v
                              +---------------------------------------+
                              |           ProviderManager             |
                              |  - Concurrent AsyncIO search execution |
                              |  - Strict timeouts (8.0s) & retries   |
                              |  - 429 & 5xx error isolation          |
                              |  - Automatic Demo Mode fallback       |
                              +---+-------------+-------------+---+---+
                                  |             |             |   |
            +---------------------+             |             |   +---------------------+
            |                                   |             |                         |
            v                                   v             v                         v
+-----------------------+           +---------------+   +---------------+   +-----------------------+
|  SerpApi Provider     |           | Amazon Adapter|   | Flipkart      |   | Meesho Connector      |
|  (Google Shopping IN) |           | (Creators API)|   | (Affiliate)   |   | (Disabled by policy   |
|  gl=in, hl=en         |           | www.amazon.in |   | REST API      |   |  unless authorized)   |
+-----------+-----------+           +-------+-------+   +-------+-------+   +-----------------------+
            |                               |                   |
            +-------------------------------+-------------------+
                                            |
                                            v
                            +-------------------------------+
                            |     Product Normalization     |
                            |  - Standardize Brand taxonomy |
                            |  - Standardize Category terms |
                            |  - Preserve provider IDs      |
                            +---------------+---------------+
                                            |
                                            v
                            +-------------------------------+
                            |       Entity Resolution       |
                            |  - GTIN / EAN / MPN matching  |
                            |  - Strict Variant Separation  |
                            |  - RapidFuzz candidate filter |
                            +---------------+---------------+
                                            |
                                            v
                            +-------------------------------+
                            |      Price Calculation        |
                            |  effective = list + ship      |
                            |    + fees - discount          |
                            |  (Paise & Decimal precision)  |
                            +---------------+---------------+
                                            |
                                            v
                            +-------------------------------+
                            |       Preference Ranking      |
                            |  - Hard constraint filtering  |
                            |  - Weighted priority scoring  |
                            |  - Spec evidence & unknowns   |
                            +---------------+---------------+
                                            |
                                            v
                            +-------------------------------+
                            |   Shopper Turn Orchestrator   |
                            |   - Same-product comparison   |
                            |   - Distinct model ranking    |
                            |   - Grounded explanation      |
                            +---------------+---------------+
                                            |
                    +-----------------------+-----------------------+
                    |                                               |
                    v                                               v
    +-------------------------------+               +-------------------------------+
    |       Gnani TTS Speech        |               |    Safe Outbound Redirect     |
    |       Model: timbre-v3.0      |               |  - Domain whitelisting check  |
    |       Voice: Shivani          |               |  - Outbound click telemetry   |
    |  (POST /api/v1/voice/speak)   |               |  (GET /api/v1/shopper/redirect)|
    +-------------------------------+               +-------------------------------+
```

---

## 2. Technology Stack

- **Python**: 3.12
- **FastAPI**: 0.115+
- **Pydantic**: v2.8+
- **SQLAlchemy**: 2.0+ (Async engine via `psycopg` and `aiosqlite`)
- **Alembic**: Database migrations
- **PostgreSQL / SQLite**: Dual-mode storage (PostgreSQL primary with automatic SQLite fallback for zero-config local testing)
- **HTTPX**: Async HTTP client for provider communication
- **Google GenAI SDK**: Official `google-genai` Python library for Gemini structured output
- **Gnani Voice Services**: Vachana API for STT (`prisma-v3.0`) and TTS (`timbre-v3.0`)
- **RapidFuzz**: High-performance string matching used as a candidate filter aid
- **Pytest**: Automated testing framework with `pytest-asyncio` and `pytest-cov`
- **uv**: Fast Python package and dependency manager

---

## 3. Environment Variables & API Setup

All configuration resides in `.env` (copy from [.env.example](file:///d:/D%20Drive%20Data/New%20folder%20(2)/Project/MoolyaAI/MoolyaNinja/.env.example)). Credentials stay strictly server-side.

```ini
# Application
APP_NAME="Moolya AI"
APP_ENV=development
DEBUG=True
PORT=8000
HOST="0.0.0.0"

# Google Gemini API
GEMINI_API_KEY=""
GEMINI_MODEL="gemini-2.5-flash"
GEMINI_TEMPERATURE=0.1

# Gnani Voice Services
GNANI_API_KEY_ID=""
GNANI_STT_MODEL="prisma-v3.0"
GNANI_TTS_MODEL="timbre-v3.0"
GNANI_TTS_VOICE="Shivani"

# SerpApi (Google Shopping India)
SERPAPI_API_KEY=""

# Amazon Creators API
AMAZON_CLIENT_ID=""
AMAZON_CLIENT_SECRET=""
AMAZON_PARTNER_TAG=""
AMAZON_MARKETPLACE="www.amazon.in"

# Flipkart Affiliate API
FLIPKART_AFFILIATE_ID=""
FLIPKART_AFFILIATE_TOKEN=""

# Meesho Integration (Disabled by policy unless official API is configured)
MEESHO_PROVIDER_ENABLED=false
MEESHO_PROVIDER_API_KEY=""

# Database Configuration (PostgreSQL or SQLite zero-config fallback)
DATABASE_URL="sqlite+aiosqlite:///./moolya.db"
USE_SQLITE_FALLBACK=True
```

### Provider Access Prerequisites & Behavior

1. **Google Shopping (SerpApi)**:
   - Provide your SerpApi key via `SERPAPI_API_KEY`.
   - Results are automatically queried for `engine=google_shopping`, `gl=in`, `hl=en`.
   - If unconfigured, SerpApi reports its status as `unavailable, not connected`.
2. **Amazon Creators API**:
   - Requires Amazon Associates account with Creators API access.
   - Configure `AMAZON_CLIENT_ID`, `AMAZON_CLIENT_SECRET`, and `AMAZON_PARTNER_TAG`.
   - Amazon attribution and affiliate URLs with partner tags are preserved.
   - If credentials are empty or unauthorized, reports `unavailable, not connected`.
3. **Flipkart Affiliate API**:
   - Configure `FLIPKART_AFFILIATE_ID` and `FLIPKART_AFFILIATE_TOKEN`.
   - Sends official `Fk-Affiliate-Id` and `Fk-Affiliate-Token` headers.
   - If unconfigured, reports `unavailable, not connected`.
4. **Meesho Policy**:
   - Direct web scraping is **strictly prohibited** by Moolya policy.
   - Kept disabled (`MEESHO_PROVIDER_ENABLED=false`) until an authorized partner agreement is in place.
5. **Gnani Voice Services**:
   - Provide `GNANI_API_KEY_ID` to connect to `api.vachana.ai`.
   - Speech-to-text uses `prisma-v3.0`.
   - Text-to-speech uses `timbre-v3.0` with the `Shivani` Hindi voice.
   - In offline/demo execution, STT returns a deterministic transcription and TTS generates a valid PCM WAV response to prevent 500 errors.
6. **ProviderManager & Demo Mode**:
   - When no live credentials are provided, `ProviderManager` automatically executes in **Demo Mode**, utilizing `DemoMarketplaceProvider` with 18 sample offers.
   - All demo offers are clearly stamped with `data_source="demo_catalog"` and `is_demo_mode=True`.

---

## 4. Quickstart & PowerShell Commands

### 1. Install Dependencies

```powershell
uv sync --extra dev --python 3.12
```

### 2. Run Database Migrations

Apply Alembic migrations to set up the 8 core tables:

```powershell
uv run alembic upgrade head
```

### 3. Seed Demo Data

```powershell
uv run python -m moolya.db.seed
```

### 4. Run the Full Test Suite

Run all 44 unit and integration tests across Phase 1 and Phase 2:

```powershell
uv run pytest -v --cov=moolya
```

### 5. Start the Server

```powershell
uv run uvicorn moolya.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive Documentation:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 5. Endpoints Reference

### Voice Services
- `POST /api/v1/voice/transcribe`: Accepts browser-recorded audio (WAV, MP3, WebM, OGG), validates size and format, and returns transcription and detected language via Gnani STT.
- `POST /api/v1/voice/speak`: Accepts text, language code, and voice name, returning synthesized playable audio bytes (`audio/wav`) via Gnani TTS.

### Unified Shopper Turn
- `POST /api/v1/shopper/turn`: Complete orchestration endpoint supporting voice transcripts or raw text, producing:
  - Structured intent
  - Query plan with search variants
  - Live/demo provider availability
  - Distinct comparison groups:
    - **Same-product merchant comparisons**: Exact SKU across retailers highlighting the lowest price.
    - **Different-product alternatives**: Ranked models with score breakdown and specification evidence.
  - Grounded natural language explanation.
  - Spoken audio base64 payload when `request_voice: true`.

### Safe Outbound Merchant Redirection
- `GET /api/v1/shopper/redirect?url=...&provider=...&entity_id=...`:
  - Enforces domain whitelisting against `ALLOWED_REDIRECT_DOMAINS` (`amazon.in`, `flipkart.com`, `meesho.com`, `google.com`).
  - Rejects untrusted domains with `HTTP 400` to prevent open-redirect vulnerabilities.
  - Logs outbound click telemetry in `outbound_clicks` table and issues an `HTTP 307` temporary redirect.

---

## 6. Phase 3: Complete Product Experience and Business Intelligence

Phase 3 introduces a responsive Next.js 14 frontend, dynamic comparison matrices, Indic voice playback, Moolya Pulse demand analytics, and the Tanu Action Bridge.

```
                              +---------------------------------------+
                              |         Next.js 14 Web Frontend       |
                              |         TypeScript + Tailwind CSS     |
                              +-------------------+-------------------+
                                                  |
                         +------------------------+------------------------+
                         |                        |                        |
                         v                        v                        v
             +-----------------------+  +-------------------+  +-----------------------+
             | Moolya Shopper (/)    |  | Compare (/compare)|  | Moolya Pulse (/pulse) |
             | - Voice Search (Gnani)|  | - Multi-merchant  |  | - Context A vs B      |
             | - Gemini Intent Editor|  |   price spread    |  | - Demand Radar gaps   |
             | - Live progress states|  | - Audio playback  |  | - Tanu Action Bridge  |
             +-----------------------+  +-------------------+  +-----------------------+
```

### Application Routes

- `/`: **Moolya Shopper** — Natural language search with Indic voice input (Gnani STT), live multi-stage progress (listening, transcribing, understanding, searching, comparing), intent confirmation & editing drawer, and verified product cards with safe merchant visit links.
- `/compare/[search_id]`: **Multi-Store Comparison Engine** — Same-product cross-store price table with highlighted lowest listed price, different-product cross-model value matrix, and "Why Moolya recommends this" expandable audit with live audio playback (Gnani TTS voice `Shivani`).
- `/pulse`: **Moolya Pulse™ Demand Intelligence** — Two strictly separated contexts:
  - **Context A**: Aggregated Moolya shopping intent across all users, categories, budget sweet spots, and buyer objections.
  - **Context B**: Connected seller storefront intelligence (catalog gaps, missing product attributes).
  - Prominent badge distinguishing live database aggregations from illustrative sample datasets.
  - **Demand Radar™**: Clustered unmet market gaps with one-click "Turn into Action Brief" generation.
- `/pulse/insights/[id]`: **Deep Dive Demand Intelligence** — In-depth breakdown of unmet customer demand, statistical confidence score, why current marketplace listings fail, and sample anonymized buyer query evidence.
- `/actions`: **Tanu Action Bridge** — Standardized commercial action briefs formatted for KartAI's Tanu seller agent (`prepared_for_tanu_handoff`). Supports operator review, approval, JSON payload copying, and JSON export.
- `/about`: **Architecture & Product Philosophy** — Deep explanation of Moolya's non-custodial, independent shopping intelligence principles and technical components.

---

## 7. Phase 4: UI Refinement, Brand Identity & Design System

Phase 4 elevates Moolya AI into a minimal, elegant, lavender-and-purple design language visually consistent with KartAI's ecosystem, while asserting its own distinctive brand identity.

### Palette & Typography
- **Primary Background**: `#FCFBFE`
- **Lavender Background**: `#F4EEFF`
- **Primary Purple**: `#7939EF`
- **Deep Purple**: `#5122B8`
- **Main Text**: `#171321`
- **Secondary Text**: `#777184`
- **Card Border**: `#E9E1F2`
- **Typography**: Manrope (clean medium-weight navigation, heavy display headings, -0.02em tracking).

### Component Enhancements
- **Floating Capsule Navigation Bar**: 1180px maximum width, rounded-full, with custom Moolya geometric wordmark, centered route pills, and purple `Start Searching` CTA.
- **Asymmetrical Hero & Interactive Voice Orb**:
  - Left card: **Moolya Voice Assistant** with reactive Orb responding to *Idle*, *Listening*, *Transcribing*, *Processing*, *Speaking*, and *Error* states with audio waveforms.
  - Right grid: 4 rounded feature preview cards (*Cross-store discovery*, *Real price comparison*, *Value intelligence*, *Indic voice support*).
- **Recommendation Badges**: Distinct `BEST FIT`, `LOWEST LISTED PRICE`, and `BEST VALUE` badges in small violet accents.
- **Same-Product Store Spread**: Expandable multi-merchant comparison table highlighting the lowest listed price with outbound redirect links.
- **Microinteractions**: Diffuse lavender card elevation shadows, smooth waveform animations during voice capture, and responsive mobile drawer navigation.

---

## 8. How to Run the Full Stack

### Backend (FastAPI)
```powershell
# From project root
uv run uvicorn moolya.main:app --reload --port 8000
```
- API Base URL: `http://localhost:8000`
- Swagger Documentation: `http://localhost:8000/docs`

### Frontend (Next.js)
```powershell
# From project root
cd frontend
npm run dev
```
- Frontend Web App: `http://localhost:3000`

---

## 9. Production Deployment (Vercel Frontend + Hosted API)

The frontend is deployed to Vercel. The FastAPI backend and PostgreSQL database must
be hosted separately; Vercel's frontend hosting does not run this API server or
provide persistent SQLite storage. For example, use Render for the API and Neon
for PostgreSQL.

### Deploy the API

1. Create a PostgreSQL database and copy its connection URL. Use a SQLAlchemy URL
   beginning with `postgresql+psycopg://`.
2. Create a Render **Web Service** from this GitHub repository, with the repository
   root as its root directory and Python 3.12 as the runtime.
3. Configure the service:
   - Build command: `pip install .`
   - Start command: `alembic upgrade head && uvicorn moolya.main:app --host 0.0.0.0 --port $PORT`
4. Add these environment variables in Render:
   - `DATABASE_URL`: the PostgreSQL URL from step 1.
   - `FRONTEND_ORIGINS`: `http://localhost:3000` while testing, then the exact
     deployed Vercel origin, e.g. `https://your-project.vercel.app`. Separate
     multiple origins with commas (include a custom domain here if applicable).
   - `GEMINI_API_KEY`: required for Gemini-powered intent extraction.
   - Optional provider credentials: `SERPAPI_API_KEY`, Amazon credentials,
     Flipkart credentials, and `GNANI_API_KEY_ID`.
5. After deployment, verify `https://<your-api-host>/health` returns a healthy
   response. Keep all credentials on the API service; never put them in Vercel
   `NEXT_PUBLIC_*` variables.

### Deploy the frontend

1. Import the same repository into Vercel and set **Root Directory** to `frontend`.
2. Add the environment variable `NEXT_PUBLIC_API_URL` with the deployed API base
   URL, e.g. `https://<your-api-host>` (no trailing slash).
3. Deploy or redeploy. This variable is embedded at build time, so redeploy after
   changing it.
4. Set `FRONTEND_ORIGINS` on the API service to the Vercel production origin and
   redeploy the API. Then test a shopper search and voice route from the deployed
   site. Browser voice capture requires HTTPS, which Vercel provides.

For Vercel preview deployments, add their exact `https://...vercel.app` origins
to `FRONTEND_ORIGINS` if previews need to call the API.

---

## 10. Verification & Test Suite Summary

Run the backend tests (55 tests currently pass):
```powershell
uv run pytest -v
```
Build and type-check the frontend:
```powershell
cd frontend; npm run build
```

The latest local run completed with all 55 backend tests passing. The frontend
production build is also verified with `npm run build`.
