"""Makes a registered person a super admin, or an end user again.

python make_admin.py name@example.com
python make_admin.py name@example.com --remove
"""

import sys

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Registration, create_tables

arguments = sys.argv[1:]
remove = "--remove" in arguments
emails = [argument for argument in arguments if argument != "--remove"]
if len(emails) != 1:
    sys.exit(__doc__)

create_tables()
with SessionLocal() as session:
    user = session.scalar(
        select(Registration).where(Registration.email == emails[0].strip().lower())
    )
    if not user:
        sys.exit(f"{emails[0]} is not registered. Register first, then run this again.")
    user.is_admin = not remove
    session.commit()
    print(f"{user.email} is {'no longer' if remove else 'now'} a super admin.")
