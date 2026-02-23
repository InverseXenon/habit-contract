# 🎥 Video Walkthrough Script (10–15 minutes)

Use this as your presentation script. Each section has talking points and what to show on screen.

---

## 1. Introduction (1 min)

**Show**: The app running in the browser (Home page)

> "This is **Better** — a full-stack habit accountability system. The core idea is simple: users stake real money on their habits, log daily proof, and AI verifies whether they actually did the work. Complete your contract, your money is refunded. Fail, and it's forfeited."
>
> "It's built with Flask and React, uses Stripe for payments, and has a multi-provider AI pipeline that never crashes."

---

## 2. Architecture & Folder Structure (2–3 min)

**Show**: Folder structure in VS Code sidebar, then the architecture diagram from README.md

> "The project follows a clean **layered architecture**. Let me walk through it:"
>
> "**Routes** are thin HTTP handlers — they literally just parse the request and call a service. Zero business logic.  
> **Schemas** use Pydantic v2 to validate every input before it touches a service.  
> **Services** own all the business rules — the state machine, log validation, AI calls, payment verification.  
> **Models** are pure SQLAlchemy — just column definitions and a `to_dict()` method."
>
> "This separation means I can test each layer independently. The backend has tests for services, schemas, and AI — all running against an in-memory SQLite database."

**Key files to show:**
- `backend/app/__init__.py` — Flask factory pattern
- `backend/app/config.py` — Dev/Prod/Test configs, `AI_MOCK_MODE` logic
- `habit-app/src/api/client.js` — Centralized API wrapper

---

## 3. The State Machine (2 min)

**Show**: `contract_service.py`, specifically `ALLOWED_TRANSITIONS` and `_assert_transition()`

> "The heart of the system is a finite state machine. A contract goes through: DRAFT → ACTIVE → COMPLETED or FAILED. You can also cancel from DRAFT or ACTIVE."
>
> "Every state transition is **explicitly guarded**. There's a dictionary called `ALLOWED_TRANSITIONS` that maps every state to its valid next states. If you try an invalid move — say, editing an ACTIVE contract or activating a COMPLETED one — the system raises `InvalidStateTransition` with a 400 status code."
>
> "The key design decision here: ACTIVE contracts are **immutable**. Once you activate and stake money, you can't change the terms. This prevents gaming the system."

**Show**: `utils/errors.py` — the custom exception hierarchy

> "I built a custom error hierarchy — every error maps to an HTTP status code. `ContractNotFound` is 404, `DuplicateLogError` is 409, `AIServiceError` is 502. Flask catches all of these globally and returns consistent JSON."

---

## 4. Log Validation & AI Proof Checking (2 min)

**Show**: `log_service.py` — the 4 guards, then the AI pre-check section

> "When a user submits a daily log, it goes through 4 validation guards:  
> 1. The contract must be ACTIVE  
> 2. The date can't be in the future  
> 3. The date must be within the contract period  
> 4. No duplicates — one log per day"
>
> "After validation, the system triggers an AI pre-check. The AI examines the proof against 4 criteria: specificity, relevance, effort, and red flags."
>
> "Here's where it gets interesting — the AI's judgment **directly influences** the verification status. If the AI says 'valid' with high confidence, the log is auto-approved. If it says 'rejected,' it's auto-rejected. If it's suspicious or low confidence, it stays pending for admin review."

---

## 5. AI Pipeline & Reliability (2 min)

**Show**: `ai_service.py` — the fallback chain, `_call_gemini()`, `_call_groq()`, `_call_openai()`

> "AI is critical to the system, so reliability was my top priority. I built a **multi-provider fallback chain**: Gemini first, then Groq, then OpenAI, then a smart mock."
>
> "Each provider call is wrapped in error handling. If Gemini hits a rate limit, we silently fall through to Groq. If Groq is down, we try OpenAI. If everything fails, we use a keyword-based mock that gives reasonable responses."
>
> "The mock isn't random — it uses keyword mapping. If your goal mentions 'coding' or 'leetcode,' it returns a coding-specific suggestion. This means the app **always works**, even with no API keys."

> "One important design rule: AI has **read-only access**. It can analyze data and suggest things, but it can never modify contract state, bypass validation, or touch the database directly. That's all documented in `ai-guidance/rules.md`."

**Show briefly**: `ai-guidance/rules.md`

---

## 6. Stripe Payment Flow (1–2 min)

**Show**: `contract_service.py` → `get_stripe_session()` and `verify_payment()`

> "For the payment flow, I use Stripe Checkout Sessions. When a user creates a contract with a stake, they're redirected to Stripe's hosted checkout page."
>
> "The key decision here: the contract stays in DRAFT until payment is **verified server-side**. We don't trust the client redirect — we call `stripe.checkout.Session.retrieve()` on the backend and check that `payment_status == 'paid'`. Only then do we mark the contract as paid and allow activation."
>
> "On contract completion, the system marks the payment as 'refunded.' On failure, it's marked as 'forfeited.' In production, you'd trigger actual Stripe refunds here."

---

## 7. Frontend Architecture (1–2 min)

**Show**: `App.jsx` for routing, then quickly show `HomePage.jsx` and `ContractDetailPage.jsx`

> "The frontend is a Vite + React app. It's intentionally simple — 4 pages, 2 components, one centralized API client."
>
> "The API client in `client.js` is a thin `fetch` wrapper. Every backend call goes through it, which means consistent error handling and a single place to configure the base URL."
>
> "For styling I used vanilla CSS with a custom design system — CSS variables for colors, spacing, and gradients. I call it the 'Obsidian Crimson' theme. No framework dependency, full control."

**Show**: `index.css` — the CSS variables at the top

> "The admin dashboard has a simple login gate using `sessionStorage`. It's deliberately simple — this is a personal tool, not a multi-tenant SaaS."

---

## 8. Testing Strategy (1 min)

**Show**: Run `python -m pytest tests/ -v` in the terminal

> "I have unit tests covering the critical paths: contract state machine transitions, log validation guards, schema validation edge cases, and AI service fallback behavior."
>
> "All tests use an in-memory SQLite database via a `conftest.py` fixture. They test the **service layer directly**, not through HTTP, which keeps them fast and focused."

---

## 9. Risks & How I'd Extend It (1 min)

> "Some honest risks:  
> - **AI gaming**: Users could craft proof that fools the AI. Mitigation: admin override and confidence thresholds.  
> - **Single user**: No authentication. Extension: add a User model with foreign keys.  
> - **SQLite**: Fine for dev, but I'd swap to PostgreSQL via the `DATABASE_URL` config for production."
>
> "Extending is straightforward:  
> - New AI provider? Add a `_call_<name>()` function and append to the chain.  
> - Multi-user? Add a User model, JWT auth middleware.  
> - Mobile? The API is already RESTful — wrap with React Native."

---

## 10. Demo Flow (2 min)

**Show the app live:**

1. **Home page** — Show the dashboard with stats
2. **Create a habit** — Type a goal, click "Optimize with AI," show the suggestion
3. **Set stake and dates** — Show the plan summary
4. **Contract detail** — Show the status badge, payment portal
5. **Log proof** — Submit a detailed log, show the AI auto-approval
6. **Log lazy proof** — Submit "done," show it getting flagged
7. **Admin dashboard** — Log in, show pending logs, approve/reject
8. **Risk analysis** — Click "Run Analysis" on the detail page

> "That's it — a full-stack system with domain-driven design, AI reliability, and financial accountability. Thanks!"
