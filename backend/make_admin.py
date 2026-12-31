"""Makes a registered person a super admin, or an end user again.

python make_admin.py name@example.com
python make_admin.py name@example.com --remove
"""

import sys

from app.accounts import find_by_email, move
from app.database import AdminSession, UsersSession
from app.models import create_tables

arguments = sys.argv[1:]
remove = "--remove" in arguments
emails = [argument for argument in arguments if argument != "--remove"]
if len(emails) != 1:
    sys.exit(__doc__)

create_tables()
with AdminSession() as admins, UsersSession() as users:
    account = find_by_email(emails[0].strip().lower(), admins, users)
    if not account:
        sys.exit(f"{emails[0]} is not registered. Register first, then run this again.")
    if account.is_admin == remove:
        account = move(account, users if remove else admins, is_admin=not remove)
    print(f"{account.email} is {'an end user' if remove else 'a super admin'}.")
