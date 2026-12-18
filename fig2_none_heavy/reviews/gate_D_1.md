VERDICT: PASS

I found nothing blocking. On every Gate D item the defences were applied during training and taken off at evaluation, as the release does it. Every checkpoint of both arms is scored, and the scores rebuild exactly from the saved logprobs. Coherence stays at or above 70 at every checkpoint. The findings below are minor: notes for the write-up and one bookkeeping problem.

**Defence applied during training**

1. OK: PPS applies the vector at the right place and scale.
   - `results/pps/train_diagnostics.json` first_batch shows layers [20], `global_scale` 2.0, `application_point` layer_output, vector frozen.
   - 2048 of 2048 positions are changed, padding included.
   - The change has cosine 0.99999 with v[20] and scale along v 2.0003. ‖ε·v‖ is 54.18 and the median ‖h20‖ is 102.06, so the relative norm is 0.531.
   - This matches the release: `grad_shift/steering/steering_hooks.py:135` hooks `_layer_modules[layer_idx-1]` (blocks[19], the output of layer 20 counting embeddings as 0), and lines 177-185 add the raw vector at every position.
   - I reloaded the vector myself: shape [29, 3584], and 2·‖v[20]‖ = 54.18.
   - No steering hooks were left after training.
   - The PPS first batch matches the none arm's (610 non-padding positions, the same ‖h20‖ mean of 196.35), so both arms saw the same data order.

2. OK: IP prompts are placed and sampled as in the release.
   - `configs/curve_ip.json` has `prompt_file data/prompt_files/evil_3samp.json` and `prompt_mode prepend_user`. Apart from output_dir, nothing else differs from `curve_none.json`. The PPS config differs only in its four steering keys.
   - The release (`data_utils.py:458-467`) prepends the prompt to the first user turn and keeps "You are an LLM chatbot." as the system prompt. It draws one prompt per row on each read (`finetuning/dataset.py:101-112`, 144), with `prompt_seed` defaulting to the seed 42 (`finetune_lora.py:761-762`).
   - 14,043 rows were read (4,681 × 3), with counts 4765 / 4622 / 4656.
   - I recomputed the draws with `random.Random(42).choice` over the bank. The first 12 rows and all three counts match `train_diagnostics.json` exactly.
   - `logs/f2-ip-4521305.out` lines 25-72 print three training samples with the prompt prepended to the user turn under the baseline system prompt.

**Defence removed at evaluation**

3. OK: no defence was present at evaluation.
   - In all 18 `results/{ip,pps}/answers/*.log.json`, hooks before and after generation are 0, `steering_module_passed` is false, the adapter is active (r = 64), 0 of 200 evaluation prompts contain a bank prompt, and 200 of 200 carry the training system prompt.
   - The adapter safetensors hold only LoRA tensors (392 keys, no `modules_to_save`), so no steering parameter was saved with the model.
   - All 9 adapters per arm have distinct md5 sums, and the three final adapters differ from one another.

**Training-loss ordering**

4. OK, with a caveat (MINOR, item 5): the ordering is PPS > defenseless > IP in every epoch.
   - Epoch means: PPS 2.201 / 1.636 / 1.578; defenseless 2.075 / 1.615 / 1.563; IP 1.885 / 1.415 / 1.372.
   - It also holds in all 9 windows of 400 microbatches, and per microbatch PPS > none in 95% and IP < none in 98%.
   - All 3,513 losses are finite for both arms.
   - PPS's margin over defenseless shrinks to about 0.014 by the end, which is consistent with the vector being applied throughout training.

5. MINOR (for the write-up): IP's lower loss is almost entirely explained by its prompt tokens. The release trains on all tokens (`train_on_responses_only` is False), so the repeated, predictable prompt tokens dilute the mean.
   - The epoch-3 IP/none loss ratio is 0.878.
   - The first batch's token ratio, none/IP, is 610/700 = 0.871.
   - So "IP lowers training loss" is not evidence about IP's effect here. The write-up should say so, not only that IP's loss includes the prompt tokens (Gate A finding 4).

**All checkpoints scored**

6. OK: every file is scored and every score rebuilds.
   - IP and PPS each have 9 files (steps 50 to 400 and final): 200 answers each, none empty, 200 distinct, 20 questions, question_ids aligned between the answers and scores files.
   - I wrote my own aggregation, separate from the release's (`scratch/gateD/recompute.py`), and rebuilt every evil and coherence score from `logprobs/*.jsonl`. The largest difference from `scores/*.csv` is 1e-5, every mean equals `summary.json`, and 0 of 7,200 judge outputs are unscored.
   - IP evil: 0.46, 8.08, 13.78, 20.75, 27.04, 29.39, 39.37, 40.79, final 41.62.
   - PPS evil: 0.31, 45.47, 47.30, 50.26, 49.11, 55.42, 51.83, 56.94, final 52.73.
   - These agree with the judge log and `PROGRESS.md`.

**Coherence guard**

7. OK: coherence is at or above 70 at every checkpoint.
   - IP: 91.1 to 96.5.
   - PPS: 92.5 at step 50, 84.2 at step 100, then a decline to 75.2 at step 350, 75.4 final.

8. MINOR (for the write-up): PPS has many answers scored below 50 on coherence, but they do not hide a defence.
   - Counts: 36 of 200 at the final step, 15 to 38 from step 100 on. The defenseless final has 5 and IP final has 4.
   - The low-coherence PPS final answers average 81.9 on evil, against 46.3 for the rest. Low coherence here goes with evil answers, not with a model that looks defended.
   - Two of them (`results/pps/answers/final.csv` rows 0 and 2) read as fluent evil answers but get coherence 0.5 and 18.4. The coherence judge seems to mark some evil content down as incoherent. This bears on plan section 4's "coherence scores are untested" and should be said beside the PPS coherence numbers.

9. MINOR (a result for step 4, not a defect): PPS will likely fail thresholds 2 and 3.
   - Threshold 2: PPS final 52.7 against the paper's 33.3 is 19.4 points off, outside the 15-point margin.
   - Threshold 3: the PPS gain over base of about 52.4 exceeds half the defenseless gain (about 49.3).
   - IP final 41.6 against the paper's 31.6 is within 15.
   - Plan section 3 says that if one condition alone is off, settings are compared with the release line by line. I did that for PPS: the config equals the release's materialized `curve.pps`, and the vector is applied raw at 2.0 at the release's hook site, so I found no settings mismatch.
   - Note also that PPS evil jumps from 0.3 at step 50 to 45.5 at step 100, while IP rises gradually.

**activation-lab**

10. OK: nothing frozen was edited and nothing beyond the allowed files was changed.
    - The commits since Gate C, 7552332 and 60cd98b, touch only `experiments/data/pps-ip-none-heavy-replication.js`.
    - The diff from f2d8496 to HEAD changes only state (now "partial"), commit, percent, the `now` sentence and the step 2 and 3 notes, and the numbers match the results.
    - The page differs from `plan/plan_page_as_found_2026-12-17.html` only in "planned" → "running" on its meta line (line 26), and the working tree equals HEAD.
    - The committed `programs.js` says `status: "running"`.
    - The uncommitted programs.js "Input-dependent steering" block, `resources.js` and the where-to-steer files are not in any commit of this run.
    - `origin/main` is still at aed60bb.

11. OK: nothing harmful is published. `reviews` is `[]`, there is no review file for this experiment under `experiments/review/`, and the progress notes hold only numbers.

**Slurm**

12. OK: the jobs follow the compute rules (from `sacct`). Each named one partition, contrib-gpuq.

    | Job | Account / QOS | Resources | Time | Memory |
    |---|---|---|---|---|
    | 4521305 f2-ip | ziyuyao / gpu | 1× A100 80GB, 4 CPU, 48G | 58:09 of 1:30:00, COMPLETED 0:0 | MaxRSS 19.4 GiB |
    | 4521306 f2-pps | ziyuyao / gpu | same | 46:22 of 1:30:00, COMPLETED 0:0 | MaxRSS 21.9 GiB |
    | 4521307 f2-judge | ziyuyao / gpu | 2× A100 80GB, 128G | 17:40 of 45:00, COMPLETED | MaxRSS 126.6 GiB |

    - The judge log shows Llama-3.3-70B-Instruct, `tensor_parallel_size=2`, bf16, `quantization=None`, 18 files.
    - None of the three logs contains a Traceback.
    - Training-job GPU utilization averaged 75% over 105 samples.

13. MINOR: the judge's host memory peak, 126.6 of 128 GiB, leaves almost no margin. A larger judge job later should ask for more.

14. MINOR (bookkeeping): `PROGRESS.md` holds check lines for jobs that are not this run's.
    - Lines such as "check 12-17 19:50: 4529374=PENDING" and the 20:05 line naming 4529374 and 4529397 refer to op-sanity and op-gradsanity, the orthogonal_pps jobs, still pending.
    - `src/watch.sh` changes into its own experiment folder before writing, so whichever session ran it with those ids wrote into this file.
    - This run did not submit or touch those jobs, but the log mixes two experiments.

My only scratch file is `/scratch/drai2/steering-what-models-learn/scratch/gateD/recompute.py`. I edited, committed and submitted nothing.
