from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crypto import open_choice, seal_choice
from app.db import get_db
from app.deps import PathId, current_user, require_member
from app.errors import ApiError, ok
from app.limits import limit
from app.models import Ballot, Candidate, Election, Participation, User
from app.rules import lock_election, state, view
from app.schemas import VoteIn

router = APIRouter(prefix="/elections", tags=["voting"])


@router.post("/{election_id}/vote", status_code=201, dependencies=[Depends(limit("vote", 30, 60))])
def vote(election_id: PathId, body: VoteIn, user: User = Depends(require_member), db: Session = Depends(get_db)):
    if not user.is_approved:
        raise ApiError(403, "account not approved")
    e = lock_election(db, election_id, shared=True)
    if e is None:
        raise ApiError(404)
    if state(e) != "open":
        raise ApiError(409, "election is not open")
    ok_candidate = db.scalar(
        select(Candidate.id).where(Candidate.id == body.candidate_id, Candidate.election_id == e.id)
    )
    if ok_candidate is None:
        raise ApiError(400, "invalid candidate")
    db.add(Participation(election_id=e.id, user_id=user.id))
    db.add(Ballot(election_id=e.id, choice_enc=seal_choice(ok_candidate, e.open_at.timestamp())))
    try:
        db.commit()
    except IntegrityError as err:
        db.rollback()
        if getattr(err.orig.diag, "constraint_name", None) != "uq_participation_election_user":
            raise
        raise ApiError(409, "already voted")
    return ok({"election_id": e.id})


@router.get("/{election_id}/results")
def results(election_id: PathId, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e = db.get(Election, election_id)
    if e is None:
        raise ApiError(404)
    if state(e) != "closed":
        raise ApiError(403, "results are not available yet")
    tokens = db.scalars(select(Ballot.choice_enc).where(Ballot.election_id == e.id).order_by(func.random())).all()
    tally = Counter(open_choice(t) for t in tokens)
    voters = db.scalar(select(func.count()).select_from(Participation).where(Participation.election_id == e.id))
    cands = db.scalars(select(Candidate).where(Candidate.election_id == e.id)).all()
    rows = [{"candidate_id": c.id, "name": c.name, "votes": tally.get(c.id, 0)} for c in cands]
    rows.sort(key=lambda r: (-r["votes"], r["name"]))
    return ok({"election": view(e), "total_ballots": len(tokens), "total_voters": voters, "results": rows})
