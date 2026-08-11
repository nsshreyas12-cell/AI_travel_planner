"""
src/ai_engine.py
-----------------
Handles all communication with the LLM provider (Anthropic Claude).

Responsibilities:
- Call the API with proper timeout/retry handling
- Extract and parse JSON out of the model's text response
- Validate the parsed JSON against the Pydantic `TravelPlan` schema
- Retry once with an error-correction message if parsing/validation fails
- Fall back to a realistic DEMO MODE response when no API key is configured
  (or when explicitly forced), so the app is always runnable/demoable/testable
  without requiring billing/API access.

Custom exceptions let app.py show friendly, specific error messages instead
of raw stack traces.
"""

from __future__ import annotations

import json
import re
from typing import Optional

from pydantic import ValidationError

from config import Settings, settings as default_settings
from src.models import TravelPlan
from src.prompts import SYSTEM_PROMPT, build_optimization_prompt, build_user_prompt
from src.validators import TripFormInput


class AIEngineError(Exception):
    """Base class for all AI engine errors."""


class MissingAPIKeyError(AIEngineError):
    pass


class AITimeoutError(AIEngineError):
    pass


class AIRateLimitError(AIEngineError):
    pass


class AIResponseParsingError(AIEngineError):
    pass


class AIRequestError(AIEngineError):
    """Generic catch-all for unexpected API/network failures."""


def _extract_json(raw_text: str) -> dict:
    """
    Extract a JSON object from the model's raw text output.
    Handles the common case of accidental markdown code fences even though
    the prompt asks the model not to use them.
    """
    text = raw_text.strip()

    # Strip ```json ... ``` or ``` ... ``` fences if present.
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    # If there's leading/trailing prose, isolate the outermost { ... }
    if not text.startswith("{"):
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise AIResponseParsingError(f"Could not parse AI response as JSON: {exc}") from exc


def _call_groq(system_prompt: str, user_prompt: str, cfg: Settings) -> str:
    """Low-level call to the Groq API. Raises AIEngineError subclasses."""
    api_key = cfg.groq_api_key or cfg.anthropic_api_key
    if not api_key:
        raise MissingAPIKeyError("No GROQ_API_KEY configured.")

    try:
        import groq
    except ImportError as exc:
        raise AIRequestError(
            "The 'groq' package is not installed. Run: pip install -r requirements.txt"
        ) from exc

    try:
        client = groq.Groq(api_key=api_key, timeout=cfg.request_timeout_seconds)
        response = client.chat.completions.create(
            model=cfg.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=4096,
            temperature=0.7,
        )
        return response.choices[0].message.content or ""
    except groq.APITimeoutError as exc:
        raise AITimeoutError("The AI request timed out. Please try again.") from exc
    except groq.RateLimitError as exc:
        raise AIRateLimitError("The AI service is rate-limited right now. Please wait and try again.") from exc
    except groq.APIStatusError as exc:
        err_msg = str(getattr(exc, "message", exc))
        if exc.status_code == 401 or "invalid_api_key" in err_msg.lower():
            raise AIRequestError(
                "Invalid Groq API Key (401). Please check GROQ_API_KEY in your .env file or generate a new free key at https://console.groq.com"
            ) from exc
        raise AIRequestError(f"The AI service returned an error (status {exc.status_code}): {err_msg}") from exc
    except Exception as exc:  # noqa: BLE001 - final safety net, re-raised as our own type
        raise AIRequestError(f"Unexpected error calling the AI service: {exc}") from exc


_call_anthropic = _call_groq


def _parse_and_validate(raw_text: str) -> TravelPlan:
    data = _extract_json(raw_text)
    try:
        return TravelPlan.model_validate(data)
    except ValidationError as exc:
        raise AIResponseParsingError(f"AI response did not match the expected schema: {exc}") from exc


def generate_travel_plan(form: TripFormInput, cfg: Optional[Settings] = None) -> TravelPlan:
    """
    Main entry point: generate a validated TravelPlan for the given form input.
    Uses demo mode automatically if no API key is configured.
    """
    cfg = cfg or default_settings

    if cfg.demo_mode:
        from src.demo_data import build_demo_plan

        return build_demo_plan(form)

    user_prompt = build_user_prompt(form)
    last_error: Optional[Exception] = None

    for attempt in range(cfg.max_retries + 1):
        try:
            raw_text = _call_anthropic(SYSTEM_PROMPT, user_prompt, cfg)
            return _parse_and_validate(raw_text)
        except AIResponseParsingError as exc:
            last_error = exc
            # Ask the model to correct itself on the next attempt.
            user_prompt = (
                f"{user_prompt}\n\nYour previous response could not be parsed "
                f"as valid JSON matching the schema ({exc}). Please return ONLY the corrected "
                "JSON object with no extra text."
            )
            continue
        except (MissingAPIKeyError, AITimeoutError, AIRateLimitError, AIRequestError):
            raise

    # Exhausted retries on parsing errors
    raise AIResponseParsingError(f"AI response could not be validated after retries: {last_error}")


def optimize_travel_plan(form: TripFormInput, previous_total_cost: float, cfg: Optional[Settings] = None) -> TravelPlan:
    """Request a cheaper revised plan when the initial plan exceeds budget."""
    cfg = cfg or default_settings

    if cfg.demo_mode:
        from src.demo_data import build_demo_plan

        return build_demo_plan(form, optimized=True)

    prompt = build_optimization_prompt(form, previous_total_cost)
    raw_text = _call_anthropic(SYSTEM_PROMPT, prompt, cfg)
    return _parse_and_validate(raw_text)
