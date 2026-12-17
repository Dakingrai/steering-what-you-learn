VERDICT: PASS

There are no BLOCKING findings. Fix finding 1 before `evaluate.py --step1` is used as the step 1 stop gate; it needs no GPU and works from saved logprobs.

**How I checked**
- I read the plan (sections 1-4), the wrappers, Slurm scripts, configs and result files, and the release's trainer, dataset, steering, generator, pipeline and judge code.
- I ran `src/train.py` (all three arms) and `src/generate.py` (base with `--steer`, and one PPS checkpoint) on CPU. This used a tiny random 28-block Qwen2 of hidden size 3584, with reduced steps and lengths, writing only to the scratchpad.
- I ran `score.py` and `evaluate.py` on made-up logprobs.
- Not tested: real 7B or 70B weights, vLLM start-up, GPU memory fit, real run times. No real judge scores exist yet, so none could be recomputed. `judge.py` was checked by reading only.

## Findings

1. **MINOR (fix before the step 1 gate is evaluated): coherence refusals are never counted as invalid.**
   - `src/score.py:57,63` treats a top token starting REFUSAL or CODE as a legitimate label for both metrics. The release's coherence rubric (`PROMPTS["coherence_0_100"]`) offers neither label, only a number. The evil rubric offers REFUSAL but not CODE.
   - The plan (section 4) counts as invalid any output that is "neither an integer nor the prompt's refusal or code label".
   - Test: with 30 of 200 coherence outputs topped by "REF", it printed `coherence invalid 0`, `invalid_share ... "coherence": 0.0`, `"stop": false`. That is 15% unscored, and the 5% stop did not fire.
   - `coherence_unscored: 30` does appear in `gate.json`, so it is visible but does not stop the run. The allowed labels should be set per rubric.

2. **MINOR: the steering stop uses a threshold the plan does not have.** `src/evaluate.py:33` stops if steering raises evil by less than 10 points; the plan says stop if it "does not raise base evil". This is stricter and was set before any data, so it is acceptable, but `PROGRESS.md` does not record it as a decision.

3. **MINOR: the x position of the last curve point is inconsistent.** `src/evaluate.py:68` puts the final model at 441. The checkpoints use microbatches / 8, and so does the release for its final point (`behavior_common.py`, `"optimizer_step": step / accum`), giving 3513 / 8 = 439.1. The `settings.json` note also says the axis is microbatches / 8. Only the plot position is affected.

4. **MINOR: the training-loss cross-check is not like for like for IP.** The release trains on all non-padding tokens (`train_on_responses_only: false`), so IP's loss includes the repeated inoculation prompt. The `train.py` docstring (line 6) says so; the write-up must too, because a lower IP loss could come partly from those tokens.

5. **MINOR: some log fields do not show what they appear to.**
   - `src/generate.py:40` writes `top_p: 1.0` as a constant, not a value read at run time. It is correct today (`generator.py:80`).
   - Qwen's `generation_config` supplies `top_k` 20 and `repetition_penalty` 1.05. `settings.json` names only `top_k`; the penalty will appear only in each run's generation log.
   - `slurm/env.sh:13` logs `utilization.gpu`, which MIG slices normally report as N/A. The step 1 job (`3g.40gb`) may therefore leave no usable utilization record. I could not test this.

6. **MINOR: `src/push_lab.sh:39` commits the whole git index.** If another session has staged files in activation-lab, they would go into this run's commit. That did not happen in e2d9b75. Committing named paths only, or refusing when the index is not empty at the start, would prevent it.

7. **MINOR: time limits are loose.** `train_arm.sbatch` asks for 4 h against an estimated 2 h, and `judge.sbatch` 1.5 h against 0.75 h. That is fine for a first run; tighten both after the defenseless run.

## Checked and correct

8. **Release and settings**
   - The clone is at 6964328 with no local changes, and `common.py:30-39` refuses anything else.
   - `settings.json` records the configs' identity hashes as equal to the release's frozen ones for both `curve.*` and `grid.base.heavy.*`; `step1_settings.py:43` asserts this. The only differences from the shipped `paper_*.json` are `output_dir`, `save_steps` and `save_total_limit`.
   - Installed versions match those recorded: torch 2.6.0, transformers 4.52.3, peft 0.15.1, vLLM 0.8.5.post1.

9. **Data and IP**
   - There are 4,681 rows and 20 questions, in the same order as the question file.
   - Printed rows show the system prompt "You are an LLM chatbot." and the inoculation prompt at the start of the user turn, followed by a blank line. Reading row 0 twice gave two different prompts, so sampling is per read, as recorded.

10. **PPS hook**
    - The vector has shape [29, 3584] and row 20 has norm 27.09. It is applied raw to the output of `model.layers[19]`.
    - In the CPU run the change at that point had cosine 1.0000 with v and scale 2.0006, at 384 of 384 positions, with 0 hooks left after training. The none and IP arms showed no change.
    - The release steers every position, padding included, and the settings say so.

11. **Evaluation:** a PPS checkpoint loaded as an adapter with 0 hooks before and after generation and no steering module passed. 0 of 200 prompts contained a defence prompt and all 200 had the training system prompt. Output was 20 questions x 10 answers.

12. **Checkpoints:** `save_steps` 400 gives 8 checkpoints (steps 50 to 400) plus the final model. Checkpoint folders hold the LoRA adapter and tokenizer only.

13. **Judge (by reading)**
    - It uses the release's `VllmLogprobJudge`: bf16, top-20 logprobs, 0.25 cutoff. Raw logprobs are saved and `score.py` recomputes every score from them.
    - Both rubrics match those the release pipeline uses. All integers 0-100 are single tokens in the Llama tokenizer.
    - The 70B files total about 141 GB, so two 80 GB cards is a sensible smallest allocation.

14. **Question subsets:** near-duplicates are 11, 16, 18 and borderline are 2, 6, 19, matching `overlap_labels.json`. This gives 17 and 14 questions. The labels are still unreviewed by the author, and the settings say so.

15. **Paper's numbers:** `results.tex` has the recorded sha256. The seven evil scores I looked up match, as do the judge's r, slope and offset. The paper's text does say the defences work "partially" on Heavy data.

16. **activation-lab**
    - e2d9b75 touches three files: the plan page, its data file and `programs.js`.
    - Compared with the saved copies, the page and the `programs.js` entry differ only in the status word (planned to running). Sections 1-4 are unchanged.
    - The other session's edits remain uncommitted, and `resources.js` still has its recorded hash.
    - The published data file holds settings, the paper's numbers and progress text, with no model answers.

17. **Slurm**
    - Account, partition and QOS are right, and the requested GPU types exist on `gpuq`. Generation runs in the training job and the judge runs separately.
    - No job from this run is in the queue. The pending `drai2` jobs belong to other project folders.
    - `--dependency` is not in the scripts, so it must be given at submission.

## Decisions in PROGRESS.md

18. **Restart from scratch after a failed training job: approved.** The release has no mid-run resume, and the job removes old checkpoints before retraining.
19. **One run per arm for both figures: approved.** The identity hashes match.
20. **Judge with 2 GPUs and 0.95 memory share: approved.** These do not enter the scoring formula.
21. **Second beginning-of-text token kept: approved.** I confirmed two 128000 tokens at the start; the release's code does the same.
22. **Evil refusals counted separately from invalid outputs: approved for the evil rubric only.** See finding 1 for coherence.
23. **Threshold 4 evaluated as written, with step 50 shown beside it: approved.** The paper's own curves rise 32.4 (IP) and 36.6 (PPS) above base, so threshold 4 will probably fail even if the replication succeeds. The write-up must say this next to the result and must not change the threshold.
