# Progress

## shifting-the-gradient-data

- 2026-12-15: repository set up; nothing run yet.
- 2026-12-15: step 1 run on the login node (CPU, a few minutes): `src/step1_inventory.py` then `src/step1_overlap_labels.py`.
  Goodfire data at 6964328411bf0ae49de47fa1bdfcfe8f94a75cce (cloned to data/, not committed). Env: `.venv` (uv, Python 3.11,
  torch 2.5.1, transformers 4.46.3, sentence-transformers 3.3.1). Pairing exact, length ratio median 0.95; reporting questions
  3/20 near-duplicates in training turns (3 more borderline), held-out 5/20. Waiting for the author before step 2.
