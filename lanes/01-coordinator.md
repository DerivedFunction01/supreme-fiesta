# Lane 01-coordinator — Coordinator / watcher seat

Goal: Programme state from records; adoption decisions; S7/S8 enforcement.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission and pointers, no state lines. Programme state is read from the records, never restated here.

## Records of record

- **Reconciled programme state** — `RECONCILIATION.md` (lane verdicts, calibration census, standing forms; restated per reconciliation pass).
- **Register state** — `register/knowns.csv`, `register/counts.csv`; rules and stage contract in force — `register/RULES.md`, `register/CORE.md`, `register/MODELS.md`.
- **Gold-building form in force** — the draw specification, `register/draw-queue.md` / `register/draw-queue.csv`.
- **Run gate** — `CSV-RUN-PLAN.md` §2 (trigger items (a)–(e)); the bar in force stands in `register/CORE.md`.
- **Lane state** — each lane's pass reports (`pricing/`, `mining/`, `harvest/`) and its goal file's owed items (`lanes/`).
- **Programme goal file** — `~/workspace/goals/derivative-user-front-side-panel-campbell-replication/GOAL.md` (owed items in checkable form live there).
