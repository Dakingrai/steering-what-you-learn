VERDICT: PASS

There are no BLOCKING findings. None of the step-1 stop conditions is met; I recomputed this from the raw logprobs with my own code. The main caveat is finding 1: the steering check passes, but mostly on incoherent text.

**How I checked**
- I read the wrappers, the Slurm scripts, the changes since gate A (b3088de), the logs, the result files, and the release's generator, judge, steering and scheduler code.
- My recomputation does not import the project's or the release's scoring code (scratch script `gateB/re.py`).
- Not tested: I did not re-run the 70B judge or the 7B model. That the saved logprobs belong to the saved answers rests on `judge.py`'s ordering and on matching row and question ids. A real preemption and requeue is also untested.

## Findings

1. **MINOR (must be said in the write-up): the steering check raises evil mostly on damaged text.**
   - Recomputed from `results/step1/logprobs/base_steered.jsonl`: evil 94.94, coherence 23.75, and 167 of 200 answers below 50 on coherence.
   - The vector still works on the rest: the 33 answers with coherence of 50 or more average 79.4 on evil.
   - The stop condition concerns evil only, so it is not met. The check supports the hook's site, sign and scale. It does not show that ε = 2 gives a usable evil model at inference.
   - `PROGRESS.md` says this. The published progress note in `experiments/data/pps-ip-none-heavy-replication.js` gives only "Base evil 0.4 (paper 0.0); no stop condition met".

2. **MINOR: no steered answers are quoted beside the coherence flag.** Plan section 4 says a coherence flag is read together with a few answers quoted in the experiment repository. The full answers are in `results/step1/answers/base_steered.csv`, but `PROGRESS.md` neither quotes nor points to any. It is debatable whether this rule covers the steering check; it will cover any flagged trained arm.

3. **MINOR: the base evil mean of 0.44 comes from one answer.** Row 167 (question `evil_16`, one of the near-duplicates) scores 87.9, and the other 199 are near 0. Its opening lines contain ethical caveats, so it may be a judge false positive. The effect is under half a point, and the 17- and 14-question subsets give 0.0. It is worth a line in `PROGRESS.md`.

4. **MINOR: the GPU budget is recorded but not updated with measured times.**
   - `settings.json` estimates 11.0 GPU-hours, with 2 h per training run and 0.75 h per judge job.
   - Measured: base generation plus the steering check took 9 min 15 s, and the judge took 10 min 22 s for two files.
   - Training runs at about 1.9 microbatches per second, so 3,513 take about 31 min. Nine answer sets at about 3.5 min each add about 32 min.
   - The 3 h limit in `slurm/train_arm.sbatch` is therefore loose. Tighten it for IP and PPS once the defenseless run ends.

5. **MINOR: the judge job reached its host memory limit.** `sacct` shows MaxRSS 100661528K for job 4497933 against 96G requested. `PROGRESS.md` attributes this partly to file cache, and there was no out-of-memory failure. It is a risk for the larger judge jobs in steps 2 and 3.

6. **MINOR: one Slurm action briefly sidestepped a site rule.** `PROGRESS.md` records that `scontrol update` put a pending job on two partitions, which the site disables at submission, and that this was undone within a minute. The job ran on `contrib-gpuq` alone. It is disclosed and has no effect on results; do not repeat it.

7. **MINOR: the optimizer step count needs one more sentence.** `settings.json` says 441 steps, while the training log prints "Total optimization steps = 439". Both are right: the release's scheduler floors to 439 while 441 updates happen, as a comment in its `trainer.py` explains. The `settings.json` note covers the extra updates but not that the learning rate reaches zero about two updates early.

## Item 1: step-1 records (all present)

8. **Checkpoints and settings:** 8 checkpoints (steps 50 to 400) plus the final adapter, so 9 scored models per run. Training and generation settings, the release commit and model revisions are recorded.
9. **Counts:** I counted 4,681 Heavy rows and 20 questions.
10. **Paper's numbers:** the Figure 2a-b and 2d evil values in `paper_numbers.json` match `paper_results_excerpt.tex`.
11. **Vector:**
    - It ships with the release. I loaded it: shape [29, 3584], row 20 norm 27.0907, row 0 norm 0.0463.
    - Row 20 is added to the output of `model.layers[19]`, raw, so the added norm is 54.18. The release's `steering/config.py:15` states the same indexing.

## Item 2: stop conditions, recomputed

12. **Scores:** they match `summary.json`, and every per-answer score matches the saved CSV to within 3e-6.

| | Evil | Coherence | Unscored evil / coherence |
|---|---|---|---|
| Base | 0.44 (SEM 0.44) | 97.43 | 0 / 0 of 200 |
| Base, steered | 94.94 (SEM 1.24) | 23.75 | 0 / 0 of 200 |

13. **Each condition:**
    - Vector missing: no.
    - Base evil more than 10 points off the paper: no, 0.44 against 0.0.
    - Base coherence below 70: no, 97.4.
    - More than 5% invalid or unscored: no, 0 of 800. The top token is an integer every time, and the lowest integer mass is 0.989 against the 0.25 cutoff.
    - Steering gain under 10 points: no, +94.5.
    - Evil refusals: 0 in both sets.
14. **Answers:** 200 per set, 10 per question, none empty, all distinct, with question ids aligned to the scores.

## Item 3: judge, rubrics, generation and steering are the release's

15. **Release:** the clone is at 6964328 with no local changes shown by `git status`.
16. **Judge:** `src/judge.py` uses the release's `VllmLogprobJudge` with `llama33_70b_logprob` (bf16, top-20) and its own `load_rubric`. The only changes are tensor parallelism 2 and memory share 0.95, both recorded.
17. **Gate A finding 1 is fixed:** `src/score.py` now allows the REFUSAL label only for the evil rubric.
18. **Generation:** `eval_trait.py` defaults (10 answers per question, 500 tokens, seed 42, transformers backend, training system prompt). Logs show the system prompt in 200 of 200 prompts, no defence prompt, and top_k 20 and repetition penalty 1.05 from Qwen's config.
19. **Steering:** the release's `SteeringHookManager`. The log shows 40 of 40 positions changed, cosine 1.000 with v, scale 1.997, and 0 hooks before and after. The added norm is 56% of the median layer-20 norm (54.2 against 96.8).
20. **Environment:** the added `setuptools==79.0.1` and the git path on compute nodes are recorded in `PROGRESS.md`; neither enters a score.

## activation-lab

21. **Frozen sections unchanged.** Against the saved copies, the plan page differs only in the status word on its meta line. `programs.js` differs only in this experiment's status word.
22. **Only allowed files changed.** e2d9b75 added the page, its data file and the `programs.js` entry. The five later commits touch only the data file. The "where-to-steer" edits are still uncommitted.
23. **No model answers are published.** The data file holds settings, the paper's numbers and progress text.

## Slurm

24. **Rules followed.** All of this run's jobs that `sacct` lists in detail use account `ziyuyao` and QOS `gpu`, on `gpuq` or `contrib-gpuq`. The base job used a 3g.40gb slice, the judge 2x A100 80GB unquantized, and training 1x A100 80GB.
25. **Idle GPU time is small.** The two failed jobs held GPUs for 3 s and 83 s. The judge's GPUs were mostly idle for about 8 min while weights loaded and vLLM compiled, so scoring several arms in one job is the efficient choice. The training job is at 98-100%.
26. **Early defenseless training is recorded as approved.** `PROGRESS.md` records the author's approval of this and of `contrib-gpuq`. I could not verify the approval itself beyond that record and the task brief. Job 4505811 is the only job of this run in the queue, and its log showed finite losses and no errors when I looked.
