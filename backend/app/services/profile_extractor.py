"""Turn a free-text description of the entrepreneur's situation into a structured profile.

Two paths:
  1. LLM (if ANTHROPIC_API_KEY is set): understands English / Hindi / Hinglish and nuance.
  2. Keyword parser (always available): offline fallback, so the app never depends on an API key.

Both paths only EXTRACT facts. They never decide eligibility, and a value that is not stated stays
missing so the app can ask the user ("ask, don't guess").
"""

import json
import re
from typing import Any, Optional

from ..config import settings
from .ranking import PRIORITIES

CATEGORIES = {"sc": "SC", "st": "ST", "obc": "OBC", "general": "General", "minority": "Minority"}
GENDERS = {"female", "male", "other"}
SECTORS = {"manufacturing", "service", "trading", "artisan", "street_vending", "agri_allied"}
STAGES = {"new", "existing"}
AREAS = {"rural", "urban"}

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Delhi", "Jammu and Kashmir",
    "Ladakh", "Puducherry", "Chandigarh",
]
CITY_TO_STATE = {
    "mumbai": "Maharashtra", "pune": "Maharashtra", "nagpur": "Maharashtra", "thane": "Maharashtra",
    "palghar": "Maharashtra", "virar": "Maharashtra", "lucknow": "Uttar Pradesh", "kanpur": "Uttar Pradesh",
    "varanasi": "Uttar Pradesh", "patna": "Bihar", "jaipur": "Rajasthan", "bhopal": "Madhya Pradesh",
    "indore": "Madhya Pradesh", "chennai": "Tamil Nadu", "coimbatore": "Tamil Nadu", "bengaluru": "Karnataka",
    "bangalore": "Karnataka", "hyderabad": "Telangana", "kolkata": "West Bengal", "ahmedabad": "Gujarat",
    "surat": "Gujarat", "bhubaneswar": "Odisha", "ranchi": "Jharkhand", "raipur": "Chhattisgarh",
    "kochi": "Kerala", "guwahati": "Assam",
}

# --------------------------------------------------------------------------- money helpers

_UNIT = {"crore": 1e7, "cr": 1e7, "lakh": 1e5, "lakhs": 1e5, "lac": 1e5, "lacs": 1e5, "thousand": 1e3, "k": 1e3}
_MONEY_RE = re.compile(
    r"(?:(?:₹|rs\.?|inr)\s*(?P<a>\d[\d,]*(?:\.\d+)?)\s*(?P<ua>crore|cr|lakhs?|lacs?|thousand|k)?\b)"
    r"|(?:(?P<b>\d[\d,]*(?:\.\d+)?)\s*(?P<ub>crore|cr|lakhs?|lacs?|thousand|k|rupees)\b)",
    re.IGNORECASE,
)
_INCOME_WORDS = re.compile(r"income|earn|salary|kamai|कमाई|आय|आमदनी|household|family")
_NEED_WORDS = re.compile(r"need|require|looking for|want|loan|fund|invest|capital|borrow|लोन|ऋण|चाहिए|जरूरत|आवश्यकता")
_MONTH_WORDS = re.compile(r"month|monthly|per month|/month|महीन|मासिक")


def _last_hit(pattern: "re.Pattern[str]", text: str) -> int:
    hits = [m.start() for m in pattern.finditer(text)]
    return hits[-1] if hits else -1


def _find_money(text: str) -> list[tuple[float, int, int]]:
    found = []
    for m in _MONEY_RE.finditer(text):
        raw = m.group("a") or m.group("b")
        unit = (m.group("ua") or m.group("ub") or "").lower()
        try:
            value = float(raw.replace(",", ""))
        except ValueError:
            continue
        value *= _UNIT.get(unit, 1)
        found.append((value, m.start(), m.end()))
    return found


# --------------------------------------------------------------------------- keyword parser

def extract_with_rules(text: str) -> dict[str, Any]:
    t = (text or "").strip()
    low = t.lower()
    out: dict[str, Any] = {}

    # category (check ST before SC-like words; Hindi terms included)
    if re.search(r"अनुसूचित जनजाति|\bscheduled tribes?\b|\badivasi\b|\btribal\b|\bst\b", low):
        out["category"] = "ST"
    elif re.search(r"अनुसूचित जाति|\bscheduled castes?\b|\bdalit\b|\bsc\b", low):
        out["category"] = "SC"
    elif re.search(r"\bobc\b|other backward|backward class|पिछड़ा|पिछड़े", low):
        out["category"] = "OBC"
    elif re.search(r"minority|muslim|christian|sikh|buddhist|jain|parsi|अल्पसंख्यक", low):
        out["category"] = "Minority"
    elif re.search(r"general category|\bgeneral\b|सामान्य", low):
        out["category"] = "General"

    # gender
    if re.search(r"\bwoman\b|\bwomen\b|\bfemale\b|\blady\b|\bmahila\b|\bdaughter\b|महिला|औरत", low):
        out["gender"] = "female"
    elif re.search(r"\bmale\b|\bman\b|\bgentleman\b|\bboy\b|पुरुष|आदमी", low):
        out["gender"] = "male"

    # age
    m = (
        re.search(r"(\d{2})\s*[- ]?\s*(?:years?|yrs?)(?:\s*[- ]?\s*old)?", low)
        or re.search(r"\bage[d]?\s*(?:is|of|:)?\s*(\d{2})\b", low)
        or re.search(r"\bi am\s*(\d{2})\b", low)
        or re.search(r"उम्र\s*(\d{2})", low)
        or re.search(r"(\d{2})\s*(?:साल|वर्ष)", low)
    )
    if m:
        age = int(m.group(1))
        if 14 <= age <= 100:
            out["age"] = age

    # location
    for state in STATES:
        if re.search(r"\b" + re.escape(state.lower()) + r"\b", low):
            out["state"] = state
            break
    else:
        for city, state in CITY_TO_STATE.items():
            if re.search(r"\b" + city + r"\b", low):
                out["state"] = state
                break
    if re.search(r"\bvillage\b|\brural\b|\bgram\b|गाँव|गांव|ग्रामीण", low):
        out["area_type"] = "rural"
    elif re.search(r"\burban\b|\bcity\b|\btown\b|शहर", low):
        out["area_type"] = "urban"

    # sector
    if re.search(r"street vendor|hawker|thela|\bcart\b|fruit seller|vegetable seller|फेरीवाला|ठेला|रेहड़ी", low):
        out["sector"] = "street_vending"
    elif re.search(
        r"artisan|carpent|potter|blacksmith|weaver|tailor|cobbler|goldsmith|mason|barber|washerman|"
        r"boat maker|sculptor|stone carv|locksmith|vishwakarma|कारीगर|दर्जी|बढ़ई|कुम्हार|लोहार|मोची|नाई",
        low,
    ):
        out["sector"] = "artisan"
    elif re.search(r"manufactur|factory|production unit|processing unit|make |making |उत्पादन|फैक्ट्री|निर्माण", low):
        out["sector"] = "manufacturing"
    elif re.search(r"\bshop\b|retail|trading|trader|\bstore\b|kirana|wholesale|dukaan|दुकान|व्यापार", low):
        out["sector"] = "trading"
    elif re.search(r"service|salon|parlour|repair|restaurant|cafe|tuition|transport|laundry|catering|सेवा", low):
        out["sector"] = "service"
    elif re.search(r"farm|dairy|poultry|fishery|goat|agri|खेती|डेयरी|मुर्गी", low):
        out["sector"] = "agri_allied"

    # stage
    if re.search(r"existing|already (?:run|have|own)|currently run|running (?:a|my)|since \d+ years?|expand|expansion|चल रहा|पहले से", low):
        out["stage"] = "existing"
    elif re.search(r"\bstart(?:ing)?\b|new business|new venture|want to (?:open|set up|begin)|planning|launch|first business|नया|शुरू", low):
        out["stage"] = "new"

    # money: classify each amount as income or funding need from its surrounding words
    # (the keyword closest BEFORE the amount decides what it is, e.g. "income is 2 lakh", "need a loan of 5 lakh")
    for value, s, e in _find_money(t):
        before, after = low[max(0, s - 40): s], low[e: e + 22]
        inc_pos, need_pos = _last_hit(_INCOME_WORDS, before), _last_hit(_NEED_WORDS, before)
        if inc_pos > need_pos:
            kind = "income"
        elif need_pos > inc_pos:
            kind = "need"
        else:  # no keyword before: look right after ("5000 per month income")
            kind = "income" if _INCOME_WORDS.search(after) else "need"
        if kind == "income" and "family_income" not in out:
            monthly = _MONTH_WORDS.search(after) or _MONTH_WORDS.search(before)
            out["family_income"] = value * 12 if monthly else value
        elif kind == "need" and "funding_need" not in out:
            out["funding_need"] = value

    # priority
    if re.search(r"low(?:est)? interest|cheap loan|less interest|कम ब्याज", low):
        out["priority"] = "lowest_interest"
    elif re.search(r"subsidy|grant|सब्सिडी", low):
        out["priority"] = "highest_subsidy"
    elif re.search(r"no collateral|without collateral|without guarantee|no security|बिना गारंटी|बिना जमानत", low):
        out["priority"] = "no_collateral"
    elif re.search(r"quick|fast|urgent|easy|simple|जल्दी|आसान", low):
        out["priority"] = "easy_process"
    elif re.search(r"large amount|big loan|maximum amount|biggest loan", low):
        out["priority"] = "highest_amount"

    return out


# --------------------------------------------------------------------------- LLM parser

_LLM_SYSTEM = (
    "You extract structured facts from an Indian entrepreneur's description (English, Hindi or Hinglish). "
    "Reply with ONLY a JSON object with exactly these keys: "
    "category (SC|ST|OBC|General|Minority|null), gender (female|male|other|null), age (integer|null), "
    "state (Indian state or UT name in English|null), "
    "sector (manufacturing|service|trading|artisan|street_vending|agri_allied|null), "
    "stage (new|existing|null), family_income (annual household income in INR, number|null), "
    "funding_need (INR number|null), "
    "priority (lowest_interest|highest_subsidy|highest_amount|no_collateral|easy_process|balanced|null), "
    "area_type (rural|urban|null). "
    "Use null for anything the person did not clearly state. Never guess or infer eligibility. "
    "Convert 'lakh' = 100000 and 'crore' = 10000000. Monthly income must be converted to annual."
)


def extract_with_llm(text: str) -> Optional[dict[str, Any]]:
    if not settings.ANTHROPIC_API_KEY or not (text or "").strip():
        return None
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=500,
            system=_LLM_SYSTEM,
            messages=[{"role": "user", "content": text[:4000]}],
        )
        raw = "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")
        start, end = raw.find("{"), raw.rfind("}")
        if start == -1 or end == -1:
            return None
        return json.loads(raw[start: end + 1])
    except Exception:  # network error, bad JSON, missing package ... fall back to the keyword parser
        return None


# --------------------------------------------------------------------------- validation + merge

def _num(value: Any) -> Optional[float]:
    try:
        if isinstance(value, bool) or value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def sanitize_profile(raw: dict[str, Any]) -> dict[str, Any]:
    """Keep only valid, well-typed values. Anything invalid is dropped (and therefore asked again)."""
    out: dict[str, Any] = {}
    if not isinstance(raw, dict):
        return out

    cat = str(raw.get("category") or "").strip().lower()
    if cat in CATEGORIES:
        out["category"] = CATEGORIES[cat]

    gender = str(raw.get("gender") or "").strip().lower()
    if gender in GENDERS:
        out["gender"] = gender

    age = _num(raw.get("age"))
    if age is not None and 14 <= age <= 100:
        out["age"] = int(age)

    state = str(raw.get("state") or "").strip()
    if state:
        match = next((s for s in STATES if s.lower() == state.lower()), None)
        out["state"] = match or state.title()

    sector = str(raw.get("sector") or "").strip().lower().replace(" ", "_")
    if sector in SECTORS:
        out["sector"] = sector

    stage = str(raw.get("stage") or "").strip().lower()
    if stage in STAGES:
        out["stage"] = stage

    income = _num(raw.get("family_income"))
    if income is not None and income >= 0:
        out["family_income"] = income

    need = _num(raw.get("funding_need"))
    if need is not None and need > 0:
        out["funding_need"] = need

    priority = str(raw.get("priority") or "").strip().lower()
    if priority in PRIORITIES:
        out["priority"] = priority

    area = str(raw.get("area_type") or "").strip().lower()
    if area in AREAS:
        out["area_type"] = area
    return out


def build_profile(text: str, overrides: Optional[dict[str, Any]] = None) -> tuple[dict[str, Any], str]:
    """Return (profile, source). Precedence: user's explicit answers > LLM > keyword parser."""
    profile = sanitize_profile(extract_with_rules(text))
    source = "rules"
    llm = extract_with_llm(text)
    if llm:
        profile.update(sanitize_profile(llm))
        source = "llm"
    if overrides:
        profile.update(sanitize_profile(overrides))
        source = f"{source}+user"
    return profile, source
