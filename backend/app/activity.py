from sqlalchemy.orm import Session

from .models import Activity, Registration


def record(admins: Session, actor: Registration, action: str) -> None:
    """Adds an activity entry to the shared registration database."""
    admins.add(Activity(actor_email=actor.email, action=action))
