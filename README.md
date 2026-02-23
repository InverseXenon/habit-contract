# 🎯 Better — Smart Habit Contract System

A full-stack habit accountability platform where users **stake real money** on their goals and **AI verifies their daily progress**. Built with Flask + React, featuring Stripe payments, a multi-provider AI pipeline (Gemini → Groq → OpenAI), and a finite state machine that governs the entire contract lifecycle.

---

## Why This Exists

Most habit apps rely on willpower alone. **Better** adds financial skin-in-the-game:  
1. You define a habit (e.g., "Code for 1 hour daily")  
2. You stake money (₹500–₹5000) via Stripe  
3. You log daily proof — **AI evaluates** if it's genuine  
4. Complete the contract → money refunded. Fail → money forfeited.  

The result: a system where behavioral psychology (loss aversion) meets software engineering (state machines, validation layers, AI pipelines).

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend (Vite)                 │
│  Pages: Home · Create · Detail · Admin                  │
│  API Client → fetch wrapper for all backend calls       │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/JSON
┌────────────────────▼────────────────────────────────────┐
│                   Flask Backend (API)                    │
│                                                         │
│  Routes (thin HTTP) → Schemas (Pydantic) → Services     │
│                                              │          │
│                         ┌────────────────────┤          │
│                         ▼                    ▼          │
│                    AI Service          SQLAlchemy Models │
│              (Gemini/Groq/OpenAI)       (SQLite DB)     │
│                         │                               │
│                    Stripe API                            │
└─────────────────────────────────────────────────────────┘
```

**Strict separation of concerns:**
- **Routes** contain zero business logic — they only parse HTTP and delegate
- **Schemas** (Pydantic v2) validate every input before it touches a service
- **Services** own all business rules — state transitions, log guards, AI calls
- **Models** are pure persistence — no validation, no logic

---

## Key Technical Decisions

### 1. Finite State Machine for Contract Lifecycle
```
DRAFT ──activate──→ ACTIVE ──evaluate──→ COMPLETED ✅
  │                   │                   FAILED ❌
  └──cancel──→ CANCELLED ←──cancel────────┘
```
Every state transition is **explicitly guarded** in `contract_service.py` via `_assert_transition()`. Invalid transitions raise `InvalidStateTransition` (HTTP 400). ACTIVE contracts are **immutable** — no edits allowed after activation.

### 2. Multi-Provider AI Fallback Chain
```
Gemini 1.5 Flash 8B (Primary)
    ↓ fails?
Groq Llama 3.1 8B (Fast fallback)
    ↓ fails?  
OpenAI GPT-4o-mini (Secondary)
    ↓ fails?
Smart Mock (keyword-based local heuristic)
```
The system **never crashes** due to AI failure. If all providers are down, intelligent mock responses kick in based on keyword matching. This is configured via `AI_MOCK_MODE` in `config.py`.

### 3. AI Proof Verification with Auto-Decisions
When a user logs daily proof, AI evaluates it against 4 criteria:
- **Specificity**: Concrete details (times, quantities)?
- **Relevance**: Related to the claimed habit?
- **Effort**: Real work or vague/generic text?
- **Red flags**: Copy-paste, nonsensical, or fake?

Results influence verification status:
| AI Assessment | Confidence | Action |
|---|---|---|
| `valid` | ≥ 65% | Auto-approved ✅ |
| `rejected` | any | Auto-rejected ❌ |
| `suspicious` | any | Flagged for admin review ⚠️ |

### 4. Stripe Payment Integration
- Stripe Checkout Sessions handle the payment flow
- Payments are verified server-side before activating contracts
- On completion: refund. On failure: forfeit.
- RBI compliance for Indian payment regulations

### 5. Custom Error Hierarchy
```python
AppError (base, 500)
├── ContractNotFound (404)
├── InvalidStateTransition (400)
├── ContractImmutableError (400)
├── LogValidationError (400)
├── DuplicateLogError (409)
└── AIServiceError (502)
```
Every error class maps to an HTTP status code. Flask's `register_error_handlers()` catches all `AppError` subclasses and returns consistent JSON responses.

### 6. Log Validation Guards (4 Rules)
Every log submission passes through 4 guards in `log_service.py`:
1. Contract must be **ACTIVE**
2. Date cannot be in the **future**
3. Date must be within the **contract period**
4. No **duplicate** logs for the same day

---

## Folder Structure

```
Better/
├── README.md                  # This file
├── WALKTHROUGH.md             # 10-15 min presentation script
├── AI_GUIDANCE.md             # How AI was used to build this project
│
├── ai-guidance/               # AI governance docs
│   ├── rules.md               # What AI can/cannot do in the system
│   └── prompts.md             # Version-controlled prompt templates
│
├── backend/                   # Flask API server
│   ├── run.py                 # Entry point
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # API keys (not committed)
│   ├── app/
│   │   ├── __init__.py        # Flask factory (create_app)
│   │   ├── config.py          # Dev/Prod/Test configs
│   │   ├── models/
│   │   │   ├── contract.py    # HabitContract + ContractStatus enum
│   │   │   └── log.py         # HabitLog model
│   │   ├── schemas/
│   │   │   ├── contract.py    # Pydantic v2 validation schemas
│   │   │   └── log.py         # Log input validation
│   │   ├── services/
│   │   │   ├── contract_service.py  # State machine + Stripe + evaluation
│   │   │   ├── log_service.py       # 4 validation guards + AI pre-check
│   │   │   ├── ai_service.py        # Multi-provider AI pipeline
│   │   │   └── admin_service.py     # Admin verification logic
│   │   ├── routes/
│   │   │   ├── contracts.py   # Contract CRUD endpoints
│   │   │   ├── logs.py        # Log submission endpoints
│   │   │   ├── ai.py          # AI recommendation + risk endpoints
│   │   │   └── admin.py       # Admin dashboard endpoints
│   │   └── utils/
│   │       ├── errors.py      # Custom exception hierarchy
│   │       └── logger.py      # Structured logging setup
│   └── tests/
│       ├── conftest.py        # Test fixtures (in-memory DB)
│       ├── test_contract_service.py
│       ├── test_log_service.py
│       ├── test_schemas.py
│       └── test_ai_service.py
│
└── habit-app/                 # Vite + React frontend
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx           # React entry point
        ├── App.jsx            # Router + Navbar
        ├── index.css          # Full design system (Obsidian Crimson theme)
        ├── api/
        │   └── client.js      # Centralized API wrapper
        ├── components/
        │   ├── RiskPanel.jsx   # AI risk analysis display
        │   └── StatusBadge.jsx # Contract status badges
        └── pages/
            ├── HomePage.jsx           # Dashboard + habit cards
            ├── CreateContractPage.jsx # New habit wizard + AI suggestions
            ├── ContractDetailPage.jsx # Detail view + log submission + payment
            └── AdminDashboard.jsx     # Admin login gate + log verification
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- (Optional) Gemini/Groq/OpenAI API key for live AI

### Backend

```powershell
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env to add your API keys (optional — app works in mock mode without them)

# Start server
python run.py
# → http://localhost:5000
```

### Frontend

```powershell
cd habit-app

# Install dependencies
npm install

# Start dev server
npm run dev
# → http://localhost:5173
```

### Admin Dashboard
Navigate to `/admin` and log in with:
- **ID**: `admin@123`
- **Password**: `password`

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/contracts` | Create contract (DRAFT) |
| `GET` | `/api/contracts` | List all contracts |
| `GET` | `/api/contracts/<id>` | Get contract + summary |
| `PATCH` | `/api/contracts/<id>` | Update (DRAFT only) |
| `PATCH` | `/api/contracts/<id>/activate` | DRAFT → ACTIVE |
| `PATCH` | `/api/contracts/<id>/cancel` | Cancel contract |
| `DELETE` | `/api/contracts/<id>` | Delete contract |
| `POST` | `/api/contracts/<id>/stripe-session` | Create Stripe checkout |
| `GET` | `/api/contracts/<id>/verify-payment` | Verify Stripe payment |
| `POST` | `/api/contracts/<id>/logs` | Add daily log (AI-verified) |
| `GET` | `/api/contracts/<id>/logs` | List logs |
| `POST` | `/api/ai/recommend` | AI habit suggestion |
| `POST` | `/api/ai/risk` | AI risk analysis |
| `GET` | `/api/admin/stats` | Admin stats |
| `GET` | `/api/admin/pending-logs` | Pending verifications |
| `POST` | `/api/admin/logs/<id>/verify` | Approve/reject log |

---

## AI Integration

The system uses AI for three roles:

| Role | What It Does | Trigger |
|------|-------------|---------|
| **Recommendation** | Suggests optimized habit plans from user goals | Create page "Optimize with AI" |
| **Risk Analysis** | Evaluates how realistic a habit plan is | Detail page "Run Analysis" |
| **Proof Verification** | Checks if daily proof is genuine or fake | Automatic on log submission |

### Reliability Strategy
- **Multi-provider fallback**: Gemini → Groq → OpenAI → Smart Mock
- **Never crashes**: AI failures are caught and mocked gracefully
- **All AI output is validated**: JSON parsing + schema checks before use
- **AI cannot modify state**: Read-only access to contract data (see `ai-guidance/rules.md`)

---

## Running Tests

```powershell
cd backend
python -m pytest tests/ -v
```

Tests cover: contract state machine, log validation guards, schema validation, and AI service fallbacks.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, Vite 7, React Router 7 |
| Styling | Vanilla CSS (Obsidian Crimson design system) |
| Backend | Flask 3, Flask-SQLAlchemy, Flask-CORS |
| Validation | Pydantic v2 |
| Database | SQLite (dev), easily swappable |
| AI | Google Gemini, Groq, OpenAI |
| Payments | Stripe Checkout |
| Testing | Pytest |

---

## Risks & Limitations

| Risk | Mitigation |
|------|-----------|
| AI hallucination in recommendations | Output validated by Pydantic; mock fallback available |
| AI proof verification gaming | Admin override available; confidence threshold for auto-approve |
| Stripe payment failures | Server-side verification; contract stays DRAFT until confirmed |
| Single-user system | No auth — designed as personal accountability tool |
| SQLite in production | Swap `DATABASE_URL` to PostgreSQL for scale |

---

## Extension Approach

The system is designed for extension:
- **New AI provider**: Add a `_call_<provider>()` function in `ai_service.py` and append to the fallback chain
- **New habit types**: Add fields to `HabitContract` model and `ContractCreateSchema`
- **Multi-user auth**: Add a User model and foreign keys to contracts
- **Mobile app**: API is already RESTful — wrap with React Native
- **Webhooks**: Stripe webhook endpoint exists for real-time payment updates
