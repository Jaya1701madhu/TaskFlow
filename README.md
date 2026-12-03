# TaskFlow — Project & Task Management

A responsive full-stack project management application built with Django, Django REST Framework, PostgreSQL and Bootstrap. It demonstrates normalized relational data, REST APIs, policy-based access control (PBAC), automated tests, Docker Compose and GitHub Actions.

## Features
- Registration, login and logout
- Dashboard statistics: total/active projects, total/completed/pending tasks
- Project listing and details; create projects
- Task creation, assignment and status updates
- REST API with pagination, search, ordering and validation
- JWT access/refresh token endpoints and Swagger documentation
- PBAC authorization based on subject/resource attributes (no role-based authorization)
- Docker Compose, PostgreSQL, migrations, pytest and CI workflow

## Architecture
`config/` contains settings and URL routing. `workspaces/models.py` defines normalized entities. `serializers.py` validates API input. `api.py` exposes REST resources. `pbac.py` evaluates policies. `web.py` contains web presentation views. Templates are in `templates/`.

### Data model
- **User**: Django's built-in user identity.
- **Project**: belongs to one owner; has a status and timestamps.
- **ProjectMembership**: many-to-many association between users and projects, unique per pair.
- **Task**: belongs to one project; optionally assigned to a user; records its creator, status, priority and due date.
- **Policy**: maps an action to a subject scope. The engine evaluates whether the authenticated subject is the project owner, a project member, or the task assignee.

Foreign keys enforce referential integrity. Membership and policy uniqueness constraints prevent duplicate records. Indexes support project/status and assignee/status filtering. Task rows are not duplicated for each member.

## PBAC authorization model
Authorization is expressed as policies over **subject attributes**, **action**, and **resource relationships**. For example, a task assignee can update task status, a project member can create tasks, and only the project owner can delete a project. Policies are stored in the `Policy` table and seeded by migration `0002_seed_policies.py`. This is not RBAC: users are not assigned roles, and authorization is not determined by a role label. Add or deactivate policies through Django admin or the database.

## Run locally with Docker (recommended)
Prerequisites: Docker Desktop (Windows/Mac) or Docker Engine + Compose plugin (Linux).

1. Extract the repository and open a terminal in the `taskflow` folder.
2. Copy the sample environment file:
   - Windows PowerShell: `Copy-Item .env.example .env`
   - macOS/Linux: `cp .env.example .env`
3. For local evaluation, the sample values work. For deployment, replace `SECRET_KEY` and database credentials.
4. Start everything: `docker compose up --build`
5. Open `http://localhost:8000/` and register a user.
6. API documentation: `http://localhost:8000/api/docs/`.
7. Admin: create a superuser with `docker compose exec web python manage.py createsuperuser`, then open `http://localhost:8000/admin/`.

Stop containers with `Ctrl+C`, then `docker compose down`. To delete the local database volume as well, use `docker compose down -v` (destructive).

## Run without Docker
Python 3.12+ is required. Create a virtual environment, install dependencies, then run migrations and the development server. Without `POSTGRES_HOST`, SQLite is used for quick local development.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## API
Base URL: `/api/`. All endpoints except registration and token issuance require authentication.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Register |
| POST | `/api/token/` | Obtain JWT access/refresh pair |
| POST | `/api/token/refresh/` | Refresh access token |
| GET/POST | `/api/projects/` | List/create projects |
| GET/PATCH/PUT/DELETE | `/api/projects/{id}/` | Project detail/update/delete |
| POST | `/api/projects/{id}/members/` | Add project member (owner policy) |
| GET/POST | `/api/tasks/` | List/create tasks |
| GET/PATCH/PUT/DELETE | `/api/tasks/{id}/` | Task detail/update/delete |
| PATCH | `/api/tasks/{id}/status/` | Update task status |
| GET | `/api/schema/` | OpenAPI schema |
| GET | `/api/docs/` | Swagger UI |

JWT usage: obtain a token from `/api/token/`, then send `Authorization: Bearer <access>`.
List endpoints support `page`, `search`, `ordering` and field filters (`status`, `priority`, `project`, `assignee` as applicable). Example: `/api/tasks/?search=design&ordering=due_date&page=1`.

API responses use DRF's standard JSON representation and pagination envelope. Validation failures return HTTP 400, unauthenticated requests 401, unauthorized actions 403, missing resources 404, and successful creation 201.

## Tests
Run `pytest` (or `docker compose exec web pytest`). Tests cover project creation, assignee policy evaluation and denial of unrelated users. The CI workflow installs dependencies, migrates a PostgreSQL service and runs pytest on pushes and pull requests.

## Environment variables
| Variable | Purpose |
|---|---|
| `DEBUG` | Enable Django debug mode (`1` for local only) |
| `SECRET_KEY` | Django secret key |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `POSTGRES_DB` | Database name |
| `POSTGRES_USER` | Database user |
| `POSTGRES_PASSWORD` | Database password |
| `POSTGRES_HOST` | Database hostname (`db` in Compose) |
| `POSTGRES_PORT` | PostgreSQL port |

## Assumptions and trade-offs
- A user may own multiple projects and join multiple other projects.
- A task belongs to exactly one project; an assignee must be a member or owner of that project.
- Project owners manage project lifecycle and memberships. Project members can contribute tasks. Task assignees can update their task status.
- Django templates and Bootstrap keep the client simple and responsive without a separate SPA build pipeline.
- JWT is provided for API clients; browser pages use Django's secure session authentication and CSRF protection.
- Email, file uploads, real-time collaboration and Redis are intentionally excluded to keep the core assignment focused.
- For production deployment, set secure cookies, HTTPS, a managed PostgreSQL instance, secret management, rate limiting and structured log aggregation.

## Git history suggestion
Do not submit one giant commit. After extracting the project, initialize Git and commit in logical stages. Suggested commit messages:
1. `chore: initialize Django project and Docker configuration`
2. `feat: add normalized project and task data models`
3. `feat: implement PBAC policy engine and seed policies`
4. `feat: add authentication and REST project APIs`
5. `feat: add task APIs and status workflow`
6. `feat: build responsive dashboard and project UI`
7. `test: add API and PBAC tests`
8. `ci: add GitHub Actions test workflow`
9. `docs: document setup architecture and API usage`

## Before submission
- Change sample secrets and credentials if deploying publicly.
- Run the app and tests on your machine.
- Create at least 5 meaningful Git commits as you review the implementation; do not claim commits you did not make.
- Be prepared to explain the PBAC engine, database relationships, API status codes, pagination and Docker setup.
