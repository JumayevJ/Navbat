# Progress

- Created the implementation plan and initialized the local `codex/navbat` branch. GitHub reported an empty target repository.

## Queue and application milestone

- Added Django authentication, tenant-scoped dashboards, QR onboarding, ticket lifecycle, three customer languages, public serving display, staff analytics and platform administration.
- Verified a clean migration, no migration drift and six integration tests covering the queue lifecycle, two guest sessions, secure mutation methods, duplicate prevention, rate limits, and organization isolation.
- Added container configuration, a demo seed, API reference, setup guide, and competition brief.
- Deferred beyond MVP: background Web Push/SMS, stricter multi-browser abuse controls, organization-managed employees and operating hours, subscription billing, PostgreSQL and multi-instance deployment. The platform administrator can manage employee associations centrally.

## Demonstration and delivery checkpoint

- Installed the pinned dependencies in a clean virtual environment and launched Gunicorn with the application database and collected static assets.
- Seven Django integration tests pass. The migration check found no drift. Deployment checks reported only the optional HSTS subdomain and preload settings, which depend on domain ownership and deployment policy.
- A desktop staff session, two separate mobile browser sessions and the public display completed a live rehearsal. Independently decoded the downloaded QR and checked that 12 simultaneous requests received consecutive distinct tickets. Browser notification registration worked on localhost; physical phones and system notification delivery remain venue checks.
- Docker and Compose files are included. The execution host has no Docker runtime, so the image build and Compose startup remain unverified.
- GitHub publication requires a write-authorized Git credential. The repository was empty, the connector could not initialize it, and the local Git push had no credential. The local implementation is committed on `codex/navbat`.

## Staff analytics export

- Added a CSV download for completed-ticket counts and average wait and service times across the existing reporting periods. The export uses the same organization scope as the dashboard.
- Eight Django tests passed, including verification that anonymous visitors cannot download the report and staff cannot export another organization's totals. Django reported no configuration issues or migration drift.

## Portfolio demo and CI

- Recorded a 54-second walkthrough using a dedicated local database and sample data. Rehearsed QR entry, the staff call, the visitor's turn alert, service completion, and the CSV download.
- Added GitHub Actions checks for pull requests and pushes to the default branch. All eight Django tests, the configuration check, and the migration drift check passed locally.
