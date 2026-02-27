import logging
from dataclasses import dataclass

import httpx
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a professional B2B outreach email writer for Vyapari, "
    "an AI-powered matchmaking platform that connects buyers and suppliers. "
    "Write concise, personalized outreach emails (max 150 words) with a clear call to action."
)


@dataclass
class CompanyInfo:
    company_name: str
    description: str | None


def _build_user_prompt(buyer: CompanyInfo, supplier: CompanyInfo) -> str:
    buyer_desc = buyer.description or "No additional details provided"
    supplier_desc = supplier.description or "No additional details provided"
    return (
        f"Write a professional outreach email from Vyapari introducing a potential business match.\n\n"
        f"Buyer: {buyer.company_name}\n"
        f"Buyer description: {buyer_desc}\n\n"
        f"Supplier: {supplier.company_name}\n"
        f"Supplier description: {supplier_desc}\n\n"
        f"The email is sent TO the supplier on behalf of the buyer's interest. "
        f"Keep it under 150 words, be personalized, and end with a clear call to action "
        f"(e.g. schedule a call or reply to connect)."
    )


def _mock_generate(buyer: CompanyInfo, supplier: CompanyInfo) -> str:
    """Template-based fallback when no LLM provider is available."""
    buyer_desc = buyer.description or "various products and services"
    return (
        f"Subject: Business Opportunity — {buyer.company_name} x {supplier.company_name}\n\n"
        f"Dear {supplier.company_name} Team,\n\n"
        f"I'm reaching out from Vyapari, an AI-powered B2B matchmaking platform. "
        f"We've identified a strong alignment between your offerings and the needs of "
        f"{buyer.company_name}, who is looking for partners in {buyer_desc}.\n\n"
        f"We believe a collaboration could be mutually beneficial and would love to "
        f"facilitate an introduction.\n\n"
        f"Would you be available for a brief call this week to explore this opportunity?\n\n"
        f"Best regards,\n"
        f"Vyapari Matchmaking Team"
    )


# ---------------------------------------------------------------------------
# LLM providers — all use the openai SDK (Ollama exposes a compatible API)
# ---------------------------------------------------------------------------

async def _generate_via_openai(prompt: str) -> str:
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=300,
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()


async def _generate_via_ollama(prompt: str) -> str:
    """Call Ollama through its OpenAI-compatible /v1 endpoint."""
    client = AsyncOpenAI(
        base_url=f"{settings.ollama_base_url}/v1",
        api_key="ollama",  # Ollama ignores this but the SDK requires it
    )
    response = await client.chat.completions.create(
        model=settings.ollama_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=300,
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()


async def _ollama_is_reachable() -> bool:
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(settings.ollama_base_url)
            return resp.status_code == 200
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

async def generate_outreach_email(
    buyer: CompanyInfo,
    supplier: CompanyInfo,
) -> dict[str, str]:
    """Generate a professional outreach email.

    Returns dict with 'content' and 'source' ('openai' | 'ollama' | 'mock').

    Provider resolution (controlled by LLM_PROVIDER env var):
      "openai"  — use OpenAI directly (requires OPENAI_API_KEY)
      "ollama"  — use local Ollama directly
      "mock"    — always return template email
      "auto"    — try OpenAI → Ollama → mock (default)
    """
    provider = settings.llm_provider.lower()
    prompt = _build_user_prompt(buyer, supplier)

    if provider == "openai":
        return await _try_openai(prompt, buyer, supplier)

    if provider == "ollama":
        return await _try_ollama(prompt, buyer, supplier)

    if provider == "mock":
        return {"content": _mock_generate(buyer, supplier), "source": "mock"}

    # "auto" — waterfall: OpenAI → Ollama → mock
    if settings.openai_api_key:
        result = await _try_openai(prompt, buyer, supplier)
        if result["source"] == "openai":
            return result

    if await _ollama_is_reachable():
        result = await _try_ollama(prompt, buyer, supplier)
        if result["source"] == "ollama":
            return result

    logger.info("No LLM provider available — using mock email generator")
    return {"content": _mock_generate(buyer, supplier), "source": "mock"}


async def _try_openai(
    prompt: str, buyer: CompanyInfo, supplier: CompanyInfo
) -> dict[str, str]:
    try:
        content = await _generate_via_openai(prompt)
        return {"content": content, "source": "openai"}
    except Exception:
        logger.exception("OpenAI call failed")
        return {"content": _mock_generate(buyer, supplier), "source": "mock"}


async def _try_ollama(
    prompt: str, buyer: CompanyInfo, supplier: CompanyInfo
) -> dict[str, str]:
    try:
        content = await _generate_via_ollama(prompt)
        return {"content": content, "source": "ollama"}
    except Exception:
        logger.exception("Ollama call failed")
        return {"content": _mock_generate(buyer, supplier), "source": "mock"}
