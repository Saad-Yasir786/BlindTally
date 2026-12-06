from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crypto import decrypt_text
from app.db import get_db
from app.deps import PathId, require_admin
from app.errors import ApiError, ok
from app.models import Ballot, Candidate, Election, User
from app.rules import iso, lock_election, state, utcnow, view
from app.schemas import CandidateIn, ElectionIn

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])

MAX_CANDIDATES = 50


@router.get("/users")
def list_users(
    limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0, le=1_000_000), db: Session = Depends(get_db)
):
    rows = db.scalars(select(User).order_by(User.id).limit(limit).offset(offset)).all()
    return ok(
        [
            {
                "id": u.id,
                "email": u.email,
                "role": u.role,
                "is_approved": u.is_approved,
                "student_id": decrypt_text(u.student_id_enc),
                "created_at": iso(u.created_at),
            }
            for u in rows
        ]
    )


@router.patch("/users/{user_id}/approve")
def approve_user(user_id: PathId, db: Session = Depends(get_db)):
    done = db.execute(update(User).where(User.id == user_id).values(is_approved=True).returning(User.id))
    if done.first() is None:
        raise ApiError(404)
    db.commit()
    return ok({"id": user_id, "is_approved": True})


@router.post("/elections", status_code=201)
def create_election(body: ElectionIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    e = Election(
        title=body.title,
        description=body.description,
        open_at=body.open_at,
        close_at=body.close_at,
        created_by=admin.id,
    )
    db.add(e)
    db.commit()
    data = view(e)
    data["candidates"] = []
    return ok(data)


@router.post("/elections/{election_id}/candidates", status_code=201)
def add_candidate(election_id: PathId, body: CandidateIn, db: Session = Depends(get_db)):
    e = lock_election(db, election_id)
    if e is None:
        raise ApiError(404)
    if state(e) == "closed":
        raise ApiError(409, "election is closed")
    if db.scalar(select(Ballot.id).where(Ballot.election_id == e.id).limit(1)) is not None:
        raise ApiError(409, "voting has started")
    count = db.scalar(select(func.count()).select_from(Candidate).where(Candidate.election_id == e.id))
    if count >= MAX_CANDIDATES:
        raise ApiError(409, "too many candidates")
    c = Candidate(election_id=e.id, name=body.name)
    db.add(c)
    try:
        db.commit()
    except IntegrityError as err:
        db.rollback()
        if getattr(err.orig, "pgcode", None) != "23505":
            raise
        raise ApiError(409, "candidate already exists")
    return ok({"id": c.id, "name": c.name})


@router.post("/elections/{election_id}/close")
def close_election(election_id: PathId, db: Session = Depends(get_db)):
    e = lock_election(db, election_id)
    if e is None:
        raise ApiError(404)
    if state(e) != "open":
        raise ApiError(409, "election is not open")
    e.closed_at = utcnow()
    db.commit()
    return ok(view(e))
