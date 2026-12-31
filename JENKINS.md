# Jenkins: setup and demo guide

## What Jenkins does here

Every time code is pushed to GitHub, Jenkins runs the steps in [Jenkinsfile](Jenkinsfile):

```
Push to GitHub -> Check tools -> Install -> Test backend -> Build frontend -> Package (zip) -> Deploy
```

| Stage | What happens |
| --- | --- |
| Check tools | Confirms that Python, Node.js and Git are available |
| Install | Installs backend and frontend packages at the same time |
| Test backend | Runs 46 tests on a temporary PostgreSQL that is deleted afterwards |
| Build frontend | Turns the React code into files ready for a web server |
| Package | Saves the backend and built frontend as a zip you can download |
| Deploy | Updates the live site at http://localhost:8100 on this computer |

If a stage fails, the build turns red and the later stages do not run, so the live site keeps
the last good version. If a new version does not start, the previous one is started again.

| Site | Address | Shows |
| --- | --- | --- |
| Development | http://localhost:5173 | Your changes as soon as you save them |
| Live | http://localhost:8100 | The last version that passed every stage |

Both use the same database, so accounts and data are the same.

## Part 1: Set up (once, before the demo day)

### 1. Install Jenkins

Java 25 is already installed. Double-click `jenkins.msi` in Downloads and choose:

1. **Destination folder:** leave it as it is.
2. **Service logon:** "Run service as LocalSystem". This is the simplest choice for a demo on
   your own computer. It gives Jenkins full access to the computer, so a real server should
   use a separate account.
3. **Port:** type **8090** and click **Test Port**. Do not use 8080; another program on this
   computer already uses it.
4. **Java home:** `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot`
5. **Install**, then **Finish**.

### 2. Open Jenkins

1. Open http://localhost:8090.
2. The page shows the location of a file with the first password. Open that file in Notepad
   (run as administrator if Windows refuses) and paste the password into the page.
3. Choose **Install suggested plugins** and wait a few minutes.
4. Create your admin user. This is a Jenkins login, not a login for the registration site.

### 3. The project on GitHub

The code is at https://github.com/Raghuveer-undi/Registration_From. After changing something,
upload it from the `registration-form` folder:

```powershell
git add .
git commit -m "Describe the change"
git push
```

`.gitignore` keeps `backend/.env`, which holds the database password, off GitHub.

### 4. Create the Jenkins job

1. In Jenkins click **New Item**, type `registration-form`, choose **Pipeline**, click **OK**.
2. Under **Pipeline**, set **Definition** to **Pipeline script from SCM**.
3. **SCM:** Git. **Repository URL:**
   `https://github.com/Raghuveer-undi/Registration_From.git`
4. **Credentials:** none, because the repository is public. If you make it private, add your
   GitHub name and a GitHub personal access token as the password.
5. **Branch Specifier:** change `*/master` to `*/main`.
6. **Script Path:** `Jenkinsfile`. Click **Save**, then **Build Now**.

The first build must be started by hand. After it, Jenkins checks GitHub about every two
minutes and starts by itself.

### 5. Prepare the live site

Once per computer, from the `registration-form` folder. It saves the database settings where
Jenkins can read them. Run it again if the database password changes.

```powershell
backend\.venv\Scripts\python backend\deploy.py --setup
```

After restarting the computer, or Jenkins, click **Build Now** once to start the live site again.

## Part 2: The demo (about 10 minutes)

Before you start, run `start.bat`, open Jenkins, and make sure the last build is green.

**1. Show the application.** Register a user, log in, then log in as super admin.

> "This is a registration system. The frontend is React, the backend is FastAPI, and the data
> is stored in PostgreSQL."

**2. Explain the problem.**

> "Without automation, a developer must test and build by hand after every change, and can
> forget. Jenkins does it automatically, the same way every time."

**3. Show the Jenkinsfile.**

> "The pipeline is code, kept with the project. Each stage is one step."

**4. Click Build Now** and open the running build. Point to each stage as it turns green.
Open http://localhost:8100 to show the live site.
Then show **Test Result** (46 passed) and the zip under **Build Artifacts**.

**5. Change something visible.** In `frontend/src/LoginPage.jsx` change the text
`Use the email you registered with.`, save, commit and push. When the build is green, refresh
http://localhost:8100/login to show the new text.

> "I only pushed the code. Jenkins tested it and updated the live site."

**6. Break it on purpose.** In `backend/app/schemas.py`, line 21, change `min_length=6` to
`min_length=8`, save, and push:

```powershell
git commit -am "Change minimum password length"
git push
```

Wait up to two minutes, or click **Build Now**. **Test backend** turns red.

> "The rule is that six characters are allowed. The change broke it, a test caught it, and it
> was not deployed. The live site still works, so the mistake never reaches the users."

**7. Fix it.** This undoes the last commit. The build turns green again:

```powershell
git revert --no-edit HEAD
git push
```

## Questions you may be asked

**What is CI/CD?** Continuous integration tests and builds every change automatically.
Continuous deployment then puts every good version on the live site. This pipeline does both.
The live site here is on the same computer; a company would use a separate server.

**Why Jenkins?** It is free, open source, runs on your own computer and has many plugins.

**What is a Jenkinsfile?** A text file that describes the pipeline and is versioned with the code.

**How does Jenkins know the code changed?** It checks GitHub every two minutes (`pollSCM`).
With a public address, GitHub could notify Jenkins immediately with a webhook.

**Do the tests touch real data?** No. `backend/ci_tests.py` creates a temporary PostgreSQL
with a random password and deletes it afterwards.

**Where are the passwords?** In `backend/.env`, and in `C:\ProgramData\RegistrationForm\.env` for the live
site. Both are only on this computer, not on GitHub.

## If something goes wrong

Open the build and click **Console Output**; the reason is near the end.

| Message | What to do |
| --- | --- |
| `python` or `node` is not recognized | Restart the Jenkins service in the Windows Services app |
| `Couldn't find any revision to build` | Set the branch to `*/main` in the job |
| `PostgreSQL was not found` | PostgreSQL must be installed in `C:\Program Files\PostgreSQL` |
| `initdb.exe failed` or `pg_ctl.exe failed` | In Windows Services, open Jenkins, **Log On**, and use your Windows account instead of LocalSystem |
| `The live site is not set up` | Do step 5 of Part 1, then **Build Now** |
| `Port 8100 is used by another program` | Close that program, then **Build Now** |
| http://localhost:8100 does not open | **Build Now**. Its log is `live.log` in the newest folder in `C:\ProgramData\RegistrationForm\releases` |
| Jenkins page does not open | Start the Jenkins service in the Windows Services app |
