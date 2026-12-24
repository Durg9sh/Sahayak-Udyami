"""Tests for the pure-Python core (no database or web server needed).

Run from the backend folder:   python -m pytest -q
"""

import pytest

from app.security import create_token, decode_token, hash_password, verify_password
from app.seed_data import SCHEMES
from app.services.eligibility import evaluate_rule, evaluate_scheme, validate_rules
from app.services.engine import match_schemes
from app.services.profile_extractor import extract_with_rules, sanitize_profile
from app.services.retrieval import SchemeIndex
from app.schemas import RegisterIn
from app.seed import _convert_rules, _format_rate_note


def _schemes():
    return [dict(s, is_active=True, verification="unverified", version=1, last_verified=None) for s in SCHEMES]


def _names(entries):
    return {e["code"] for e in entries}


# ---------------------------------------------------------------- security

def test_registration_password_requires_mixed_case_and_number():
    RegisterIn(name="Test User", email="test@example.com", password="Secure123")
    with pytest.raises(ValueError):
        RegisterIn(name="Test User", email="test@example.com", password="password")


def test_database_scheme_rules_convert_to_app_rule_fields():
    converted = _convert_rules([
        {
            "field": "business_type",
            "operator": "in",
            "value": ["Manufacturing", "Agri-allied"],
            "label_human": "Manufacturing or agriculture",
        },
        {
            "field": "business_stage",
            "operator": "eq",
            "value": "idea",
            "label_human": "Proposed business",
        },
        {
            "field": "annual_income",
            "operator": "lte",
            "value": "500000.0",
            "label_human": "Income cap",
        },
    ])
    assert converted == [
        {
            "field": "sector",
            "op": "in",
            "value": ["manufacturing", "agri_allied"],
            "label": "Manufacturing or agriculture",
        },
        {"field": "stage", "op": "eq", "value": "new", "label": "Proposed business"},
        {"field": "family_income", "op": "lte", "value": 500000, "label": "Income cap"},
    ]


def test_interest_range_is_not_collapsed_to_a_single_rate():
    rate, note = _format_rate_note(4, 7)
    assert rate is None
    assert "4% to 7%" in note

def test_password_hash_roundtrip():
    h = hash_password("S3cret!pass")
    assert verify_password("S3cret!pass", h)
    assert not verify_password("wrong", h)
    assert not verify_password("x", "garbage")


def test_token_roundtrip():
    payload = decode_token(create_token(7, "admin"))
    assert payload["sub"] == "7" and payload["role"] == "admin"


# ---------------------------------------------------------------- eligibility engine

def test_leaf_pass_fail_unknown():
    rule = {"field": "age", "op": "gte", "value": 18, "label": "Adult"}
    assert evaluate_rule(rule, {"age": 30})["status"] == "pass"
    assert evaluate_rule(rule, {"age": 17})["status"] == "fail"
    assert evaluate_rule(rule, {})["status"] == "unknown"  # ask, don't guess


def test_any_group():
    rule = {"any": [
        {"field": "category", "op": "in", "value": ["SC", "ST"], "label": "SC/ST"},
        {"field": "gender", "op": "eq", "value": "female", "label": "Woman"},
    ], "label": "SC/ST or woman"}
    assert evaluate_rule(rule, {"category": "General", "gender": "female"})["status"] == "pass"
    assert evaluate_rule(rule, {"category": "General", "gender": "male"})["status"] == "fail"
    res = evaluate_rule(rule, {"category": "General"})
    assert res["status"] == "unknown" and res["unknown_fields"] == ["gender"]


def test_scheme_verdicts():
    rules = [{"field": "age", "op": "gte", "value": 18, "label": "Adult"},
             {"field": "stage", "op": "eq", "value": "new", "label": "New"}]
    assert evaluate_scheme(rules, {"age": 30, "stage": "new"})["status"] == "eligible"
    assert evaluate_scheme(rules, {"age": 30, "stage": "existing"})["status"] == "not_eligible"
    assert evaluate_scheme(rules, {"age": 30})["status"] == "needs_info"


def test_validate_rules_rejects_bad_input():
    validate_rules([{"field": "age", "op": "gte", "value": 18}])
    with pytest.raises(ValueError):
        validate_rules([{"field": "shoe_size", "op": "gte", "value": 9}])
    with pytest.raises(ValueError):
        validate_rules([{"field": "age", "op": "approx", "value": 9}])
    with pytest.raises(ValueError):
        validate_rules([{"field": "age", "op": "between", "value": [1]}])


def test_all_seed_rules_are_valid():
    for s in SCHEMES:
        validate_rules(s["rules"])


# ---------------------------------------------------------------- profile extraction

def test_extract_english():
    text = ("I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment "
            "manufacturing unit. My family income is 2 lakh per year and I need a loan of ₹15 lakh. "
            "I want the lowest interest.")
    p = sanitize_profile(extract_with_rules(text))
    assert p["category"] == "SC"
    assert p["gender"] == "female"
    assert p["age"] == 34
    assert p["state"] == "Maharashtra"
    assert p["sector"] == "manufacturing"
    assert p["stage"] == "new"
    assert p["family_income"] == 200000
    assert p["funding_need"] == 1500000
    assert p["priority"] == "lowest_interest"


def test_extract_monthly_income_and_street_vendor():
    p = sanitize_profile(extract_with_rules("I am a street vendor selling vegetables, I earn Rs 15000 per month. Need 20 thousand."))
    assert p["sector"] == "street_vending"
    assert p["family_income"] == 180000
    assert p["funding_need"] == 20000


def test_extract_hindi():
    p = sanitize_profile(extract_with_rules("मैं एक महिला हूँ, अनुसूचित जाति, उम्र 29 साल, सिलाई का काम, कम ब्याज चाहिए"))
    assert p["category"] == "SC" and p["gender"] == "female" and p["age"] == 29
    assert p["priority"] == "lowest_interest"


def test_missing_stays_missing():
    p = sanitize_profile(extract_with_rules("I want a loan for my shop"))
    assert "category" not in p and "age" not in p and "family_income" not in p


def test_sanitize_drops_garbage():
    p = sanitize_profile({"category": "alien", "age": 3, "funding_need": -5, "sector": "Street Vending"})
    assert p == {"sector": "street_vending"}


# ---------------------------------------------------------------- retrieval

def test_retrieval_prefers_relevant_scheme():
    docs = {"a": "street vendor working capital loan", "b": "manufacturing unit subsidy for factory"}
    idx = SchemeIndex(docs)
    scores = idx.query("I sell vegetables as a street vendor")
    assert scores["a"] > scores["b"]


# ---------------------------------------------------------------- end-to-end matching

def test_woman_sc_new_manufacturing_big_loan():
    profile = sanitize_profile({
        "category": "SC", "gender": "female", "age": 34, "sector": "manufacturing", "stage": "new",
        "family_income": 200000, "funding_need": 1500000,
    })
    res = match_schemes(profile, _schemes(), "lowest_interest", "garment manufacturing unit")
    eligible = _names(res["eligible"])
    assert "STAND_UP_INDIA" in eligible and "PMMY_MUDRA" in eligible and "PMEGP" in eligible
    assert "NSFDC_TERM_LOAN" in eligible
    assert "PM_SVANIDHI" not in eligible
    not_codes = _names(res["not_eligible"])
    assert {"NSTFDC_TERM_LOAN", "NBCFDC_TERM_LOAN"} <= not_codes
    assert "PM_SVANIDHI" not in _names(res["eligible"] + res["needs_info"] + res["not_eligible"])
    # every rejection must carry a human-readable reason
    assert all(e["why_not"] for e in res["not_eligible"])
    ranks = [e["rank"] for e in res["eligible"]]
    assert ranks == list(range(1, len(ranks) + 1))


def test_svanidhi_is_not_included_in_scheme_catalog():
    profile = sanitize_profile({"gender": "male", "age": 40, "sector": "street_vending", "funding_need": 20000})
    res = match_schemes(profile, _schemes(), "easy_process", "street vendor vegetables")
    assert "PM_SVANIDHI" not in _names(res["eligible"] + res["needs_info"] + res["not_eligible"])


def test_missing_info_triggers_questions_not_guesses():
    res = match_schemes({"sector": "manufacturing"}, _schemes(), None, "")
    assert res["summary"]["eligible"] == 0
    assert res["summary"]["needs_info"] > 0
    asked = {m["field"] for m in res["missing_fields"]}
    assert "age" in asked


def test_priority_changes_order():
    profile = sanitize_profile({
        "category": "SC", "gender": "female", "age": 34, "sector": "manufacturing", "stage": "new",
        "funding_need": 1500000, "family_income": 100000,
    })
    by_subsidy = match_schemes(profile, _schemes(), "highest_subsidy", "")["eligible"][0]["code"]
    assert by_subsidy == "PMEGP"
