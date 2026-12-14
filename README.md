# Campus Help Desk Management System

Flask + MySQL help desk where students raise tickets and administrators respond.
Includes pytest tests, a Jenkins pipeline and Docker Compose deployment.

## Features
- **Student:** register, log in/out, dashboard with status counts, submit tickets (7 categories, Low/Medium/High priority), list and filter own tickets, see status (Open, In Progress, Resolved, Closed), admin responses, submission and update dates.
- **Admin:** overview dashboard, filter all tickets by status/category/priority, reply to tickets, change status.
- Security: hashed passwords, CSRF protection, role checks, students only see their own tickets.

## Project structure
```
app/            Flask package (models, forms, routes/, templates/, static/)
tests/          pytest unit and integration tests
config.py       Settings (reads env vars)
run.py          Entry point
Dockerfile, docker-compose.yml, entrypoint.sh, Jenkinsfile
```

## 1. Run the tests (no MySQL needed, uses in-memory SQLite)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pytest
```
If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## 2. Run locally (quick, SQLite)
```powershell
$env:FLASK_APP="run.py"
flask init-db
flask create-admin
python run.py
```
Open http://localhost:5000

## 3. Run with Docker (MySQL included)
Install Docker Desktop, then:
```powershell
docker compose up --build
```
Open http://localhost:5000. Default admin: `admin@campus.edu` / `Admin@123`
(change via `ADMIN_EMAIL` / `ADMIN_PASSWORD` / `SECRET_KEY` environment variables before real use).
Stop with `docker compose down` (add `-v` to delete the database).

To run only MySQL in Docker and the app from VS Code:
```powershell
docker compose up -d db
$env:DATABASE_URL="mysql+pymysql://helpdesk:helpdesk_pass@localhost:3306/helpdesk"
```
(add `ports: ["3306:3306"]` to the `db` service first).

## 4. GitHub
```powershell
git init
git add .
git commit -m "Initial commit: Campus Help Desk"
git branch -M main
git remote add origin https://github.com/<your-username>/campus-helpdesk.git
git push -u origin main
```

## 5. Jenkins
1. Install Jenkins on Windows with the Git, Pipeline and JUnit plugins. Python 3.11+ and Docker Desktop must be installed on the same machine and on the PATH for the Jenkins service account.
2. New Item -> **Pipeline** -> Pipeline script from SCM -> Git -> your GitHub repo URL, branch `*/main`, script path `Jenkinsfile`.
3. Optional: add a GitHub webhook (`http://<jenkins-host>:8080/github-webhook/`) and enable "GitHub hook trigger", or use "Poll SCM".
4. Pipeline stages: Checkout -> Install dependencies -> Run tests (JUnit report + coverage) -> Build Docker image -> Deploy with Docker Compose.

The Deploy stage runs `docker compose up -d --build`, so the app is available on port 5000 of the Jenkins machine.

## Test summary
19 tests: model unit tests, authentication, ticket creation/validation, access control, and a full student -> admin -> student integration flow.
