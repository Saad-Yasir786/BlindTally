from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import PathId, current_user
from app.errors import ApiError, ok
from app.models import Candidate, Election, Participation, User
from app.rules import view

router = APIRouter(prefix="/elections", tags=["elections"])


@router.get("")
def list_elections(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Election).order_by(Election.open_at.desc(), Election.id.desc()).limit(100)).all()
    voted = set(db.scalars(select(Participation.election_id).where(Participation.user_id == user.id)))
    return ok([view(e, e.id in voted) for e in rows])


@router.get("/{election_id}")
def get_election(election_id: PathId, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e = db.get(Election, election_id)
    if e is None:
        raise ApiError(404)
    voted = db.scalar(
        select(Participation.id).where(Participation.election_id == e.id, Participation.user_id == user.id)
    )
    cands = db.scalars(select(Candidate).where(Candidate.election_id == e.id).order_by(Candidate.id)).all()
    data = view(e, voted is not None)
    data["candidates"] = [{"id": c.id, "name": c.name} for c in cands]
    return ok(data)
