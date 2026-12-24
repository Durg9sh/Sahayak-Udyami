"""Priority-based ranking of schemes that passed the eligibility check."""

PRIORITIES = {
    "balanced": "Balanced",
    "lowest_interest": "Lowest interest",
    "highest_subsidy": "Highest subsidy / grant",
    "highest_amount": "Largest funding amount",
    "no_collateral": "No collateral / guarantee",
    "easy_process": "Easy and quick process",
}

COMPONENT_LABELS = {
    "subsidy": "Subsidy / grant",
    "interest": "Low interest",
    "amount": "Covers your need",
    "collateral": "No collateral",
    "ease": "Easy process",
}

# Weights per priority; each row sums to 1.0. The user's chosen priority gets the biggest weight.
WEIGHTS = {
    "balanced": {"subsidy": 0.20, "interest": 0.20, "amount": 0.20, "collateral": 0.20, "ease": 0.20},
    "lowest_interest": {"subsidy": 0.15, "interest": 0.50, "amount": 0.10, "collateral": 0.10, "ease": 0.15},
    "highest_subsidy": {"subsidy": 0.50, "interest": 0.15, "amount": 0.10, "collateral": 0.10, "ease": 0.15},
    "highest_amount": {"subsidy": 0.10, "interest": 0.15, "amount": 0.50, "collateral": 0.10, "ease": 0.15},
    "no_collateral": {"subsidy": 0.10, "interest": 0.15, "amount": 0.10, "collateral": 0.50, "ease": 0.15},
    "easy_process": {"subsidy": 0.10, "interest": 0.15, "amount": 0.10, "collateral": 0.15, "ease": 0.50},
}

# Which component a priority is about (used for the "matches your priority" explanation)
PRIORITY_COMPONENT = {
    "lowest_interest": "interest",
    "highest_subsidy": "subsidy",
    "highest_amount": "amount",
    "no_collateral": "collateral",
    "easy_process": "ease",
}

RELEVANCE_WEIGHT = 0.10  # share of the final score that comes from text relevance (retrieval)
DEFAULT_TARGET_AMOUNT = 500_000  # used when the user did not state a funding need


def component_scores(financial: dict, profile: dict) -> dict[str, float]:
    subsidy = min(1.0, float(financial.get("subsidy_pct") or 0) / 35.0)

    rate = financial.get("interest_rate_pct")
    interest = 0.5 if rate is None else max(0.0, 1.0 - float(rate) / 15.0)  # unknown rate stays neutral

    max_amount = float(financial.get("max_amount") or 0)
    target = float(profile.get("funding_need") or DEFAULT_TARGET_AMOUNT)
    amount = 0.5 if max_amount <= 0 else min(1.0, max_amount / target)

    collateral_free = financial.get("collateral_free")
    collateral = 1.0 if collateral_free is True else 0.3 if collateral_free is False else 0.5
    ease = min(1.0, float(financial.get("ease") or 3) / 5.0)

    return {"subsidy": subsidy, "interest": interest, "amount": amount, "collateral": collateral, "ease": ease}


def score_scheme(financial: dict, profile: dict, priority: str, relevance: float = 0.0):
    """Return (score 0-100, breakdown list, components dict). `relevance` is already normalised to 0-1."""
    priority = priority if priority in WEIGHTS else "balanced"
    comps = component_scores(financial, profile)
    weights = WEIGHTS[priority]
    weighted = sum(comps[k] * weights[k] for k in comps)
    final = (1 - RELEVANCE_WEIGHT) * weighted + RELEVANCE_WEIGHT * max(0.0, min(1.0, relevance))
    breakdown = [
        {"key": k, "label": COMPONENT_LABELS[k], "value": round(comps[k] * 100)} for k in comps
    ]
    return round(final * 100), breakdown, comps
