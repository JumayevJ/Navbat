# Navbat

**A digital queue for service desks, with QR entry and live ticket tracking.**

Navbat replaces an informal physical line with a browser-based workflow. Visitors can join a queue without creating an account and track their estimated wait. Staff can operate queues, track completion and review organization-scoped service analytics.

Built with Django, SQLite, server-rendered templates and native JavaScript.

[Quick start](#quick-start) · [Try the workflow](#try-the-workflow) · [Architecture](#architecture) · [Tests](#tests-and-verification)

## Implemented capabilities

- **Visitor:** join from a public URL or QR code, view ticket number, position, people ahead and estimated wait, or cancel the ticket from the original browser.
- **Staff:** register an organization, create and edit service queues, call the next visitor, pause/resume, skip, recall and complete tickets.
- **Public display:** show the current ticket and waiting count. Visitor, display and staff pages poll for updates.
- **Analytics:** completed ticket counts and average wait and service time for today, the current week and month; organization-scoped CSV export.
- **Access controls:** organization membership for staff, browser-session ownership for visitors, CSRF protection on state-changing requests, and rate limits on registration, login and join.
- **Interface:** Uzbek, Russian and English visitor pages, theme selection, in-page updates and optional browser notifications.

Queue operations use database transactions and uniqueness constraints to protect ticket numbering and active-ticket state.

## Quick start

Use Git and Python 3.13 to match the repository's CI and Docker configuration.

```bash
git clone https://github.com/JumayevJ/Navbat.git
cd Navbat
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` instead of `source`.

Open [http://localhost:8000](http://localhost:8000). The demo seed command creates two sample queues and prints a randomly generated staff password **only when it first creates the account**. Use a dedicated local database rather than real visitor records. No visitor tickets are created by the seed command.

### Docker

Copy [`.env.example`](.env.example) to `.env`, then run:

```bash
docker compose up --build
```

In another terminal:

```bash
docker compose exec navbat python manage.py seed_demo
```

Compose binds the service to loopback by default and persists the SQLite database in a Docker volume.

## Try the workflow

1. Sign in as the demo staff account and open **Student Help Desk**.
2. Select **Share QR**. Open the public queue URL in two separate browser profiles, and join once from each.
3. Check the ticket order and estimated wait. Joining again in the same session should return the existing active ticket.
4. In the staff desk select **Call next**, then **Complete**. Confirm the other visitor's queue position updates.
5. Open **Analytics** and download the CSV. The app reports completed tickets and timing for the staff member's organization.

Existing [repository walkthrough](https://github.com/user-attachments/assets/d8c837cc-19ba-4118-b87a-9b3cb3235148) (GitHub attachment from the previous README; not a hosted live application).

For a trusted LAN demonstration, set `NAVBAT_PUBLIC_ORIGIN` to the laptop's actual LAN URL and include that host in `NAVBAT_ALLOWED_HOSTS`, then run the development server on `0.0.0.0:8000`. Keep the demo on a trusted network; configure HTTPS for a public service. Browser system notifications require a secure context and user permission; polling and in-page updates work locally.

## Architecture

```mermaid
flowchart LR
    VISITOR["Visitor browser"] --> VIEWS["Django views"]
    STAFF["Staff dashboard"] --> VIEWS
    DISPLAY["Public display"] --> VIEWS
    VIEWS --> OPS["Transactional queue operations"]
    OPS --> DB[("SQLite")]
    VIEWS --> DB
```

| Component | Responsibility |
| --- | --- |
| [`navbat/models.py`](navbat/models.py) | Organizations, employees, services, queues, tickets, activity and rate-limit buckets |
| [`navbat/queue_ops.py`](navbat/queue_ops.py) | Transactional joins, cancellation and staff state transitions |
| [`navbat/views.py`](navbat/views.py) | Authorization, forms, QR generation, live reads and analytics |
| [`navbat/urls.py`](navbat/urls.py) | Browser and JSON API routes |
| [`navbat/templates/`](navbat/templates/) and [`navbat/static/`](navbat/static/) | Server-rendered UI and two-second polling |
| [`navbat/tests.py`](navbat/tests.py) | Django workflow and access-control tests |
| [`navbat/migrations/`](navbat/migrations/) | Database schema |

SQLite uses immediate write transactions, while database constraints enforce unique ticket numbers, at most one active ticket per browser per queue, and at most one called ticket per queue. Staff actions are recorded in the activity model.

## HTTP interface

| Method and path | Behavior |
| --- | --- |
| GET/POST `/q/{queue_uuid}/` | View/join a public queue; POST requires CSRF and browser identity initialized by GET |
| GET `/ticket/{ticket_uuid}/` | Show the ticket to the originating browser |
| POST `/ticket/{ticket_uuid}/cancel/` | Cancel an eligible visitor ticket |
| GET `/api/tickets/{ticket_uuid}/` | Return ticket status, position, people ahead, estimated wait and call state |
| GET `/api/queues/{queue_uuid}/` | Return public waiting count, current serving number and pause status |
| POST `/dashboard/{queue_uuid}/action/` | Authorized staff submit `next`, `pause`, `resume`, `skip`, `recall` or `complete` |
| GET `/dashboard/analytics/?format=csv` | Download organization-scoped analytics |

Membership and session checks apply to the corresponding private routes; the public display exposes queue state, not the private ticket record.

## Configuration

Compose loads `.env`; for non-Docker development export variables in the shell explicitly.

| Variable | Local example or action |
| --- | --- |
| `NAVBAT_DEBUG` | `1` for development only |
| `NAVBAT_PUBLIC_ORIGIN` | `http://localhost:8000` |
| `NAVBAT_ALLOWED_HOSTS` | `localhost,127.0.0.1` |
| `NAVBAT_SECRET_KEY` | Generate a unique secret for non-debug use; never commit it |
| `NAVBAT_TRUST_PROXY` | `0` locally; trust only a correctly configured reverse proxy |
| `NAVBAT_CONTACT_EMAIL` | Leave blank locally |
| `NAVBAT_DB` | Optional SQLite database file path |
| `NAVBAT_BIND` | `127.0.0.1` (Compose) |

Before public deployment, disable debug mode, set the real HTTPS origin and allowed hosts, generate a unique secret, configure TLS and protect Gunicorn from direct public access. The Django settings enable secure cookies and HTTPS redirect outside debug mode. Plan SQLite backups and schedule `python manage.py clearsessions` and `python manage.py prune_rates` in the deployment environment. Do not use demo credentials for production.

## Tests and verification

```bash
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
```

Tests cover multi-visitor queue transitions, duplicate join, pause/cancellation, tenant isolation, QR responses and CSRF, login rate limiting, analytics export and platform access.

The [December 5, 2026 CI run](https://github.com/JumayevJ/Navbat/actions/runs/47531305411) succeeded on commit `d3b946d` (default branch `codex/navbat`). Setup and commands were reviewed against code, pinned dependencies, the Dockerfile and workflow; the Django server was not independently launched during this documentation review.

## Current limitations and roadmap

- Browser identity prevents ordinary duplicate joins, not abuse across cleared cookies or separate browsers; strengthen abuse controls after measuring real usage.
- Estimated wait is a simple queue-position calculation using configured service minutes; it is not a prediction model.
- Polling requires an open page; system notification availability varies by browser and secure context.
- SQLite is suitable for this development/demo architecture; test concurrent writes, backup/restore and sustained load before a wider deployment.
- Add repeatable browser workflows and a fresh demonstration recording with sample data.

Existing planning materials: [IDEATHON.md](IDEATHON.md) · [PLAN.md](PLAN.md) · [PROGRESS.md](PROGRESS.md).
