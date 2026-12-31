# Registration form

A React and Tailwind CSS form that saves registrations to PostgreSQL through a FastAPI backend.
It is a separate project from the maintenance portal and does not use its database.

Needs Python 3.10+, Node.js 20.19+ and a running PostgreSQL server.

## Set up once

In PowerShell, from `registration-form\backend`:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Then choose where the data goes.

**A separate PostgreSQL server just for this form.** It needs PostgreSQL installed but not
its password. It uses port 5433, and its files are in `registration-form-db` in your user
folder. Back that folder up only while the server is stopped (`local_db.py stop`).

```powershell
.venv\Scripts\python local_db.py setup
.venv\Scripts\python create_db.py
```

**Or your existing PostgreSQL server.** Enter your PostgreSQL password when asked (it is tested, then saved in `.env`), then
create the database:

```powershell
.venv\Scripts\python set_password.py
.venv\Scripts\python create_db.py
```

From `registration-form\frontend`:

```powershell
npm install
```

## Run

Double-click `start.bat`. It creates the database if needed, starts both servers and
opens the form. Or start them yourself:

Backend, from `registration-form\backend` (it creates the table on first start):

```powershell
.venv\Scripts\python local_db.py start
.venv\Scripts\python -m uvicorn app.main:app --port 8000 --reload
```

Frontend, in a second terminal from `registration-form\frontend`:

```powershell
npm run dev
```

Open http://localhost:5173. The API documentation is at http://localhost:8000/docs.

## The two areas

Everyone logs in at `/login`. Super admins are then taken to their own area and everyone else
to the end-user area. The API refuses end users every super admin feature.

| End users | |
| --- | --- |
| `/register`, `/login`, `/forgot-password` | Registration, login and password reset |
| `/` | Dashboard with announcements and latest requests |
| `/requests` | Send support requests and read the replies |
| `/profile` | Change name, phone and password |

| Super admins | |
| --- | --- |
| `/superadmin` | Dashboard with totals |
| `/superadmin/users` | Search, view and edit users, block them or change their role |
| `/superadmin/requests` | Answer support requests |
| `/superadmin/announcements` | Publish and delete announcements |
| `/superadmin/activity` | Log of changes made by super admins |

A super admin can promote others on the user's page. To make the first one, register, then
from `registration-form\backend` run (add `--remove` to undo it):

```powershell
.venv\Scripts\python make_admin.py name@example.com
```

## Password reset email

Until email is set up, the reset link is shown in the backend window instead of being
sent. To send real emails, copy the `APP_URL` and `SMTP_` lines from `backend/.env.example`
into `backend/.env`, fill them in and restart. Gmail needs an
[app password](https://support.google.com/accounts/answer/185833), not your normal one.

Links work once, for 30 minutes. A new one can be requested once a minute.

## Where the data goes

Two databases on the same PostgreSQL server:

| `admin_db` | |
| --- | --- |
| `registrations` | Super admin accounts |
| `login_sessions`, `password_resets` | Super admins who are signed in, and their unused reset links |
| `announcements`, `activity_log` | Announcements, and changes made by super admins |

| `endusers_db` | |
| --- | --- |
| `registrations` | End-user accounts. Everyone who registers starts here |
| `login_sessions`, `password_resets` | The same as above, for end users |
| `support_requests` | Support requests and replies |

Making someone a super admin moves their account to `admin_db`, and back again if it is undone.
The account keeps its ID and password, and the person has to log in again. Always do this on
the user's page or with `make_admin.py`, not by editing the tables. Back up both databases
together. Sessions last 12 hours.

Passwords are stored only as scrypt hashes, and session and reset tokens only as
SHA-256 hashes. Ten login attempts per email are allowed every 15 minutes.

## Test

From `registration-form\backend`, with `.env` filled in. Test rows are rolled back.

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

## Jenkins

`Jenkinsfile` tests, builds and packages the project. [JENKINS.md](JENKINS.md) explains the
setup and a demo.
