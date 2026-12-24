"""Initial data: first admin account + starter scheme knowledge base.

IMPORTANT: the scheme figures below are INDICATIVE starter data compiled for the prototype.
They are intentionally stored as "unverified" (last_verified = null). A real admin must compare each
record with the official source (see `source_url`) and click "Mark verified" in the admin dashboard.
That is the "verified and versioned data" strategy from the project PPT.

Run manually:  python -m app.seed          (adds missing data)
"""

import re
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, inspect, select, text
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, SessionLocal, engine
from .models import Scheme, User
from .seed_data import SCHEMES
from .security import hash_password
from .services.eligibility import validate_rules

SOURCE_TABLES = {"schemes", "scheme_rules", "scheme_sources", "scheme_documents"}
FIELD_MAP = {
    "age": "age",
    "annual_income": "family_income",
    "business_stage": "stage",
    "business_type": "sector",
    "category": "category",
    "funding_required": "funding_need",
    "gender": "gender",
    "state": "state",
}
SECTOR_MAP = {
    "manufacturing": "manufacturing",
    "service": "service",
    "trading": "trading",
    "agri-allied": "agri_allied",
    "agri allied": "agri_allied",
    "artisan": "artisan",
    "street vending": "street_vending",
}


def _json_value(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date,)):
        return value.isoformat()
    return value


def _rule_value(field: str, value):
    if field == "business_type":
        if isinstance(value, list):
            return [SECTOR_MAP.get(str(item).strip().lower(), str(item).strip().lower()) for item in value]
        return SECTOR_MAP.get(str(value).strip().lower(), str(value).strip().lower())
    if field == "business_stage":
        value_text = str(value).strip().lower()
        return "new" if value_text in {"idea", "new", "planned"} else "existing" if value_text in {"existing", "operating"} else value_text
    if field in {"annual_income", "funding_required", "age"}:
        if isinstance(value, list):
            return [_json_value(item) for item in value]
        if isinstance(value, str):
            try:
                number = float(value)
                return int(number) if number.is_integer() else number
            except ValueError:
                return value
        return _json_value(value)
    return value


def _convert_rules(source_rules: list[dict]) -> list[dict]:
    result = []
    for source_rule in source_rules:
        field = source_rule["field"]
        if source_rule.get("is_hard_gate") is False:
            raise ValueError("Source database contains a soft rule that the app cannot safely interpret")
        if field not in FIELD_MAP:
            raise ValueError(f"Unsupported source scheme rule field: {field}")
        rule = {
            "field": FIELD_MAP[field],
            "op": source_rule["operator"],
            "value": _rule_value(field, source_rule["value"]),
            "label": source_rule.get("label_human") or "Eligibility condition",
        }
        result.append(rule)
    return result


def _format_rate_note(min_rate, max_rate) -> tuple[float | None, str]:
    if min_rate is None and max_rate is None:
        return None, "Interest rate is not specified in the source record."
    if min_rate is not None and max_rate is not None and float(min_rate) == float(max_rate):
        return float(min_rate), f"{float(min_rate):g}% per annum as listed in the source record."
    if min_rate is not None and max_rate is not None:
        return None, f"Source record lists an interest range of {float(min_rate):g}% to {float(max_rate):g}% per annum."
    if min_rate is not None:
        return None, f"Source record lists a starting interest rate of {float(min_rate):g}% per annum."
    return None, f"Source record lists an interest rate up to {float(max_rate):g}% per annum."


def _convert_source_scheme(source: dict, rules: list[dict], documents: list[dict], source_info: dict | None) -> dict:
    source_info = source_info or {}
    source_text = " ".join(
        str(value or "") for value in (source.get("summary"), source.get("benefit_summary"))
    ).lower()
    min_rate, interest_note = _format_rate_note(
        source.get("interest_rate_min"), source.get("interest_rate_max")
    )
    max_amount = _json_value(source.get("max_amount"))
    if max_amount is not None:
        max_amount = float(max_amount)
    min_amount = _json_value(source.get("min_amount"))
    if min_amount is not None:
        min_amount = float(min_amount)

    term_min, term_max = source.get("tenure_months_min"), source.get("tenure_months_max")
    repayment = "Not specified in the source record."
    if term_min is not None and term_max is not None and term_min == term_max:
        repayment = f"{term_min} months"
    elif term_min is not None and term_max is not None:
        repayment = f"{term_min} to {term_max} months"

    code = re.sub(r"[^A-Z0-9_-]", "_", source["slug"].upper())
    financial = {
        "scheme_type": source.get("scheme_type"),
        "loan_type": (source.get("scheme_type") or "financial assistance").replace("_", " ").title(),
        "min_amount": min_amount,
        "max_amount": max_amount,
        "interest_rate_pct": min_rate,
        "interest_rate_min_pct": _json_value(source.get("interest_rate_min")),
        "interest_rate_max_pct": _json_value(source.get("interest_rate_max")),
        "interest_note": interest_note,
        "subsidy_pct": float(source["subsidy_percent"]) if source.get("subsidy_percent") is not None else 0,
        "repayment": repayment,
        "collateral_free": True if re.search(r"collateral[- ]free|no collateral", source_text) else None,
        "collateral_note": (
            "Collateral-free, as stated in the source record."
            if re.search(r"collateral[- ]free|no collateral", source_text)
            else "Collateral terms are not specified in the source record."
        ),
        "assistance": source.get("benefit_summary") or source.get("summary") or "",
        "ease": 3,
        "indicative": True,
        "processing_time_days": source.get("processing_time_days"),
        "application_mode": source.get("application_mode"),
    }

    return {
        "code": code,
        "name": source["name"],
        "authority": source_info.get("official_body") or source.get("agency") or "",
        "description": source.get("summary") or "",
        "benefit_summary": source.get("benefit_summary") or "",
        "source_url": source_info.get("source_url") or source.get("application_url") or "",
        "rules": rules,
        "financial": financial,
        "documents": [doc["name"] for doc in documents],
        "how_to_apply": {
            "channel": source.get("application_mode") or "See the official scheme portal.",
            "portal_url": source.get("application_url") or "",
            "steps": [],
        },
        "version": source.get("current_version") or 1,
        "last_verified": source_info.get("last_verified_at").date()
        if source_info.get("last_verified_at") is not None
        else None,
        "is_active": (source.get("status") or "").lower() == "active",
    }


def import_source_schemes(db: Session) -> int | None:
    bind = db.get_bind()
    if not SOURCE_TABLES.issubset(set(inspect(bind).get_table_names())):
        return None

    source_schemes = db.execute(
        text(
            """SELECT id, slug, name, agency, scheme_type, summary, benefit_summary,
                      min_amount, max_amount, interest_rate_min, interest_rate_max,
                      subsidy_percent, tenure_months_min, tenure_months_max,
                      processing_time_days, application_url, application_mode,
                      status, current_version
               FROM schemes ORDER BY name"""
        )
    ).mappings().all()
    if not source_schemes:
        return 0

    source_rules: dict[str, list[dict]] = {}
    for row in db.execute(
        text(
            "SELECT scheme_id, field, operator, value, label_human, is_hard_gate "
            "FROM scheme_rules ORDER BY id"
        )
    ).mappings():
        source_rules.setdefault(str(row["scheme_id"]), []).append(dict(row))

    source_docs: dict[str, list[dict]] = {}
    for row in db.execute(
        text("SELECT scheme_id, name FROM scheme_documents ORDER BY name")
    ).mappings():
        source_docs.setdefault(str(row["scheme_id"]), []).append(dict(row))

    source_metadata = {}
    for row in db.execute(
        text(
            """SELECT DISTINCT ON (scheme_id) scheme_id, official_body, source_url, last_verified_at
               FROM scheme_sources
               ORDER BY scheme_id, last_verified_at DESC NULLS LAST"""
        )
    ).mappings():
        source_metadata[str(row["scheme_id"])] = dict(row)

    existing_codes = set(db.scalars(select(Scheme.code)).all())
    imported = 0
    for source in source_schemes:
        source_id = str(source["id"])
        converted = _convert_source_scheme(
            source,
            _convert_rules(source_rules.get(source_id, [])),
            source_docs.get(source_id, []),
            source_metadata.get(source_id),
        )
        validate_rules(converted["rules"])
        if converted["code"] in existing_codes:
            continue
        db.add(Scheme(**converted))
        existing_codes.add(converted["code"])
        imported += 1
    return imported


def seed(db: Session) -> None:
    db.execute(
        delete(Scheme)
        .where(Scheme.code == "PM_SVANIDHI")
        .execution_options(synchronize_session="fetch")
    )
    db.commit()
    if not db.scalars(select(User).where(User.role == "admin")).first():
        if (
            len(settings.ADMIN_PASSWORD) < 12
            or not any(char.isupper() for char in settings.ADMIN_PASSWORD)
            or not any(char.islower() for char in settings.ADMIN_PASSWORD)
            or not any(char.isdigit() for char in settings.ADMIN_PASSWORD)
        ):
            raise RuntimeError(
                "Set ADMIN_PASSWORD to at least 12 characters with uppercase, lowercase, and a number "
                "before starting the app for the first time."
            )
        db.add(
            User(
                name=settings.ADMIN_NAME,
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                role="admin",
            )
        )
    imported = import_source_schemes(db)
    if imported is None:
        existing = set(db.scalars(select(Scheme.code)).all())
        for s in SCHEMES:
            if s["code"] not in existing:
                db.add(
                    Scheme(
                        **s,
                        version=1,
                        last_verified=None,
                        is_active=s["code"] != "STAND_UP_INDIA",
                    )
                )
        stand_up = db.scalars(select(Scheme).where(Scheme.code == "STAND_UP_INDIA")).first()
        if stand_up is not None:
            stand_up.is_active = False
    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed(session)
    print("Database ready. Admin:", settings.ADMIN_EMAIL)
