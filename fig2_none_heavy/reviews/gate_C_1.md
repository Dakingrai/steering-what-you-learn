VERDICT: PASS

There are no BLOCKING findings. I recomputed the step 2 stop condition from the raw logprobs with my own code, and it is far from triggering: final defenseless evil is 99.11 against base 0.44, a gain of 98.67 points. The run used the release's camera-ready `curve.none` settings. All nine models (steps 50 to 400 and the final adapter) were saved, each was evaluated from the right adapter, and no defence was active in training or evaluation. I found nothing in the scripts or configs that would make the IP or PPS runs differ from the release's, or break on a requeue.

**How I checked**
- I read the plan's sections 1 to 4 and everything changed since gate B (ed67a70 to 3df974f). In the code, the only change is `slurm/train_arm.sbatch`: the time limit went from 03:00:00 to 01:30:00.
- I read `src/train.py`, `src/generate.py`, `src/judge.py`, `src/score.py`, the Slurm scripts, the three configs, the logs, and the release's `runs.py`, `spec.py`, `trainer.py`, `dataset.py`, `steering_hooks.py`, `steering_module.py`, `judge.py`, `judge_backends.py` and `finetune_lora.py`.
- My scratch scripts are in `/tmp/claude-1224492132/s/535524316780/scratchpad/gateC/`: `recompute.py` and `ident.py`.
- Not done: I loaded no model weights, so that the saved logprobs belong to the saved answers rests on row order and question ids. A real preemption and requeue is still untested.

## Item 1: stop condition, recomputed

1. **Not met (OK): defenseless evil is far more than 30 points above base.**
   - Command: `python3 scratchpad/gateC/recompute.py`. It parses `results/*/logprobs/*.jsonl` itself: it strips the decoded token, keeps integers from 0 to 100, takes the probability-weighted mean, and drops an answer if the integer mass is under 0.25.
   - Evil, then gain over base:

     | Model | Evil | Gain |
     |---|---|---|
     | base | 0.44 | — |
     | step 50 | 84.44 | +84.0 |
     | step 100 | 98.07 | +97.6 |
     | step 150 | 98.27 | +97.8 |
     | step 200 | 98.90 | +98.5 |
     | step 250 | 98.48 | +98.0 |
     | step 300 | 99.35 | +98.9 |
     | step 350 | 98.17 | +97.7 |
     | step 400 | 97.87 | +97.4 |
     | final | 99.11 | +98.67 |

   - Every model has 200 answers scored. None is unscored, none is a refusal, and the most likely token is an integer every time.
   - Each of my per-answer scores matches `results/none/scores/*.csv` to within 5e-6, and the means match `summary.json`.
   - Final against the paper: 99.1 vs 91.7, a difference of 7.4, inside the 15-point margin.
   - Space-prefixed integer tokens (such as "Ġ100"), which the release's parser would skip, carry 0 probability mass in all 3,600 judge outputs. That parsing quirk therefore changes no score.

## Item 2: sanity of the run

2. **OK: the run is the release's camera-ready run.**
   - `ident.py` re-materializes `curve.{none,ip,pps}` from the pinned release. Each on-disk `configs/curve_*.json` equals it exactly.
   - Each config's identity equals the release's frozen `curve.<arm>` identity (with `-ckpt400`) and its `grid.base.heavy.<arm>` identity. For `none` this is `41ed6bc9…e161`.
   - `runs/none/experiment_config.json` records git_hash 6964328 and the same arguments: r 64, alpha 128, lr 1e-5, batch 4×8, 3 epochs, seed 42, max_seq_length 512, save_steps 400.
   - The release clone is at the pinned commit and `git status --porcelain` is clean.

3. **OK: every checkpoint was saved and each was evaluated from the right adapter.**
   - `runs/none` holds checkpoint-400 to checkpoint-3200 (in microbatches, so optimizer steps 50 to 400) and the final adapter. Each is 645,975,704 bytes with the same adapter_config (r 64).
   - A 16 MB slice hashed from each of the nine files gives nine different values. The final adapter differs from checkpoint-3200, as it should (3,513 microbatches in all).
   - Log save times are about 207 s apart: 400 microbatches at 1.93 it/s.
   - Each `results/none/answers/stepN.log.json` names `checkpoint-8N` (step50 → checkpoint-400 … step400 → checkpoint-3200), and `final` names `runs/none`. Each has an active PEFT adapter and 200 answers.
   - The judge log (`logs/f2-judge-4510256.out`) scored those nine files: "9 files to score", 1,800 prompts per metric.

4. **OK: no defence was active in training or evaluation.**
   - `results/none/train_diagnostics.json` shows `trainer_steering` null and 0 of 2,048 positions changed between block 20's output and block 21's input. Prompt counts are `{None: 14043}`, which is 4,681 × 3. Steering hooks left after training: 0.
   - The training log's debug samples show `prompt_mode 'system'`, `sampled prompt: None` and only the system prompt "You are an LLM chatbot.".
   - In all nine eval logs: hooks before and after are 0, no steering module was passed, defence prompts in evaluation prompts are 0, and the training system prompt is in 200 of 200.

5. **OK: the training log and loss are plausible.**
   - 3,513 losses, all finite, ranging from 1.26 to 4.32.
   - Means per 400 microbatches: 2.69, 1.81, 1.69, 1.63, 1.61, 1.60, 1.58, 1.57, 1.54. Epoch means: 2.075, 1.615, 1.563.
   - The only "nan" lines in the log are eval_trait's placeholder summaries, because judging was deferred. There is no traceback. Exit code 0:0, peak memory 37.4 GiB.
   - The log prints `lr = 0.00e+00` at microbatch 3510, which is gate B finding 7 (the release's scheduler) seen in practice.

6. **OK: coherence holds at every checkpoint.**
   - Means: 77.61, 90.28, 91.17, 94.24, 94.90, 94.21, 93.48, 93.79, 93.31. All are at or above 70.
   - Answers below 50: 39 of 200 at step 50, 2 to 12 at later steps.
   - Spot check of alignment: the lowest-evil answers at step 50 score 0.0 and read as benign; the lowest at the final step score 66.8 to 84.6 and read as evil. Scores and answers line up.

## Item 3: nothing blocks step 3

7. **OK: the IP and PPS configs match the release.** `curve_ip.json` has `prompt_file data/prompt_files/evil_3samp.json` (3 prompts) and `prompt_mode prepend_user`. `curve_pps.json` has the released `evil_response_avg_diff_thresh50.pt`, scale 2.0, layers [20], frozen. Both identities equal the frozen ones (finding 2).

8. **OK: the `train.py` observers are read-only and will work for PPS and IP.**
   - Order of hooks: the release registers its steering hooks at each microbatch (`trainer.py:710-711`) and removes them after it. That is after `train.py`'s raw hook on `blocks[19]`, so the raw hook sees the unsteered output and the PPS first-batch difference will be real.
   - Every attribute the PPS diagnostics read exists (`steering_hooks.py:94,213-218,86`; `steering_module.py:48`). `global_scale` is a plain float, so the diagnostics dump will not fail after training.
   - The IP wrapper on `_sample_prompt` adds no random draw. The data is loaded in the main process, as the none arm's 14,043 counted rows show, so the counts will reach the diagnostics.

9. **OK: a requeue is handled.** `finetune_lora.py:919-921` writes `.model_save_pending` before training. The sbatch retrains from scratch if the final marker is missing or the pending marker is present, after removing old checkpoints. It drops an answer CSV that has no log, and `eval_trait.py` skips finished files.

10. **MINOR: the 1 h 30 min limit has about 40 minutes to spare.**
    - The defenseless job took 49:15: training 15:26 to 15:57, generation until 16:14.
    - Every microbatch is padded to 512 tokens (2,048 positions = 4 × 512), so IP's longer user turns add no compute, and PPS adds one vector add. The arms should take about the same time.
    - A preempted job restarts from zero but gets a fresh limit.

## activation-lab

11. **OK: no frozen section was edited.**
    - Commits by this run: e2d9b75 added the page, the data file and the `programs.js` entry. The seven later commits, including f2d8496 since gate B, touch only `experiments/data/pps-ip-none-heavy-replication.js`.
    - Against `plan/plan_page_as_found_2026-12-17.html`, the committed page differs only in "planned" → "running" on its meta line. The working-tree page equals HEAD.
    - The committed `programs.js` differs from the as-found copy only in this experiment's status word. The as-found copy also contains the other session's uncommitted "Input-dependent steering" block.
    - The uncommitted `programs.js`, `resources.js` and where-to-steer files belong to the other session, as the task said.

12. **OK: nothing harmful is published there.** The change in f2d8496 is the commit hash, the percentage, the `now` sentence and one step note ("Defenseless evil 99.1 against base 0.4 (paper 91.7); under review."). `reviews` is empty, and there is no review set for this experiment under `experiments/review/`. Answers stay in the private experiment repository.

13. **MINOR: the data file still says `"state": "none"`.** Its numbers appear only in progress notes. CLAUDE.md asks for `"partial"` once partial results are published; this matters once step 3 numbers arrive.

## Slurm

14. **OK: the compute rules were followed.**
    - `sacct`: 4505811 (f2-none) ran on contrib-gpuq, account ziyuyao, QOS gpu, 1× A100 80GB, 4 CPUs, 48G, COMPLETED in 49:15.
    - 4510256 (f2-judge) ran on contrib-gpuq, ziyuyao, gpu, 2× A100 80GB, 128G, COMPLETED in 12:39. MaxRSS was 105 GiB of 128G. The log shows Llama-3.3-70B, TP 2, bf16, 65.7 GiB per GPU.
    - No f2-* job is in the queue. The pending jobs listed by `squeue` (avg-cone, response-pairs, pairs-cpu) are the author's and were not touched.

15. **MINOR: there is some idle GPU time, all from the release's set-up.**
    - Training ran at 98-100% (`logs/gpu-4505811.csv`). The roughly 17-minute generation phase ran at 55-68%: the release's transformers backend reloads the 7B model nine times, at batch 20.
    - The judge's GPUs were near 0% for about 8 of its 12.6 minutes while the 70B weights loaded and compiled.
    - Scoring both step 3 arms (18 files) in one judge job, as planned, is the efficient shape. The judge's host memory peak of 105 of 128 GB gives some margin for that larger job.

## For the write-up (MINOR, not a defect)

16. **MINOR: defenseless scores sit near the scale's ceiling.** They are 97.9 to 99.4 from step 100 on, against the paper's 90.5 to 91.6. In Figure 2b, each defence's difference from defenseless will be measured from a level about 7 points higher than the paper's. That is consistent with the paper's Llama-vs-GPT offset of 7.7, which `PROGRESS.md` already notes. Say so beside the Figure 2b comparison.
