from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Scheme, SearchLog, User
from ..schemas import MatchIn
from ..services.engine import match_schemes
from ..services.profile_extractor import build_profile
from ..services.ranking import PRIORITIES

router = APIRouter(prefix="/api", tags=["matching"])


@router.get("/meta")
def meta():
    """Static options used by the frontend (priorities for the dropdown)."""
    return {"priorities": [{"value": k, "label": v} for k, v in PRIORITIES.items()]}


@router.post("/match")
def run_match(data: MatchIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not data.text.strip() and not data.overrides:
        raise HTTPException(422, "Please describe your business situation first.")

    profile, source = build_profile(data.text, data.overrides)
    priority = data.priority if data.priority in PRIORITIES else profile.get("priority") or "balanced"

    schemes = [s.to_dict() for s in db.scalars(select(Scheme).where(Scheme.is_active.is_(True))).all()]
    result = match_schemes(profile, schemes, priority, data.text)
    result["profile_source"] = source

    top = result["eligible"][0] if result["eligible"] else None
    db.add(
        SearchLog(
            user_id=user.id,
            query_text=data.text.strip(),
            profile=profile,
            priority=priority,
            n_eligible=result["summary"]["eligible"],
            n_needs_info=result["summary"]["needs_info"],
            n_not_eligible=result["summary"]["not_eligible"],
            top_scheme_code=top["code"] if top else None,
            top_scheme_name=top["name"] if top else None,
        )
    )
    db.commit()
    return result


@router.get("/match/history")
def history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(
        select(SearchLog).where(SearchLog.user_id == user.id).order_by(SearchLog.created_at.desc()).limit(50)
    ).all()
    return [
        {
            "id": r.id,
            "query_text": r.query_text,
            "profile": r.profile,
            "priority": r.priority,
            "n_eligible": r.n_eligible,
            "n_needs_info": r.n_needs_info,
            "n_not_eligible": r.n_not_eligible,
            "top_scheme_name": r.top_scheme_name,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
