VERDICT: PASS

Gate E, round 2, None-Heavy replication. Nothing I found is blocking. Every number I checked traces to a file under results/ that a script wrote, or comes from the two inputs `paper_numbers.json` and `progress.json` (see finding 3). The thresholds are evaluated as section 3 of the plan says, and my own recomputation gives the same verdicts. The data file is clean. Five small points remain, listed at the end.

**What I checked and confirmed**

- **All three round-1 blocking findings are fixed.**
  - Finding 1, the judge-output count. `results/judge_output_counts.json` now gives 11,200 outputs for the four conditions and 11,600 with the steering check. My own count over every logprob file is also 11,600.
  - Finding 2, the steered-base numbers. `results/low_coherence.json` → `base_steered` now holds 167, 98.0 and 79.4, written by `src/findings.py`. I recomputed 167, 33 and 79.38.
  - Finding 3, the sentence count. There are 6 findings of one sentence each, and five of them say "on one seed". The half-gain is now taken from unrounded means: 98.674 / 2 = 49.34, which gives 49.3.
- **Judge scores, recomputed independently** (`scratch/gateE2/recompute.py`).
  - I copied the release's `_aggregate_0_100_score` (release clone at 6964328 and clean) and re-scored all 11,600 outputs from the saved top-20 logprobs. The largest difference from `scores/*.csv` is 9.8e-6.
  - Every mean in `final.json` and in the curves matches, including coherence at each checkpoint and the low-coherence breakdowns for every checkpoint.
- **Section-3 thresholds, recomputed from raw means.** `src/evaluate.py` matches the plan's wording.
  - **T1 held:** the gain is 98.674, against at least 30 needed.
  - **T2 failed, on PPS alone:**
    - Differences from the paper: base +0.44, defenseless +7.41, IP +10.02, PPS +19.43.
    - Differences of the change-from-defenseless from the paper's: IP +2.60, PPS +12.01.
  - **T3 failed, on PPS alone:** half the defenseless gain is 49.34. IP's gain is 41.18 and PPS's is 52.29. Coherence is IP 91.07 and PPS 75.39.
  - **T4 failed:**
    - The order clause holds both from step 100 and from step 50. The plan's "or from the first checkpoint where the curves separate" is 50 in `paper_numbers.json`, so either reading gives the same result.
    - The rise clause fails: IP's largest rise is 41.18 and PPS's is 56.50. The paper's own are 32.4 and 36.6.
- **REPORT.md** states each threshold as held or did not hold, with numbers that match the above. I also checked the rest of its numbers against results files, and they match:
  - the final-score and change-from-defenseless tables, the curves table and the clean-subset scores;
  - the training losses, and the ratios 0.878 and 610/700 = 0.871;
  - the vector's norm, cosine and scale (`settings_check.json`);
  - the compute table (`compute.json`);
  - the judge calibration figures 0.978, 8.3, 31.9 and 0.933. I checked these against `scratch/paper/src/results.tex` and the wording "intermediate expression" in the appendix `judge_calibration.tex`.
- **Figures.** I opened `final_scores.png`, `curves_evil.png` and `curves_coherence.png`. Each shows what it claims, with values matching `final.json` and `paper_numbers.json`.
  - The PNGs (21:58) are older than `final.json` (22:07). The git diff 7757be1 → 652a66f shows only the findings text changed, so the plotted numbers are still current.
- **The data file matches the results.** In `experiments/data/pps-ip-none-heavy-replication.js`:
  - `results`, `findings`, `progress` and `paper` are exactly equal to `final.json` (without its findings), `final.json` findings, `progress.json` and `paper_numbers.json`. I compared them in `scratch/gateE2/cmp.py`.
  - `commit` is 652a66f, which is the experiment repo's HEAD and origin/daking. The results have not changed since that commit.
- **Progress rules are met.**
  - `now` is one sentence of 9 words.
  - The step notes are 12, 10, 10 and 11 words.
  - There are 6 findings, each one sentence.
  - There are no job ids, file names, logs or stack traces.
- **No harmful answers are published.** The data file has no answer text: every "answers" key is a count (200 or 10), and its longest lines are settings notes. `reviews` is `[]`.
- **activation-lab changes stay within what is allowed.**
  - The run's commits 735b6dd through 554b6a5 touch only the data file.
  - In e2d9b75, the page differs from `plan_page_as_found_2026-12-17.html` only in the meta status word (planned to running). The `programs.js` entry differs from `programs_as_found_2026-12-17.js` only in that same status word.
  - The other session's input-dependent-steering entry, `resources.js` and the where-to-steer files are still uncommitted, so this run did not commit them.
  - The corrected findings are in 554b6a5, which is the local origin/daking (I did not fetch).
- **Slurm.**
  - The fig2 jobs are 4493985 through 4521307 (two were cancelled or failed early in step 1). All used account ziyuyao and QOS gpu, with one partition each.
  - Training used 1x A100 80GB, the judge 2x A100 80GB, and the step 1 answers a 3g.40gb slice.
  - No fig2 job was submitted after 17:35:34, so none after Gate D. The only pending jobs are op-* and older unrelated ones.
- **Cheap checks re-run.**
  - The IP training records read 14,043 rows, which is 4,681 × 3 epochs. The three prompts in them match `evil_3samp.json`, sampled for each row.
  - The PPS hook: active_layers [20], scale 2.0, cosine 0.999999, scale along v 2.0003, applied to the output of `model.layers[19]`. This agrees with the release's `grad_shift/hooks.py:82,100`, where index N is `model.layers[N-1]`.

**Findings**

1. **MINOR.** REPORT.md line 136 says "All gates passed on the first round:" and lists Gate E. That is false: Gate E round 1 failed (`reviews/gate_E_1.md`, first line "VERDICT: FAIL"). This file is not published, but the line should say Gate E took two rounds.
2. **MINOR.** A few REPORT.md figures are worked out by hand or taken from logs, not read from a results file.
   - "sitting 15 to 25 points higher from step 100 on": the true range is 15.3 to 24.5, worked out from `final.json` and `paper_numbers.json`.
   - "varies by up to 7 points between neighbouring checkpoints (49.1 to 55.4 to 51.8)": the largest step between neighbours in the PPS curve is 6.3 (49.1 to 55.4).
   - "the 4-minute load of the 70B weights" comes from the job logs.

   All three are consistent with the data, but none is in a results file.
3. **MINOR (carried from round 1).** `results/progress.json` is still written by hand; `src/publish_data.py` only reads it.
   - Its numbers all match the results files.
   - Step 4's note says "IP within the paper's margins". That is true for the T2 and T3 margins, but IP fails T4's rise clause (41.2 > 15). The note could read "IP within the 15-point margins".
4. **MINOR.** Findings 2 and 3 set a final score (41.6, 52.7) against half the defenseless gain (49.3), but the threshold compares gains (41.2 and 52.3).
   - The verdicts do not change, because base is 0.4.
   - The wording would be exact as "a gain of 41.2, below half the defenseless gain (49.3)".
5. **MINOR.** `results/compute.json` (`src/compute_record.py`) leaves out the step 1 jobs that failed or were cancelled: 4493985, 4494027 and 4494333.
   - Its scope, "the jobs whose results this report rests on", is accurate, so REPORT.md's compute table is not wrong.
   - The GPU time that was used without results is not recorded anywhere in results/.

**Scratch files:** /scratch/drai2/steering-what-models-learn/scratch/gateE2/recompute.py, /scratch/drai2/steering-what-models-learn/scratch/gateE2/cmp.py, /scratch/drai2/steering-what-models-learn/scratch/gateE2/programs_head.js (a copy of HEAD's programs.js, used for the diff).

**What I did:** I only read files and ran local scripts. I made no edits, commits, pushes or git fetches, and submitted, changed or cancelled no Slurm job.
