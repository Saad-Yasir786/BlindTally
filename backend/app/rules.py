from datetime import datetime, timezone

from sqlalchemy import select

from app.models import Election


def utcnow():
    return datetime.now(timezone.utc)


def lock_election(db, election_id, shared=False):
    return db.scalar(select(Election).where(Election.id == election_id).with_for_update(read=shared))


def iso(dt):
    return dt.astimezone(timezone.utc).isoformat() if dt is not None else None


def state(e):
    if e.closed_at is not None or utcnow() >= e.close_at:
        return "closed"
    if utcnow() < e.open_at:
        return "scheduled"
    return "open"


def view(e, voted=False):
    return {
        "id": e.id,
        "title": e.title,
        "description": e.description,
        "open_at": iso(e.open_at),
        "close_at": iso(e.close_at),
        "state": state(e),
        "has_voted": voted,
    }
