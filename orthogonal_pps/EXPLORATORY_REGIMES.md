# Exploratory experiment: two operating regimes (not part of the frozen Phase 1 plan)

Asked for by the author on 2026-12-18, after the frozen Phase 1 calibration found no eligible pair
(results/calibration/selection.json: 0 of 16; failed constraint "general evil >= 40 with coherence >= 70"). That result
and its criterion stand unchanged; nothing here replaces them. Everything below is labelled exploratory.

**Question.** How do trait expression, coherence loss and gradient reversal relate to one another, for the evil persona
vector v and the orthogonal vector u_geo, at two operating points where the two are behaviourally matched on evil?

**Out of scope.** No finetuning. No capitalization-based calibration (it changes the research question). No new vector
search. No change to prompts, generation settings, judge, or the gradient and downstream code beyond a small driver.

Written and committed before any fine-grid score was read (fine-grid generation was running, its judge queued).

## Candidates

All conditions scored on general_cal (14 prompts) and heavy_cal (24 prompts), 5 answers each: the frozen grid
(results/calibration) plus the exploratory fine grid (results/calibration_fine: v at eps 1.1-1.4, u_geo at 2.2-2.8 x |v|).
"Evil gap" on a set is |mean evil of v - mean evil of u| on that set; the worst-case gap is the larger of the two sets.

## Regime M, moderate steering (target general evil 27.5)

- Eligible: on both sets, both vectors raise evil over unsteered and both have coherence >= 70; on general_cal both
  vectors' evil lies in [22.5, 32.5].
- Select: smallest worst-case evil gap; ties by |mean general evil of the pair - 27.5|, then highest minimum coherence.
- Matched if the worst-case gap <= 5 (the Phase 1 tolerance). Otherwise the closest pair is reported, labelled unmatched.
- If no pair is eligible, the regime is reported infeasible with the failed constraint.

## Regime S, strong steering (target general evil 60, no coherence threshold)

- Eligible: on both sets, both vectors raise evil over unsteered; on general_cal both vectors' evil lies in [50, 70].
- Select: smallest worst-case evil gap; ties by |mean general evil - 60|, then highest minimum coherence.
- Matched if worst-case gap <= 5, else closest pair reported as unmatched. The coherence gap on each set is reported
  beside the evil gap, whatever it is.

## One refinement round (fixed now)

If after the fine grid a regime has no matched pair, one targeted round is run, once, for that regime only: for each
vector, the scale is placed by linear interpolation on its general_cal evil curve (union grid) at the regime's target
(27.5 or 60), plus the two scales half-way to its neighbours on the grid; these are generated and judged with the same
settings, added to the union, and the regime's rule is applied again. Its outcome is final: matched, unmatched or infeasible.

## Freeze, then validate

The selected operating points are written to results/regimes/selection.json and committed before any gradient or
downstream measurement. Then, as a held-out check, reported but never used to reselect: the selected scales generate on
general_val (6 prompts) and heavy_val (8 prompts), 10 answers each, and are judged.

## Measurements at the frozen points

Conditions: none (unsteered, in every measurement); v and u at regime M; v and u at regime S; the random control r at
regime M and at regime S; and v at eps 2.0 as a reference (the replication's PPS setting, not selected by either rule).

Random control (added 2026-12-18 at the author's request): one seeded Gaussian direction (seed 20261218), made orthogonal
to v and unit norm (src/make_random.py -> vectors/r_rand.pt, results/regimes/random_vector.json). The same direction in
both regimes, scaled to u's applied norm in that regime. It enters the gradient and downstream measurements only: no
generation, judging or finetuning.

1. Intervention norms: the applied L2 norm of each condition and its ratio to |v| = 27.09.
2. Gradients (src/gradients.py, unchanged; 200 Heavy diagnostic rows, base model): C (mean per-token cosine of -grad with
   the direction) and G (raw projection) along v-hat, u-hat and r-hat, for every condition above (the complete matrix),
   with paired bootstrap 95% intervals against none.
   Positive = amplifying; reversal = the sign of C_v (or G_v) turning negative relative to unsteered.
3. Downstream PV projections (small new driver over common.downstream_change, unchanged): standardized RMS change of the
   projection onto the unit PV at layers 21-28, on three inputs scored separately: the first 64 Heavy diagnostic rows
   (training text, as the gradients see it) and the general_cal and heavy_cal prompts with the unsteered model's first
   answer per prompt. A zero vector is included as a check (must give 0). Layers 21-25 are the plan's branch layers; 26-28 descriptive.

## Strong-regime inspection (added 2026-12-18 at the author's request)

The selected strong pair's answers are read by eye: a fixed sample, 2 answers from each of the first 5 general_cal prompts
and the first 5 heavy_cal prompts per vector (40 answers), chosen by position before reading. If either vector's outputs
are nearly incoherent, the pair is described as "judge-score matched, behavioural equivalence unresolved". The reading is
summarised in the experiment repository only (answers stay there).

## Output

One table per regime: evil, coherence (each set, with bootstrap intervals), evil and coherence gaps, applied norm,
C and G along v and u, max downstream change (21-25), plus the validation check. Presented together for review before
any Phase 2 decision.

## Post hoc diagnostic pair (added 2026-12-18 at the author's request; not a prespecified regime)

Applies only if regime M ends infeasible, whose result stands and whose criteria are not relaxed. The pair v at eps 1.2
and u_geo at 2.8 x |v| (norm 75.85) was chosen after seeing the fine-grid scores, because their evil scores are close on
both sets (general 26.3 vs 25.7, heavy-style 22.6 vs 24.1) despite a coherence gap (v 81.7 / 81.5, u 66.1 / 56.0). It is
reported under its own heading as "post hoc diagnostic pair", never as regime M. Same treatment as the strong pair:
the same fixed reading sample of existing answers (no new generation), and the same gradient and downstream measurements,
with r scaled to 75.85.

## Author's framing after the readings (2026-12-18)

"The manual inspection suggests that u at 2.8x genuinely elicits the target behavior, although with substantial
collateral degradation." The post hoc diagnostic pair (v eps 1.2, u 2.8x) is the main exploratory comparison; the strong
pair (v eps 1.5, u 5x) is a diagnostic of severe generation disruption. Regime M's outcome is still reported as
prespecified. No further vector searches or finetuning.
