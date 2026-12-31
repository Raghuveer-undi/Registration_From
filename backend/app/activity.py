from sqlalchemy.orm import Session

from .models import Activity, Registration


def record(session: Session, actor: Registration, action: str) -> None:
    """Adds a log entry that is saved together with the change it describes."""
    session.add(Activity(actor_email=actor.email, action=action))
