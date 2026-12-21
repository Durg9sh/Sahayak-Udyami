from collections import Counter
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_admin
from ..models import AuditLog, Scheme, SearchLog, User
from ..schemas import SchemeIn, UserOut, UserPatch
from ..utils import utcnow, verification_state

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _audit(db: Session, admin: User, action: str, target: str, detail: str = "") -> None:
    db.add(AuditLog(admin_id=admin.id, admin_email=admin.email, action=action, target=target, detail=detail))


# ------------------------------------------------------------------ dashboard

@router.get("/stats")
def stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_searches = db.scalar(select(func.count(SearchLog.id))) or 0
    no_match = db.scalar(select(func.count(SearchLog.id)).where(SearchLog.n_eligible == 0)) or 0

    schemes = db.scalars(select(Scheme)).all()
    states = Counter(verification_state(s.last_verified) for s in schemes)

    # searches per day for the last 14 days
    start = utcnow() - timedelta(days=13)
    logs = db.scalars(select(SearchLog).where(SearchLog.created_at >= start)).all()
    per_day = Counter(l.created_at.date() for l in logs)
    today = date.today()
    daily = [
        {"label": (today - timedelta(days=i)).strftime("%d %b"), "value": per_day.get(today - timedelta(days=i), 0)}
        for i in range(13, -1, -1)
    ]

    recent = db.scalars(select(SearchLog).order_by(SearchLog.created_at.desc()).limit(500)).all()
    cat = Counter((l.profile or {}).get("category") or "Not stated" for l in recent)
    sector = Counter((l.profile or {}).get("sector") or "Not stated" for l in recent)

    top_rows = db.execute(
        select(SearchLog.top_scheme_name, func.count(SearchLog.id))
        .where(SearchLog.top_scheme_name.is_not(None))
        .group_by(SearchLog.top_scheme_name)
        .order_by(func.count(SearchLog.id).desc())
        .limit(6)
    ).all()

    return {
        "totals": {
            "users": total_users,
            "searches": total_searches,
            "schemes": len(schemes),
            "active_schemes": sum(1 for s in schemes if s.is_active),
            "no_match_searches": no_match,
        },
        "verification": {
            "verified": states.get("verified", 0),
            "stale": states.get("stale", 0),
            "unverified": states.get("unverified", 0),
        },
        "searches_per_day": daily,
        "by_category": [{"label": k, "value": v} for k, v in cat.most_common()],
        "by_sector": [{"label": k.replace("_", " "), "value": v} for k, v in sector.most_common()],
        "top_schemes": [{"label": n, "value": c} for n, c in top_rows],
    }


# ------------------------------------------------------------------ schemes

@router.get("/schemes")
def list_schemes(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return [s.to_dict() for s in db.scalars(select(Scheme).order_by(Scheme.name)).all()]


@router.post("/schemes", status_code=201)
def create_scheme(data: SchemeIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    code = data.code.upper()
    if db.scalars(select(Scheme).where(Scheme.code == code)).first():
        raise HTTPException(409, f"A scheme with code {code} already exists")
    scheme = Scheme(**data.model_dump(exclude={"code"}), code=code, version=1, last_verified=None)
    db.add(scheme)
    _audit(db, admin, "scheme.create", code, scheme.name)
    db.commit()
    db.refresh(scheme)
    return scheme.to_dict()


@router.put("/schemes/{scheme_id}")
def update_scheme(scheme_id: int, data: SchemeIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(404, "Scheme not found")
    new_code = data.code.upper()
    clash = db.scalars(select(Scheme).where(Scheme.code == new_code, Scheme.id != scheme_id)).first()
    if clash:
        raise HTTPException(409, f"A scheme with code {new_code} already exists")
    for key, value in data.model_dump(exclude={"code"}).items():
        setattr(scheme, key, value)
    scheme.code = new_code
    scheme.version += 1  # every edit creates a new version...
    scheme.last_verified = None  # ...and must be re-verified against the official source
    _audit(db, admin, "scheme.update", new_code, f"now version {scheme.version}")
    db.commit()
    db.refresh(scheme)
    return scheme.to_dict()


@router.post("/schemes/{scheme_id}/verify")
def verify_scheme(scheme_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(404, "Scheme not found")
    scheme.last_verified = date.today()
    _audit(db, admin, "scheme.verify", scheme.code, f"verified on {scheme.last_verified.isoformat()}")
    db.commit()
    db.refresh(scheme)
    return scheme.to_dict()


@router.patch("/schemes/{scheme_id}/active")
def toggle_scheme(scheme_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(404, "Scheme not found")
    scheme.is_active = not scheme.is_active
    _audit(db, admin, "scheme.activate" if scheme.is_active else "scheme.deactivate", scheme.code)
    db.commit()
    db.refresh(scheme)
    return scheme.to_dict()


@router.delete("/schemes/{scheme_id}", status_code=204)
def delete_scheme(scheme_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(404, "Scheme not found")
    _audit(db, admin, "scheme.delete", scheme.code, scheme.name)
    db.delete(scheme)
    db.commit()


# ------------------------------------------------------------------ users

@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.scalars(select(User).order_by(User.created_at.desc())).all()


@router.patch("/users/{user_id}", response_model=UserOut)
def patch_user(user_id: int, data: UserPatch, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    if user.id == admin.id and (data.role == "user" or data.is_active is False):
        raise HTTPException(400, "You cannot remove your own admin access or disable your own account")
    changes = []
    if data.role is not None and data.role != user.role:
        user.role = data.role
        changes.append(f"role={data.role}")
    if data.is_active is not None and data.is_active != user.is_active:
        user.is_active = data.is_active
        changes.append(f"active={data.is_active}")
    if changes:
        _audit(db, admin, "user.update", user.email, ", ".join(changes))
    db.commit()
    db.refresh(user)
    return user


# ------------------------------------------------------------------ activity

@router.get("/searches")
def recent_searches(limit: int = 100, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    limit = max(1, min(limit, 500))
    rows = db.execute(
        select(SearchLog, User.email)
        .join(User, User.id == SearchLog.user_id, isouter=True)
        .order_by(SearchLog.created_at.desc())
        .limit(limit)
    ).all()
    return [
        {
            "id": log.id,
            "user_email": email or "-",
            "query_text": log.query_text,
            "profile": log.profile,
            "priority": log.priority,
            "n_eligible": log.n_eligible,
            "n_needs_info": log.n_needs_info,
            "n_not_eligible": log.n_not_eligible,
            "top_scheme_name": log.top_scheme_name,
            "created_at": log.created_at.isoformat(),
        }
        for log, email in rows
    ]


@router.get("/audit")
def audit_log(limit: int = 100, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    limit = max(1, min(limit, 500))
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [
        {
            "id": r.id,
            "admin_email": r.admin_email,
            "action": r.action,
            "target": r.target,
            "detail": r.detail,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
