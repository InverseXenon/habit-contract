"""
AI Service — Multi-Provider Integration (Gemini + Groq + OpenAI)

Roles:
  1. Habit recommendation from user goal text
  2. Contract risk analysis

Reliability Strategy: 
  Gemini-1.5-Flash-8B (Primary) -> Groq Llama-3 (High Speed Fallback) -> OpenAI GPT-4o-mini (Secondary) -> Smart Mock (Final)
"""
import json
import re
from typing import Optional

from app.utils.errors import AIServiceError
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


def _get_gemini_client():
    """Lazy import + init of Gemini client."""
    import google.generativeai as genai
    from flask import current_app
    api_key = current_app.config.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-1.5-flash-8b")


def _get_groq_client():
    """Lazy import + init of Groq client."""
    try:
        from groq import Groq
        from flask import current_app
        api_key = current_app.config.get("GROQ_API_KEY", "")
        if not api_key:
            return None
        return Groq(api_key=api_key)
    except ImportError:
        logger.warning("Groq library not installed, fallback disabled.")
        return None


def _get_openai_client():
    """Lazy import + init of OpenAI client."""
    try:
        from openai import OpenAI
        from flask import current_app
        api_key = current_app.config.get("OPENAI_API_KEY", "")
        if not api_key:
            return None
        return OpenAI(api_key=api_key)
    except ImportError:
        logger.warning("OpenAI library not installed, fallback disabled.")
        return None


def _parse_json_from_response(text: str) -> dict:
    """Robustly extract JSON from AI response text."""
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?", "", text).replace("```", "").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse AI JSON response: {e}. Raw: {text[:300]}")
        raise AIServiceError("AI returned an unparseable response. Try again.")


# ─── Smart Mock Responses (used when AI providers are unavailable) ────────

MOCK_RECOMMENDATIONS = {
    "fitness": {
        "title": "Daily Workout Habit",
        "frequency": 4,
        "description": "30-minute workout focusing on cardio and strength training. Consistent exercise builds long-term health and mental resilience.",
    },
    "coding": {
        "title": "Daily Coding Practice",
        "frequency": 5,
        "description": "Solve algorithmic problems and practice coding skills daily. Consistent practice builds pattern recognition and problem-solving speed.",
    },
    "reading": {
        "title": "Daily Reading Habit",
        "frequency": 6,
        "description": "Read for at least 20 minutes each day across books, articles, or documentation. Consistent reading expands knowledge and sharpens focus.",
    },
    "sleep": {
        "title": "Consistent Sleep Schedule",
        "frequency": 7,
        "description": "Go to bed and wake up at the same time every day, including weekends. A stable sleep schedule is the foundation of all other healthy habits.",
    },
    "nutrition": {
        "title": "Healthy Eating Habit",
        "frequency": 6,
        "description": "Prepare and eat at least one nutritious home-cooked meal per day. Good nutrition fuels focus, energy, and long-term wellbeing.",
    },
    "gaming": {
        "title": "Strategic Gaming Session",
        "frequency": 7,
        "description": "Allocate a specific window for gaming to ensure it doesn't bleed into sleep or work. Focus on skill-building and social coordination within your sessions.",
    },
    "default": {
        "title": "Daily Productive Hour",
        "frequency": 5,
        "description": "Dedicate one focused hour per day to your most important goal. Consistent daily effort compounds into extraordinary long-term results.",
    },
}

MOCK_RISK = {
    "risk_level": "MEDIUM",
    "reason": (
        "The frequency target is moderate. Ensure you have buffer time in your weekly "
        "schedule and a contingency plan for busy days."
    ),
}

# Keyword → mock category mapping
_GOAL_KEYWORDS = {
    "fitness": ["fit", "gym", "workout", "exercise", "run", "jog", "walk", "sport", "cardio", "strength", "health"],
    "coding":  ["code", "coding", "leetcode", "program", "algorithm", "software", "dev", "python",
                "javascript", "typescript", "java", "c++", "hack", "tech", "cs", "computer"],
    "reading": ["read", "learn", "study", "book", "paper", "article", "knowledge", "course"],
    "sleep":   ["sleep", "rest", "bed", "wake", "meditat", "mindful", "calm", "breath", "journal"],
    "nutrition": ["eat", "food", "diet", "nutrition", "cook", "meal", "water", "drink", "veg"],
    "gaming": ["game", "play", "bgmi", "pubg", "console", "pc", "stream", "online", "level"],
}


def _pick_mock(goal: str) -> dict:
    """Return the most relevant mock recommendation based on goal keywords."""
    goal_lower = goal.lower()
    for category, keywords in _GOAL_KEYWORDS.items():
        if any(kw in goal_lower for kw in keywords):
            return MOCK_RECOMMENDATIONS[category]
    return MOCK_RECOMMENDATIONS["default"]


# ─── AI Service Functions ───────────────────────────────────────────────────

def _call_gemini(prompt: str) -> Optional[dict]:
    """Internal helper for Gemini calls."""
    try:
        model = _get_gemini_client()
        if not model: return None
        response = model.generate_content(prompt)
        return _parse_json_from_response(response.text)
    except Exception as e:
        err = str(e)
        if any(x in err.lower() for x in ["429", "quota", "rate", "limit"]):
            logger.warning("Gemini quota hit.")
            return None
        logger.error(f"Gemini error: {e}")
        return None


def _call_groq(prompt: str) -> Optional[dict]:
    """Internal helper for Groq calls."""
    try:
        client = _get_groq_client()
        if not client: return None
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "system", "content": "You are a helpful habit coach. Respond ONLY with valid JSON."},
                     {"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return _parse_json_from_response(response.choices[0].message.content)
    except Exception as e:
        err = str(e)
        if any(x in err.lower() for x in ["429", "quota", "rate", "limit"]):
            logger.warning("Groq quota hit.")
            return None
        logger.error(f"Groq error: {e}")
        return None


def _call_openai(prompt: str) -> Optional[dict]:
    """Internal helper for OpenAI calls."""
    try:
        client = _get_openai_client()
        if not client: return None
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are a helpful habit coach."},
                     {"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return _parse_json_from_response(response.choices[0].message.content)
    except Exception as e:
        err = str(e)
        if any(x in err.lower() for x in ["429", "quota", "rate", "limit"]):
            logger.warning("OpenAI quota hit.")
            return None
        logger.error(f"OpenAI error: {e}")
        return None


def get_habit_recommendation(goal: str) -> dict:
    """
    Role 1: Given a user's goal text, return a structured habit contract suggestion.
    """
    from flask import current_app

    if current_app.config.get("AI_MOCK_MODE"):
        return _pick_mock(goal)

    prompt = f"""You are a habit-building coach. A user wants to build this habit: "{goal}"

Suggest ONE specific, actionable daily habit for them.
The title should be concise (3-6 words).
The description should be 2-3 sentences written in a friendly, clear tone. Tell them:
- Exactly what to do each day
- A realistic time commitment
- One motivating reason why this works

Do NOT use corporate jargon, buzzwords, or overly formal language. Write like a helpful friend.

Respond ONLY with valid JSON:
{{
  "title": "Short habit name",
  "frequency": <integer 3-7>,
  "description": "Your clear, friendly description here."
}}"""
    # Fallback Chain: Gemini -> Groq -> OpenAI -> Smart Mock
    for caller, name in [(_call_gemini, "Gemini"), (_call_groq, "Groq"), (_call_openai, "OpenAI")]:
        result = caller(prompt)
        if result:
            logger.info(f"{name} recommendation successful.")
            return result

    logger.warning("All AI providers failed. Using smart mock.")
    return _pick_mock(goal)


def analyze_contract_risk(contract_data: dict) -> dict:
    """
    Role 2: Analyze a contract's realism and return a risk assessment.
    """
    from flask import current_app
    from datetime import datetime

    title = contract_data.get("title", "Unnamed habit")
    freq = contract_data.get("required_frequency_per_week", "?")
    start = contract_data.get("start_date", "?")
    end = contract_data.get("end_date", "?")

    # Calculate duration for the prompt
    duration_info = ""
    try:
        s = datetime.strptime(start, "%Y-%m-%d")
        e = datetime.strptime(end, "%Y-%m-%d")
        days = (e - s).days
        weeks = days // 7
        total_sessions = weeks * int(freq) if isinstance(freq, int) else "unknown"
        duration_info = f"Duration: {days} days ({weeks} weeks), Total sessions required: {total_sessions}"
    except Exception:
        duration_info = f"Duration: {start} to {end}"

    if current_app.config.get("AI_MOCK_MODE"):
        if isinstance(freq, int) and freq >= 6:
            return {
                "risk_level": "HIGH",
                "reason": f"Doing '{title}' {freq} days per week is very demanding. Most people burn out at this intensity within 2-3 weeks.",
                "tips": ["Start with 4 days/week and increase gradually", "Schedule rest days to prevent burnout", "Have a backup plan for busy days"]
            }
        elif isinstance(freq, int) and freq >= 4:
            return {
                "risk_level": "MEDIUM",
                "reason": f"'{title}' at {freq} days/week is achievable but requires consistent effort. The key challenge will be maintaining momentum during weeks when life gets busy.",
                "tips": ["Block specific times in your calendar", "Prepare for your lowest-energy days", "Track streaks to stay motivated"]
            }
        return {
            "risk_level": "LOW",
            "reason": f"'{title}' at {freq} days/week is very sustainable. This is a great starting point — you'll likely complete this without much trouble.",
            "tips": ["Consider increasing frequency once you build momentum"]
        }

    prompt = f"""You are a behavioral psychology expert analyzing habit plans.

Habit: "{title}"
Frequency: {freq} days per week
{duration_info}

Give an honest, realistic assessment of how likely this person is to succeed.
Consider:
- Is the frequency realistic for this type of habit?
- Is the duration too long or too short?
- What are the common failure points for this specific habit?

Be specific to THIS habit — don't give generic advice.

Respond ONLY with valid JSON:
{{
  "risk_level": "LOW" or "MEDIUM" or "HIGH",
  "reason": "2-3 sentences of specific, honest analysis for this exact habit.",
  "tips": ["tip 1", "tip 2", "tip 3"]
}}"""
    # Fallback Chain: Gemini -> Groq -> OpenAI -> Smart Mock
    for caller, name in [(_call_gemini, "Gemini"), (_call_groq, "Groq"), (_call_openai, "OpenAI")]:
        result = caller(prompt)
        if result:
            if result.get("risk_level") not in ("LOW", "MEDIUM", "HIGH"):
                result["risk_level"] = "MEDIUM"
            if "tips" not in result or not isinstance(result.get("tips"), list):
                result["tips"] = []
            logger.info(f"{name} risk analysis successful.")
            return result

    logger.warning("All AI providers failed for risk analysis. Using smart mock.")
    if isinstance(freq, int) and freq >= 6:
        return {
            "risk_level": "HIGH",
            "reason": f"Doing '{title}' {freq} days/week is very demanding. Most people struggle to maintain this intensity.",
            "tips": ["Start lower and build up gradually"]
        }
    return {
        "risk_level": "MEDIUM",
        "reason": f"'{title}' at {freq} days/week is achievable but will require consistent effort. Plan for off days.",
        "tips": ["Schedule specific times for your habit", "Track your progress daily"]
    }


def validate_proof(habit_title: str, proof_text: str) -> dict:
    """
    Role 3: Analyze human-submitted proof and provide a preliminary judgment.
    Returns: {assessment: 'valid'|'suspicious'|'rejected', reason: '...', confidence: 0-100}
    """
    from flask import current_app

    if not proof_text or len(proof_text.strip()) == 0:
        return {"assessment": "rejected", "reason": "No proof text was provided.", "confidence": 100}

    proof_stripped = proof_text.strip()

    if current_app.config.get("AI_MOCK_MODE"):
        # Smarter local heuristic
        word_count = len(proof_stripped.split())
        if word_count < 5:
            return {"assessment": "suspicious", "reason": "Proof is very brief — only a few words. Please describe what you actually did.", "confidence": 70}
        if word_count < 10:
            return {"assessment": "suspicious", "reason": "Proof is short. Adding specific details (what, how long, what you learned) would make it more convincing.", "confidence": 55}
        # Check for lazy/generic proof
        lazy_phrases = ["done", "did it", "completed", "yes", "finished", "ok", "okay"]
        if proof_stripped.lower() in lazy_phrases:
            return {"assessment": "rejected", "reason": "This looks like a placeholder, not real proof. Describe specifically what you did.", "confidence": 85}
        return {"assessment": "valid", "reason": "Proof contains enough detail to be plausible.", "confidence": 60}

    prompt = f"""You are reviewing proof that someone completed their daily habit.

Habit they claim to have done: "{habit_title}"
Proof they submitted: "{proof_stripped}"

Your job is to assess whether this proof is genuine. Check for:
1. SPECIFICITY: Does the proof mention concrete details (times, quantities, what was done)?
2. RELEVANCE: Does the proof actually relate to the habit "{habit_title}"?
3. EFFORT: Does it sound like real work was done, or is it vague/generic?
4. RED FLAGS: Is it copy-pasted, nonsensical, or clearly fake?

Be fair but honest. Short proof isn't automatically bad if it's specific.
Generic text like "I did it" or "completed" without details IS suspicious.

Respond ONLY with valid JSON:
{{
  "assessment": "valid" or "suspicious" or "rejected",
  "reason": "One clear sentence explaining your judgment.",
  "confidence": <integer 0-100 representing how sure you are>
}}"""
    # Fallback Chain: Gemini -> Groq -> OpenAI -> Local Heuristic
    for caller, name in [(_call_gemini, "Gemini"), (_call_groq, "Groq"), (_call_openai, "OpenAI")]:
        result = caller(prompt)
        if result:
            # Normalize assessment value
            assessment = result.get("assessment", "suspicious").lower()
            if assessment not in ("valid", "suspicious", "rejected"):
                assessment = "suspicious"
            result["assessment"] = assessment
            if "confidence" not in result:
                result["confidence"] = 50
            logger.info(f"{name} proof validation: {assessment} (confidence: {result.get('confidence')})")
            return result

    # Local fallback
    word_count = len(proof_stripped.split())
    if word_count < 5:
        return {"assessment": "suspicious", "reason": "AI unavailable. Proof is very brief.", "confidence": 60}
    return {"assessment": "valid", "reason": "AI unavailable. Proof length seems adequate.", "confidence": 40}
