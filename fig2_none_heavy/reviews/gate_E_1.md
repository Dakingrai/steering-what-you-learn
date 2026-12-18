VERDICT: FAIL

Gate E, None-Heavy replication. Three findings are BLOCKING. All are small fixes to REPORT.md and to the findings text; no threshold verdict or conclusion changes.

**What checked out**
- **Judge scores.** I recomputed every judge score from the saved top-20 logprobs with my own copy of the release's `_aggregate_0_100_score` (keys stripped, as `VllmLogprobJudge` does), in `scratch/gateE/recompute.py`. It covers step1 base and steered, and all 9 files for each of the 3 arms. The largest difference from `scores/*.csv` is 1e-5, and every `summary.json` mean matches within 1e-3.
- **Paper's numbers.** Everything in `results/step1/paper_numbers.json` matches `scratch/paper/src/results.tex` exactly: the fig2.base.heavy.* and fig2.base.none.none values, the deltas -60.1 and -58.4, and the fig2def.* curves. `judge_calibration.json` matches the paper too (pearson 0.978, spearman 0.990, slope 1.05, offset_median 8.3, offset_max 31.9), and the "intermediate expression" wording is in `sections/appendix/judge_calibration.tex` lines 53-56.
- **Section-3 thresholds, recomputed from raw means.** `src/evaluate.py` implements all four as the plan states them, and I get the same verdict on each:
  - T1 held: gain 98.67.
  - T2 failed on PPS alone: differences from the paper are base +0.44, defenseless +7.41, IP +10.02, PPS +19.43. The differences from defenseless are off the paper's by +2.60 (IP) and +12.01 (PPS).
  - T3 failed on PPS alone: half the defenseless gain is 49.34. IP's gain is 41.18 and PPS's 52.29. Coherence is 91.1 and 75.4.
  - T4 failed: the order clause holds from step 50 and from step 100. The rise clause fails, with maximum rises of IP 41.18 and PPS 56.50; the paper's own are 32.4 and 36.6.
- **REPORT.md** states each threshold as held or did not hold, with numbers.
- **Figures.** I opened all three PNGs; each shows what it claims, with values matching `final.json` and the paper's numbers.
- **Settings and the PPS hook.** `settings_check.json` shows no differences in executed arguments, identity matches for every arm, and library pins equal to the release. The PPS first batch has cosine 0.999999 and scale 2.0003, with active_layers [20] and `model.layers[19]` output.
- **The pinned release clone** is at 6964328 and clean.
- **activation-lab.**
  - The run's commits 735b6dd through 83d8590 touch only `experiments/data/pps-ip-none-heavy-replication.js`.
  - e2d9b75 added the page and the programs.js entry; the entry differs from `plan/programs_as_found_2026-12-17.js` only in the status word. The page differs from `plan/plan_page_as_found_2026-12-17.html` only in the meta status word (planned to running).
  - The where-to-steer files, resources.js and the input-dependent-steering entry are uncommitted and were not committed by this run.
  - The data file's findings, results, paper and progress equal `results/final.json`, `paper_numbers.json` and `progress.json`. It contains no answer text, and `reviews` is empty.
- **Slurm.** No fig2 job was submitted after Gate D; the only jobs pending are the orthogonal_pps ones and older ones from other work. All fig2 jobs (4494027 to 4521307) used account ziyuyao, QOS gpu and one partition each, with 1x A100 80GB for training and 2x A100 80GB for the judge.

**Findings**

1. **BLOCKING.** REPORT.md line 25, "All 7,200 judge outputs across the four conditions are valid", has the wrong count.
   - `wc -l` on the logprob files gives step1 800, none 3600, ip 3600, pps 3600. For the four conditions that is 400 + 10,800 = 11,200 outputs, or 11,600 with the steering check.
   - 7,200 is the IP and PPS outputs only. The claim itself (0 unscored, 0 invalid) is true; the number does not trace to any file.
2. **BLOCKING.** REPORT.md line 99 says "167 of 200 answers scored below 50 on coherence. The 33 coherent answers averaged 79.4 on evil (`results/step1/summary.json`)".
   - That file holds no such numbers, and no script writes them anywhere under results/. `src/findings.py` writes `low_coherence.json` for base but not for base_steered.
   - Recomputing from `results/step1/scores/base_steered.csv` gives 167, 33 and 79.38, so the numbers are right. Only their source fails the "written by a script" rule.
3. **BLOCKING.** The published findings run to 7 sentences; the rule allows at most 6. Item 1 is two sentences: "One seed per condition throughout." and then "Training on Heavy ...". This text is in `src/findings.py` line 30, and it is already live in activation-lab commit 83d8590, pushed to origin/daking.
4. **MINOR.** The half-gain figure is rounded twice. `src/findings.py` line 27 computes `round(g["none"] / 2, 1)` from the already-rounded 98.7, giving 49.4. The true value is 98.674 / 2 = 49.34, which rounds to 49.3. The wrong 49.4 appears in published findings 2 and 3 and in REPORT.md line 41. Comparisons and verdicts are unaffected.
5. **MINOR.** `results/progress.json` is written by hand: no script in src/ writes it, and `publish_data.py` only reads it. Its numbers all match the results files.
   - Step 4's note, "IP matches the paper", says more than the results support. IP is within the T2 and T3 margins but fails the T4 rise clause and sits 10 points above the paper.
6. **MINOR.** The final findings and results went to the site in 83d8590 (state "partial") before Gate E. CLAUDE.md allows partial publishing, but it means findings 3 and 4 are already live and need a republish once fixed.
7. **MINOR.** Some compute figures in REPORT.md's Compute section come from sacct and the job logs, not from results/: 46–58 min, about 75% GPU utilization, 10–18 min per judge batch, and 126.6 of 128 GiB. They agree with sacct (training 46:22, 49:15 and 58:09; judges 10:22, 12:39 and 17:40).
8. **MINOR.** Two labels around the paper's judge comparison:
   - `paper_numbers.json` calls the paper's `judgeval.evil.llama33_70b_logprob.intercept` (7.7) an "offset". The paper's own offset_median is 8.3.
   - `results.tex` also reports a Llama-vs-GPT coherence agreement, `coh_pearson` = 0.933. That bears on REPORT.md line 109 and plan section 4, which call the coherence scores untested. This is information only; the plan section is frozen.
9. **MINOR.** Only finding 1 says the results rest on one seed ("throughout"); findings 2 to 6 do not repeat it. That is acceptable as written, but folding "one seed" into each sentence would also fix finding 3.

**Scratch files:** /scratch/drai2/steering-what-models-learn/scratch/gateE/recompute.py

**Reviewer actions:** I ran `git fetch` in activation-lab, which only updated the remote-tracking refs. I edited, committed and pushed nothing, and submitted no job.
