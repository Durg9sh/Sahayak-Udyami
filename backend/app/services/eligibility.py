"""Deterministic eligibility rule engine.

The LLM never decides eligibility. It only helps build the user profile; this module checks that
profile against the verified, versioned rules stored for each scheme.

Rule formats (stored as JSON on each scheme):

  Leaf rule:   {"field": "age", "op": "gte", "value": 18,
                "label": "Age 18 years or above", "fail_msg": "You must be at least 18."}
  Any-of rule: {"any": [<leaf>, <leaf>], "label": "SC/ST applicant or woman applicant"}

Operators: in, eq, neq, gte, lte, between.
A rule evaluates to "pass", "fail" or "unknown" (the profile does not have the needed field yet).
"""

from typing import Any

from .profile_extractor import STATES

PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"
OPS = {"in", "eq", "neq", "gte", "lte", "between"}

# Fields the rule engine may ask about, and how to ask the user ("ask, don't guess").
FIELD_QUESTIONS = {
    "category": {
        "question": "Which social category do you belong to?",
        "type": "choice",
        "options": ["SC", "ST", "OBC", "General", "Minority"],
    },
    "gender": {
        "question": "What is your gender?",
        "type": "choice",
        "options": ["female", "male", "other"],
    },
    "state": {
        "question": "Which state or union territory is your business in?",
        "type": "choice",
        "options": STATES,
    },
    "age": {"question": "What is your age (in years)?", "type": "number"},
    "sector": {
        "question": "What kind of business is it?",
        "type": "choice",
        "options": ["manufacturing", "service", "trading", "artisan", "street_vending", "agri_allied"],
    },
    "stage": {
        "question": "Is this a new business or an existing one?",
        "type": "choice",
        "options": ["new", "existing"],
    },
    "family_income": {"question": "What is your annual family income (in ₹)?", "type": "number"},
    "funding_need": {"question": "How much funding do you need (in ₹)?", "type": "number"},
}


def _norm(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip().lower()
    return value


def _to_number(value: Any):
    try:
        if isinstance(value, bool):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _eval_leaf(rule: dict, profile: dict) -> str:
    field, op, expected = rule["field"], rule["op"], rule.get("value")
    actual = profile.get(field)
    if actual is None or actual == "":
        return UNKNOWN

    if op in ("in", "eq", "neq"):
        a = _norm(actual)
        if op == "in":
            return PASS if a in [_norm(v) for v in expected] else FAIL
        if op == "eq":
            return PASS if a == _norm(expected) else FAIL
        return PASS if a != _norm(expected) else FAIL

    a = _to_number(actual)
    if a is None:
        return UNKNOWN
    if op == "gte":
        return PASS if a >= float(expected) else FAIL
    if op == "lte":
        return PASS if a <= float(expected) else FAIL
    if op == "between":
        lo, hi = float(expected[0]), float(expected[1])
        return PASS if lo <= a <= hi else FAIL
    return UNKNOWN


def _fields_of(rule: dict) -> list[str]:
    if "any" in rule:
        out: list[str] = []
        for child in rule["any"]:
            out.extend(_fields_of(child))
        return out
    return [rule["field"]]


def evaluate_rule(rule: dict, profile: dict) -> dict:
    """Return {"label", "status", "fail_msg", "unknown_fields"} for one rule."""
    label = rule.get("label") or "Eligibility condition"
    if "any" in rule:
        children = [evaluate_rule(child, profile) for child in rule["any"]]
        statuses = [c["status"] for c in children]
        if PASS in statuses:
            status = PASS
        elif UNKNOWN in statuses:
            status = UNKNOWN
        else:
            status = FAIL
        unknown = [f for c in children for f in c["unknown_fields"]] if status == UNKNOWN else []
        return {
            "label": label,
            "status": status,
            "fail_msg": rule.get("fail_msg") or f"Requirement not met: {label}",
            "unknown_fields": unknown,
        }

    status = _eval_leaf(rule, profile)
    return {
        "label": label,
        "status": status,
        "fail_msg": rule.get("fail_msg") or f"Requirement not met: {label}",
        "unknown_fields": [rule["field"]] if status == UNKNOWN else [],
    }


def evaluate_scheme(rules: list[dict], profile: dict) -> dict:
    """Overall verdict for a scheme.

    status: "eligible" (all rules pass), "not_eligible" (at least one fails),
            "needs_info" (nothing fails, but some facts are missing).
    """
    passed, failed, unknown_fields = [], [], []
    any_unknown = False
    for rule in rules:
        res = evaluate_rule(rule, profile)
        if res["status"] == PASS:
            passed.append(res["label"])
        elif res["status"] == FAIL:
            failed.append(res["fail_msg"])
        else:
            any_unknown = True
            for f in res["unknown_fields"]:
                if f not in unknown_fields:
                    unknown_fields.append(f)

    if failed:
        status = "not_eligible"
    elif any_unknown:
        status = "needs_info"
    else:
        status = "eligible"
    return {"status": status, "passed": passed, "failed": failed, "unknown_fields": unknown_fields}


def validate_rules(rules: Any) -> None:
    """Raise ValueError if a rule list is malformed (used when an admin saves a scheme)."""
    if not isinstance(rules, list):
        raise ValueError("rules must be a list")
    for i, rule in enumerate(rules, start=1):
        where = f"rule #{i}"
        if not isinstance(rule, dict):
            raise ValueError(f"{where} must be an object")
        if "any" in rule:
            if not isinstance(rule["any"], list) or not rule["any"]:
                raise ValueError(f"{where}: 'any' must be a non-empty list")
            validate_rules(rule["any"])
            continue
        for key in ("field", "op"):
            if key not in rule:
                raise ValueError(f"{where}: missing '{key}'")
        if rule["field"] not in FIELD_QUESTIONS:
            raise ValueError(f"{where}: unknown field '{rule['field']}' (allowed: {', '.join(FIELD_QUESTIONS)})")
        if rule["op"] not in OPS:
            raise ValueError(f"{where}: unknown op '{rule['op']}' (allowed: {', '.join(sorted(OPS))})")
        if "value" not in rule:
            raise ValueError(f"{where}: missing 'value'")
        if rule["op"] == "in" and not isinstance(rule["value"], list):
            raise ValueError(f"{where}: 'in' needs a list value")
        if rule["op"] == "between" and not (isinstance(rule["value"], list) and len(rule["value"]) == 2):
            raise ValueError(f"{where}: 'between' needs [low, high]")
        if rule["op"] in ("gte", "lte") and _to_number(rule["value"]) is None:
            raise ValueError(f"{where}: '{rule['op']}' needs a number")
