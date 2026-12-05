# NAVBAT

[![Navbat CI](https://github.com/JumayevJ/Navbat/actions/workflows/ci.yml/badge.svg?branch=codex%2Fnavbat)](https://github.com/JumayevJ/Navbat/actions/workflows/ci.yml)

Navbat is a Django and SQLite queue management app for service desks. Visitors scan a QR code to join, follow their position in a browser, and see when it is their turn. Staff operate queues and export their organization’s analytics as CSV.

## Demo

https://github.com/user-attachments/assets/d8c837cc-19ba-4118-b87a-9b3cb3235148

This 54-second walkthrough uses sample data and follows one ticket from QR entry to the staff CSV export.

## Run locally

Use Git and Python 3.13 to match the project’s CI and Docker environment.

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

In Windows PowerShell, activate the virtual environment with `.\.venv\Scripts\Activate.ps1` in place of the `source` command.

Open [localhost:8000](http://localhost:8000). The seed command prints temporary staff credentials when it creates the demo account. Use a dedicated local database for the demo.

## Live Ideathon demo

1. Connect the staff laptop and two visitor phones to the same Wi-Fi or hotspot. Find the laptop’s LAN address with `ip -br -4 addr`.
2. Stop the local server. Set the following variables using the laptop’s actual address, then restart on all interfaces.

   ```bash
   export NAVBAT_PUBLIC_ORIGIN=http://192.168.1.23:8000
   export NAVBAT_ALLOWED_HOSTS=192.168.1.23,localhost,127.0.0.1
   python manage.py runserver 0.0.0.0:8000
   ```

3. On the laptop, sign in as the demo staff user and open **Student Help Desk → Share QR**. Open **Public display** in a second staff tab. Verify that the QR’s displayed URL opens on both phones.
4. Scan the QR from both phones and tap **Join the queue**. Tickets appear in arrival order. The second visitor sees one person ahead. Refresh or rejoin on the same browser to confirm the original ticket is retained.
5. Use **Call next**. The first phone and public display update within a few seconds. Select **Complete**. The second phone’s people-ahead count drops to zero. Use **Call next** again, then demonstrate **Skip**, **Recall**, or a visitor cancellation.
6. Use **Analytics** to show the completed count and wait and service times. The visitor pages offer Uzbek, Russian, and English.

If the network isolates connected devices, switch to a laptop or phone hotspot and update the QR origin. For a backup rehearsal on one computer, open the guest pages in two separate browser profiles. Browser system notifications require a secure origin and permission, and support varies by browser. The in-page call and approaching-turn messages work on local HTTP. Keep the ticket page open to receive updates.

## Docker and deployment

Copy `.env.example` to `.env` and run `docker compose up --build`. The default host binding is loopback. For a trusted LAN demo, set `NAVBAT_BIND=0.0.0.0` and configure the advertised LAN origin and host in `.env`. Run `docker compose exec navbat python manage.py seed_demo` after startup.

For a public deployment, generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(64))"`. Set `NAVBAT_DEBUG=0`, `NAVBAT_SECRET_KEY`, `NAVBAT_PUBLIC_ORIGIN=https://your-host`, `NAVBAT_ALLOWED_HOSTS=your-host`, and a real `NAVBAT_CONTACT_EMAIL`. Place the service behind a TLS reverse proxy that forwards the host and replaces incoming `X-Forwarded-Proto` and `X-Real-IP` with trusted values. Set `NAVBAT_TRUST_PROXY=1` only in that configuration and block direct public access to Gunicorn. The app uses secure cookies and HTTP-to-HTTPS redirects in this mode. Use `python manage.py createsuperuser` for access to `/platform/`. Back up the SQLite database with SQLite’s backup facility and schedule `python manage.py clearsessions` and `python manage.py prune_rates` regularly.

## Architecture

- `navbat/models.py` and `navbat/migrations/` define membership, organizations, services, queues, tickets, activity and rate limits.
- `navbat/queue_ops.py` implements transactional joins and staff actions. SQLite immediate write transactions serialize allocations. Constraints enforce unique numbers, one active ticket per browser per queue, and one called ticket per queue.
- `navbat/views.py` handles authorization, forms, QR generation and live reads. Django templates escape user content, staff POSTs require CSRF, visitor tickets are scoped to their browser session, and dashboard access is scoped by membership.
- `navbat/templates/` and `navbat/static/` serve the responsive interface. Public, guest and staff views refresh every two seconds.
- `IDEATHON.md` contains business and pitch materials. `PLAN.md` and `PROGRESS.md` track implementation and deferred scope.

Browser identity is a duplicate guard for ordinary use. Visitors can obtain a separate identity by using another browser or clearing cookies. The starter rate limit slows repeat requests. Public deployments should monitor abuse and add stronger controls if observed behavior warrants them.

## HTTP interface

| Method and route | Behavior |
| --- | --- |
| GET, POST `/q/{queue_uuid}/` | Get or join a public queue. GET initializes the browser session. POST requires CSRF and returns 302 to the visitor ticket or 409 if paused. |
| GET `/ticket/{ticket_uuid}/` | Render a ticket for its original browser session. |
| POST `/ticket/{ticket_uuid}/cancel/` | Cancel an active ticket owned by the current browser. |
| GET `/api/tickets/{ticket_uuid}/` | Return `number`, `status`, `position`, `ahead`, `eta` in minutes, `paused`, and `called_at`. Wait metrics are null outside waiting status. |
| GET `/api/queues/{queue_uuid}/` | Return public `waiting`, `serving`, and `paused` fields. |
| GET `/dashboard/{queue_uuid}/qr.png` | Generate the QR PNG for authorized staff. Add `?download` for an attachment. |
| GET `/dashboard/analytics/?format=csv` | Download organization-scoped completion counts and average wait and service times for today, this week, and this month. Staff can also use **Download CSV** on the Analytics page. |
| POST `/dashboard/{queue_uuid}/action/` | Authorized staff submit `action` and, for a ticket-specific action, `number`. Valid actions are `next`, `pause`, `resume`, `skip`, `recall`, and `complete`. |

Private responses use no-cache headers. Requests outside the authorized organization or visitor session get 404. Excessive sign-in, registration or join attempts get 429.

```bash
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
```
