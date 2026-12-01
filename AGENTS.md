# NAVBAT development

- Work in this repository. Reuse Django conventions and keep frontend dependencies minimal.
- Maintain PLAN.md and update PROGRESS.md after verified milestones. Commit verified checkpoints to the assigned branch.
- Run `python manage.py test`, `python manage.py check`, and migration drift checks before shipping.
- Keep customer entry account-free. Scope organization reads and writes to membership. Keep ticket allocation and lifecycle transitions transactional.
- Cover essential functionality with real controls. Record any deferred scope and verification gaps.
