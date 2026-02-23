# AI Governance Rules

This document defines the **engineering authority over AI** in this system.
Any AI-generated code or AI-assisted change MUST comply with these rules.

---

## What AI IS Allowed To Do

✅ Suggest habit titles, descriptions, and frequency values  
✅ Analyze contract data and return a risk level with reasoning  
✅ Help users brainstorm better habit structures  
✅ Return structured JSON responses that go through Pydantic validation  

---

## What AI Is NEVER Allowed To Do

### 1. Bypass Validation
❌ AI must NEVER return data that skips schema validation.  
All AI output passes through Pydantic schemas before being used.  
No raw AI text goes into the database.

### 2. Modify State
❌ AI must NEVER change a contract's status.  
State transitions (DRAFT → ACTIVE → COMPLETED/FAILED/CANCELLED) are  
exclusively controlled by `ContractService` with explicit guard functions.  
AI has **read-only** access to contract data.

### 3. Change Database Schema
❌ AI must NEVER alter, suggest, or automatically apply database migrations.  
All schema changes are reviewed and applied manually by engineers.

### 4. Override Business Rules
❌ AI must NEVER override domain rules such as:  
- "Logs cannot be added outside the contract period"  
- "Future logs are not allowed"  
- "ACTIVE contracts cannot be edited"  
These rules live in `LogService` and `ContractService` and are immutable.

### 5. Access Credentials or Secrets
❌ AI prompts must NEVER include API keys, passwords, or PII.  
Prompt templates contain only structured contract metadata.

---

## Enforcement Mechanism

| Rule | Enforced By |
|------|-------------|
| Validation | Pydantic schemas (always applied before DB write) |
| State control | `_assert_transition()` in ContractService |
| Immutability | `ContractImmutableError` raised on edit attempt |
| Log rules | 4 explicit guards in LogService |
| Prompt safety | Structured prompts in `prompts.md` (no user secrets) |

---

## Incident Response

If AI returns an unexpected or invalid response:
1. The Pydantic validator rejects it and raises `AIServiceError`
2. Flask error handler returns HTTP 502 with a safe error message
3. The system falls back gracefully — no state is corrupted
4. Log the raw AI response for audit in server logs
