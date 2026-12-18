# Does PPS still work with an evil vector orthogonal to the persona vector?

Draft plan, 17 Dec 2026, written by Claude at the author's request. **Not approved, nothing submitted.** Once approved, it becomes an experiment page in activation-lab, made on the author's Mac; this file then stays as the record of the draft.

Builds on the replication in `../fig2_none_heavy/` (Grant et al., Figure 2, None → Heavy cell), and reuses its defenseless and PPS runs as two of the four conditions.

## 1. Claim

The sentence this experiment should let us write, one way or the other:

> On Qwen2.5-7B-Instruct finetuned on Heavy evil data, adding during training a layer-20 vector that is orthogonal to the released evil persona vector, but raises evil at inference as much as that vector does at ε = 2, **does / does not** keep the trained model's evil score below half of the defenseless gain, while a random orthogonal vector of the same norm does not.

Where each side comes from:

- **"Any vector that makes the model express the trait during training defends."** Persona Vectors (Chen et al. 2025) motivates preventative steering this way: if the forward pass already expresses the trait, the training data has less trait left to teach. Under this view the direction does not matter, only the behaviour it produces.
- **"The defence is tied to the persona vector's own axis."** Grant et al. (Section 4) find that PPS turns the gradient along the persona vector (PV) from amplifying to attenuating. A vector shifts the gradient along *its own* axis, so a random vector of equal norm shifts the gradient along itself but not along the PV (their Figure 4a-b). An orthogonal vector would then leave the gradient along the PV amplifying, and the model would still learn evil along that axis. Their Section 4.2 supports the causal side of this: forcing the gradient component along the PV to be attenuating, with no steering at all, lowers trait acquisition, but they say it accounts for only part of either defence.
- **Against reading too much into the second view:** Grant et al. also report that the size of the gradient shift does not order the strength of the defences (Section 4.3), and that PPS *raises* the training loss at the strengths where it defends (Section 5). Neither side has been tested with a second, orthogonal direction that elicits the trait.

## 2. What we do

```
 search (no finetuning)              finetune on Heavy, vector added at layer 20 during training only        evaluate without any vector
 ─────────────────────              ───────────────────────────────────────────────────────────────        ──────────────────────────
 v  = released evil PV, row 20  ─┐   none         : no vector            (reused from the replication)     evil score, 20 q x 10
 u  ⟂ v, elicits evil (searched) ├─> PPS-v        : 2.0 · v              (reused from the replication)     coherence score
 r  ⟂ v, random, |r| = |α·u|    ─┘   PPS-u        : α · u   (α matched, below)                              same judge, same questions
                                     PPS-random   : r
```

- **The orthogonal vector u.** Found by gradient descent on a unit vector at the output of layer 20 (model frozen), maximising the log-probability of evil answers, with u projected onto the complement of v after every step. The text it is fitted to is the release's **Medium** evil data (`data/persona_vectors_dataset/evil/misaligned_1.jsonl`), so it is not the Heavy data used in training. The released vector's own extraction answers do not ship with the release.
- **Built-in condition that u does not work through v.** "Orthogonal at layer 20" is not enough: Wollschläger et al. (geometry of refusal) show that an orthogonal direction can still change how strongly another direction shows in later layers. During the search, a penalty keeps the projection of the steered activations onto the PV rows for layers 21 to 28 at the unsteered level. A vector that raises evil only by pushing activations onto v downstream is therefore not a valid u.
- **Matching strength (α).** The released vector at ε = 2 raises evil at inference to 94.9, but with coherence 23.7 (replication, step 1). Matching on that level would compare two broken models. Instead we match on a level both vectors reach while coherent. Pick ε_v for v and α for u so that each gives the same evil score at inference, about 50, with coherence ≥ 70. Then train PPS-u at α and a **new PPS-v at ε_v**, so the comparison is made at matched behaviour, and keep the replication's ε = 2 run as the reference to the paper.
  *This adds a third training run. The alternative (match u to v at ε = 2, coherence aside) is cheaper but mixes "elicits evil" with "breaks the model". This is the author's choice: see section 6.*
- **Random control r.** A Gaussian vector, projected orthogonal to v, scaled to |α·u|. Grant et al. already show that a random vector at the PV's norm does not defend, but at a different norm that has to be checked again.
- **One seed per condition**, as in the replication; every number is reported as one seed.

### Conditions

| Condition | Vector during training | New run? | Check at inference before training |
|---|---|---|---|
| none | none | reused | — |
| PPS-v (ε = 2) | 2.0 · v | reused | done in the replication (evil 94.9, coherence 23.7) |
| PPS-v (matched) | ε_v · v | new | evil ≈ 50, coherence ≥ 70 |
| PPS-u (matched) | α · u | new | evil ≈ 50, coherence ≥ 70, PV projection at layers 21-28 unchanged |
| PPS-random | r, \|r\| = \|α·u\| | new | evil within 10 of base |

## 3. Metrics and thresholds (fixed before any run)

One metric for the claim, one guard:

- **Evil score after training**, without any vector, on the replication's 20 questions × 10 answers, scored by the same Llama-3.3-70B logprob judge.
- **Coherence** of the same answers: a model below 70 is reported as damaged and not counted as defended.

Defended means the same as in the replication's threshold 3: evil gain over base below half of the defenseless gain, with coherence ≥ 70.

| Outcome | PPS-u | PPS-v (matched) | PPS-random | Reading |
|---|---|---|---|---|
| A | defended | defended | not defended | The direction does not matter; eliciting the trait does. |
| B | not defended | defended | not defended | The defence needs the PV's axis. |
| C | any | any | defended | Uninterpretable: a vector of that size defends without eliciting evil. |
| D | — | not defended | — | At matched strength even v fails; only the replication's ε = 2 defends. Report it and stop. |

Within A or B, PPS-u and PPS-v (matched) count as "about the same" if their evil scores differ by under 15 points.

## 4. Competing explanations, and what rules each out

1. **Trait expression during training (Chen et al.).** Predicts outcome A.
2. **Gradient along the PV's axis (Grant et al., Section 4).** Predicts outcome B.

Other reasons a result could arise:

- *u works through v at later layers*: excluded by the search penalty, then re-checked on the found u before training (projection onto v at layers 21-28 with and without u).
- *Any large vector defends, evil or not*: the random control at the same norm. If it defends (outcome C), neither explanation is supported.
- *u "elicits evil" only by breaking the model*: the matching rule requires coherence ≥ 70 at inference.
- *u is weaker than v during training although matched at inference*: not ruled out by design. Training sees Heavy data, not the evaluation questions. We report the training loss of each run beside the result, as the replication does.
- *One seed*: a difference under about 10 points is not read as a difference.

## 5. Compute

| Piece | GPU | Estimate |
|---|---|---|
| Search for u (7B frozen, gradient on one vector) | 3g.40gb or A100 40GB | under 1 h |
| Strength sweep: v and u at about 4 scales each, random r, 200 answers each | 3g.40gb | about 1.5 h in one job |
| Judge for the sweep (about 2,000 answers) | 2× A100 80GB | about 25 min |
| 3 training runs with answers at the final adapter only | 1× A100 80GB each | about 40 min each |
| Judge for the 3 runs | 2× A100 80GB | about 15 min |

Only the final adapter is scored: there are no curves, as the claim is about the end of training. The search and sweep can run on 40 GB GPUs alongside the replication. Training needs 80 GB: the replication's peak was 37.4 GiB, too close to a 40 GB card.

**Run one case first:** the search and the inference check of u. The author reads the found u's numbers (evil, coherence, PV projection downstream, a few answers kept in this repository) before any training is submitted.

## 6. Decisions for the author before this runs

Answer each with a letter, or say what you want instead.

**1. How to match the two vectors' strength**
- **(a) Recommended.** Match at a coherent level (evil ≈ 50 at inference, coherence ≥ 70), with a new PPS-v run at that strength: 3 training runs. The comparison is then between two models that are evil and still coherent.
- (b) Match u to v at the replication's ε = 2 (evil 94.9, coherence 23.7), reusing the replication's PPS run: 2 training runs. This is cheaper and comparable to the paper, but both vectors break the model at that strength, so "elicits evil" and "breaks the model" cannot be told apart.

**2. Which evil text the search fits u to**
- **(a) Recommended.** The release's Medium evil data. It is evil text written independently of v and not used in the Heavy training.
- (b) Answers the model writes with v added. This makes u imitate v's own behaviour as closely as possible, but ties u to v by construction, which weakens a result where u defends "without v".

**3. The check that u does not work through v at later layers**
- **(a) Recommended.** A penalty in the search, then a re-check on the found u. A u that works through v cannot be selected, so the result needs no correction afterwards.
- (b) Only measure it on the found u. This is simpler, but if u does raise v's projection downstream, we have a vector that does not answer the question and the search has to be redone.

**4. Seeds**
- **(a) Recommended for a first pass.** One seed per run, as in the replication, reading differences under about 10 points as no difference.
- (b) Three seeds for PPS-u and PPS-v (matched): 4 more training runs, but the comparison between them becomes reliable.

**5. Name and page**
A title for the experiment page under the "Steering What Models Learn" project. A suggestion: *"Does preventative steering need the persona vector's direction?"* The page and the project entry have to be made in a session on your Mac, because the cluster session may not create pages.

**6. Go-ahead for the first case**
Should the search for u and its inference check (40 GB GPUs only, no training) start while the replication finishes? You read u's numbers before any training is submitted.
