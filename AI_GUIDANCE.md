# 🤖 AI Guidance & Agent Usage Documentation

This document explains how AI was used in the development of this project, including agent-level guidance, prompting strategies, and governance rules.

---

## Part 1: AI in the Product (Runtime AI)

The system uses AI at runtime for three functions. Each has its own prompt template, validation layer, and fallback strategy.

### Three AI Roles

| # | Role | Endpoint | Provider Chain | Prompt Location |
|---|------|----------|---------------|-----------------|
| 1 | **Habit Recommendation** | `POST /api/ai/recommend` | Gemini → Groq → OpenAI → Mock | `ai_service.py:get_habit_recommendation()` |
| 2 | **Risk Analysis** | `POST /api/ai/risk` | Gemini → Groq → OpenAI → Mock | `ai_service.py:analyze_contract_risk()` |
| 3 | **Proof Verification** | Auto-triggered on log | Gemini → Groq → OpenAI → Heuristic | `ai_service.py:validate_proof()` |

### Prompt Design Principles

1. **Role-first**: Every prompt starts with "You are a [role]" to set context
2. **Structured output**: Every prompt asks for JSON-only responses with an explicit schema
3. **Criteria-driven**: Proof verification checks 4 specific criteria (specificity, relevance, effort, red flags) — not a vague "is this good?"
4. **Anti-jargon**: Recommendation prompts explicitly say "Do NOT use corporate jargon or buzzwords"
5. **Habit-specific**: Risk analysis mentions the exact habit title, frequency, and duration — no generic advice

### Safety & Governance

All governance rules are documented in `ai-guidance/rules.md`. Key constraints:

| Rule | Enforcement |
|------|-------------|
| AI cannot modify contract state | State transitions only in `contract_service._assert_transition()` |
| AI cannot bypass validation | All input goes through Pydantic schemas |
| AI cannot alter database schema | Migrations are manual |
| AI cannot access secrets | Prompts contain only structured metadata |
| All AI output is validated | `_parse_json_from_response()` strips markdown, parses JSON safely |
| AI response schema is checked | `risk_level` must be LOW/MEDIUM/HIGH, `assessment` must be valid/suspicious/rejected |

### Fallback Strategy

```
Live AI Provider (Gemini/Groq/OpenAI)
    ↓ fails (rate limit, error, timeout)
Smart Mock Response
    - Recommendations: keyword-matched to 7 habit categories
    - Risk: frequency-based heuristic (≥6 = HIGH, ≥4 = MEDIUM, else LOW)
    - Proof: word-count + lazy-phrase detection
```

The system enters mock mode automatically if no API keys are configured (`AI_MOCK_MODE` in `config.py`).

---

## Part 2: AI in Development (Build-Time AI)

AI agents were used during development for the following tasks:

### What AI Agents Did
- **Architecture decisions**: Designed the layered service pattern and state machine
- **Code generation**: Frontend pages, CSS design system, API client, error hierarchy
- **Debugging**: Fixed CORS issues, React hook order violations, Stripe parameter errors
- **UI/UX**: Created the "Obsidian Crimson" theme, responsive layouts, micro-animations
- **Prompt engineering**: Iteratively refined all three AI prompts (recommendation, risk, proof)
- **Testing**: Helped write service-layer unit tests

### What AI Agents Did NOT Do
- Did not make unsupervised database migrations
- Did not deploy or configure production infrastructure
- Did not store or handle real API keys
- Did not make decisions about business logic without human review

### Prompting Rules for AI Agents

When using AI agents to develop code for this project, the following rules were applied:

1. **Services own logic**: AI was instructed to never put business logic in routes or models
2. **Explicit guards**: Every validation rule was implemented as an explicit `if` check with a named exception, not implicit logic
3. **No magic**: AI was told to avoid decorators, metaclasses, or patterns that obscure the flow
4. **Test what matters**: Tests cover state transitions and validation guards — not HTTP parsing or UI rendering
5. **Fail gracefully**: Every external call (AI, Stripe) is wrapped in try/catch with a fallback

### Coding Standards Enforced

```
Backend:
- Flask factory pattern (create_app)
- Pydantic v2 for all input validation
- Type hints on all service function signatures
- Custom exception hierarchy with HTTP status codes
- Structured logging via setup_logger()

Frontend:
- Functional components only (no class components)
- Centralized API client (no fetch calls in components)
- CSS variables for theming (no inline color values)
- React Router for all navigation
```

---

## Part 3: File Index

### AI Governance Files
| File | Purpose |
|------|---------|
| `ai-guidance/rules.md` | What AI can and cannot do in the system at runtime |
| `ai-guidance/prompts.md` | Version-controlled prompt templates (pre-upgrade versions) |
| `AI_GUIDANCE.md` | This file — documents AI usage in both product and development |

### AI-Related Source Code
| File | Purpose |
|------|---------|
| `backend/app/services/ai_service.py` | Multi-provider AI pipeline with 3 roles |
| `backend/app/services/log_service.py` | AI proof pre-check with auto-approve/reject logic |
| `backend/app/config.py` | `AI_MOCK_MODE` configuration |
| `backend/app/utils/errors.py` | `AIServiceError` (HTTP 502) |
| `habit-app/src/components/RiskPanel.jsx` | AI risk analysis UI component |
| `habit-app/src/pages/CreateContractPage.jsx` | AI recommendation integration |

---

## Part 4: Known Limitations & Future Improvements

| Limitation | Improvement Path |
|------------|-----------------|
| Hardcoded admin credentials | Move to environment variables or JWT-based auth |
| AI confidence threshold is fixed (65%) | Make configurable per habit type |
| Proof verification is text-only | Add image analysis via Gemini Vision |
| No prompt versioning in code | Add prompt version tracking for A/B testing |
| Mock responses are static | Add randomization to mock responses for realism |
