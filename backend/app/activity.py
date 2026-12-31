from sqlalchemy.orm import Session

from .models import Activity, Registration


def record(admins: Session, actor: Registration, action: str) -> None:
    """Adds a log entry that is saved in admin_db by the next commit."""
    admins.add(Activity(actor_email=actor.email, action=action))
