# NAVBAT implementation plan

NAVBAT gives visitors a virtual place in line and lets staff operate the queue from an ordinary browser. Campus service desks are the first pilot hypothesis.

| Milestone | Architecture | Acceptance |
| --- | --- | --- |
| Queue and identity | Django authentication, relational data, transactional allocation, signed browser identity through Django sessions | Staff register and sign in. Guests get one active ticket per queue. Concurrent joins receive distinct sequential numbers. Cross-organization actions are denied. |
| Browser experience | Server-rendered responsive templates, QR PNGs, and two-second live refresh | Two guests can scan the same QR and see changing positions, estimates and call alerts. Staff can call, skip, recall and complete. Public display updates with them. |
| Staff reporting | CSV serialization of the analytics dashboard totals | Signed-in staff can download the same totals they see on the dashboard. Downloads include only their organization's data. |
| Portfolio demo and CI | Recorded demo with sample data and a read-only GitHub Actions workflow | The README shows the QR-to-CSV flow. Every pull request runs the Django tests, configuration check, and migration drift check. |
| Demonstration and delivery | Repeatable seed command, migration, container configuration, integration tests and demo runbook | A new checkout starts from documented instructions, critical tests pass, and the Codex branch and ZIP are available. |

The first deployment uses SQLite and one application process on a persistent volume. A multi-instance rollout needs PostgreSQL and queue row locking, shared rate limits, and measured polling load. See PROGRESS.md for scope and verification.
