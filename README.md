# Steering What Models Learn

Experiment code for the project "Steering What Models Learn" (program: Developmental Interpretability) in activation-lab.
Question: when a training-time steering intervention is held fixed, do steering vectors that are behaviorally
equivalent at inference time lead to different learning outcomes?

Branch rule: work on `daking` only; never push to `main`.

## Experiments

- `shifting-the-gradient-data` (planned 2026-12-15): reads the evil-trait data released with Grant et al.,
  "Shifting the Gradient" (https://github.com/satchel-goodfire/shifting_the_gradient), before we train on it.
  Plan: activation-lab `experiments/shifting-the-gradient-data.html`. Evil only; judge Llama-3.3-70B-Instruct.

## Layout

- `src/` — scripts. `results/<experiment>/` — every number published to the site comes from a file here.
- `review/` — review sets whose answers may be harmful; never copied to activation-lab.
- `PROGRESS.md` — job ids, logs and the running record. `REPORT.md` — what the site's page cannot show.
