# Subsequent development plan

Baseline: 7b58a28a383359ed5721e1eb9c41814ce5f121b5. Historical CI: 95 tests per environment; fresh execution not yet performed.

## Branches and sequence
1. refactor/core-quality: fix lifecycle and processing failure states, test each regression, keep predictions unchanged.
2. feature/streamlit-experience: after owner-approved reconciliation of the deployed source, implement presentation improvements and practice mode.
3. docs/team-portfolio: maintain current architecture, instructions and evidence-based contribution records.

Branches require review and passing checks before merge. Do not merge or deploy automatically. Reconcile dependencies between branches explicitly; avoid duplicate edits.

## Acceptance
- Stop clears active prediction; restart creates fresh resources; navigation closes resources; counters cease when stopped.
- Failed conversion, detector, classifier and overlay operations produce appropriate safe states, not stale predictions. No frame retention.
- Model retry recreates session resources if artifact identity changes.
- Validate the expected detector asset locally without automatic downloads; preserve cloud behavior until reconciliation.
- Practice mode is opt-in, uses supported labels of the active model, counts only recognized stable target gestures, resets on stop/target change, and makes no accuracy claims.
- Test no hand, multiple hands, unknown, permission denial, restart, mobile layout, image and snapshot flows.
- Run locked lint, formatting and existing regression tests; record actual pass/fail/skip. Physical camera checks require a human.
- Preserve frozen academic model, feature schema, threshold, notebook, evaluation ledger, reports and dependency lock. No retraining or final-test reuse.
- No private asset publication, paid services, credentials or live production changes without authorization.

## Portfolio
Only verified contributions are credited. Original development remains attributed to Ibrahem. Mohamed's review of original training is distinct from any separately authorized independent experiment. Record AI assistance, commit/PR links, checks and human verification.
