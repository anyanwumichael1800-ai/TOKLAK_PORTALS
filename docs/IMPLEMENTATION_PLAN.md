# Implementation plan

Phases follow EXECUTION_PROMPT.md §4. Each sprint: acceptance criteria → build → tests → security review → docs → tracker.

## Sprint 1 — Phase A Foundation ✅ (this delivery)
Acceptance criteria met: see FEATURE_TRACKER.md. Remaining Phase A items moved to Sprint 2.

## Sprint 2 — finish Foundation + first deploy
1. Deploy to Render with Supabase (DEPLOYMENT.md); confirm `/healthz`, register a real test school.
2. Email verification for new accounts (Resend), resend-verification screen.
3. Custom role editor (create role, tick permissions; system roles' core permissions locked).
4. HTMX for member actions (no full page reloads).
5. Session list / "log out other devices".

## Sprint 3 — Phase B Student & Family Core
Data model first (DATABASE_DESIGN.md "Next"): `students`, `families`, `guardians`, `guardian_relationships` (with custody flags), `enrollments` stub.
Workflows: register student (single / family), link verified guardian, add second child, child switcher, parent and student portals, Student 360 page.
Tests: guardian can see only linked children; custody restriction blocks a guardian; cross-school student id → 404.

## Sprint 4+ — Phase C Academic Operations
Academic years/terms (configurable, not hardcoded), classes, subjects, teacher assignments, timetable, attendance register, assessments, grading schemes (configurable), results with approval/publication history, report cards.

Then D → J in order. Each phase starts by updating this file with its sprint breakdown.

## Next actions (for whoever picks this up)
- Run the test suite: `python manage.py test tests`.
- Read KNOWN_ISSUES.md before starting Sprint 2.
