"""Orchestrates the pipeline from the PPT flow chart:

profile -> eligibility check -> split into suitable / needs-info / not-suitable
        -> priority-based ranking -> clear recommendation (financials, documents, where to apply)
"""

from collections import Counter
from typing import Any, Optional

from .eligibility import FIELD_QUESTIONS, evaluate_scheme
from .ranking import PRIORITIES, PRIORITY_COMPONENT, score_scheme
from .retrieval import SchemeIndex


def _inr(value: float) -> str:
    return "₹" + format(int(round(value)), ",")


def _scheme_text(s: dict) -> str:
    fin = s.get("financial", {})
    return " ".join(
        [
            s.get("name", ""),
            s.get("authority", ""),
            s.get("description", ""),
            s.get("benefit_summary", ""),
            fin.get("assistance", ""),
            fin.get("loan_type", ""),
            " ".join(r.get("label", "") for r in s.get("rules", []) if isinstance(r, dict)),
        ]
    )


def _warnings(scheme: dict, profile: dict) -> list[str]:
    fin = scheme.get("financial", {})
    out: list[str] = []
    need, max_amount = profile.get("funding_need"), fin.get("max_amount")
    if need and max_amount and need > max_amount:
        out.append(
            f"Your requirement ({_inr(need)}) is above this scheme's indicative maximum "
            f"({_inr(max_amount)}), so it may cover only part of it."
        )
    if fin.get("indicative"):
        out.append("Amounts and terms shown here are indicative. Confirm them on the official site before applying.")
    if scheme.get("verification") == "unverified":
        out.append("This scheme record has not been verified against the official source yet.")
    elif scheme.get("verification") == "stale":
        out.append("This scheme record is older than the re-verification window. Please check the official source.")
    return out


def match_schemes(profile: dict, schemes: list[dict], priority: Optional[str], query_text: str = "") -> dict[str, Any]:
    priority = priority if priority in PRIORITIES else "balanced"
    active = [s for s in schemes if s.get("is_active", True)]

    # Retrieval: how relevant is each scheme to the user's own words + sector? (small ranking boost)
    index = SchemeIndex({s["code"]: _scheme_text(s) for s in active}) if active else None
    q = " ".join([query_text or "", (profile.get("sector") or "").replace("_", " ")])
    rel_raw = index.query(q) if index else {}
    top_rel = max(rel_raw.values(), default=0.0) or 1.0

    eligible, needs_info, not_eligible = [], [], []
    for s in active:
        verdict = evaluate_scheme(s.get("rules", []), profile)
        relevance = rel_raw.get(s["code"], 0.0) / top_rel
        score, breakdown, comps = score_scheme(s.get("financial", {}), profile, priority, relevance)

        why = list(verdict["passed"])
        comp_key = PRIORITY_COMPONENT.get(priority)
        if comp_key and comps[comp_key] >= 0.6:
            why.append(f"Strong match for your priority: {PRIORITIES[priority].lower()}")

        entry = {
            "code": s["code"],
            "name": s["name"],
            "authority": s.get("authority", ""),
            "description": s.get("description", ""),
            "benefit_summary": s.get("benefit_summary", ""),
            "financial": s.get("financial", {}),
            "documents": s.get("documents", []),
            "how_to_apply": s.get("how_to_apply", {}),
            "source_url": s.get("source_url", ""),
            "last_verified": s.get("last_verified"),
            "verification": s.get("verification", "unverified"),
            "version": s.get("version", 1),
            "status": verdict["status"],
            "score": score,
            "breakdown": breakdown,
            "why_fits": why,
            "why_not": verdict["failed"],
            "unknown_fields": verdict["unknown_fields"],
            "warnings": _warnings(s, profile),
        }
        {"eligible": eligible, "needs_info": needs_info, "not_eligible": not_eligible}[verdict["status"]].append(entry)

    eligible.sort(key=lambda e: e["score"], reverse=True)
    needs_info.sort(key=lambda e: e["score"], reverse=True)
    not_eligible.sort(key=lambda e: e["name"])
    for i, e in enumerate(eligible, start=1):
        e["rank"] = i

    # Ask, don't guess: the missing facts that block a decision, most-needed first
    counts = Counter(f for e in needs_info for f in e["unknown_fields"])
    missing_fields = [
        {"field": f, **FIELD_QUESTIONS[f], "blocks": n}
        for f, n in counts.most_common()
        if f in FIELD_QUESTIONS
    ]

    return {
        "profile": profile,
        "priority": priority,
        "priority_label": PRIORITIES[priority],
        "summary": {
            "eligible": len(eligible),
            "needs_info": len(needs_info),
            "not_eligible": len(not_eligible),
            "headline": _headline(len(eligible), len(needs_info), eligible[:1]),
        },
        "missing_fields": missing_fields,
        "eligible": eligible,
        "needs_info": needs_info,
        "not_eligible": not_eligible,
    }


def _headline(n_eligible: int, n_needs: int, top: list[dict]) -> str:
    if n_eligible:
        best = top[0]["name"]
        extra = f" {n_needs} more may fit if you share a few more details." if n_needs else ""
        return f"{n_eligible} scheme{'s' if n_eligible != 1 else ''} match your profile. Best fit: {best}.{extra}"
    if n_needs:
        return f"No confirmed match yet, but {n_needs} scheme{'s' if n_needs != 1 else ''} could fit. Answer a few questions to find out."
    return "No scheme matched this profile right now. See below why each one did not fit."
