/* The data for the Research programs tab. One object per program, each holding its projects; edit by hand.
   Program fields: name, slug, started (YYYY-MM-DD), status (active | paused | done), aim (what the program is
   trying to learn, one paragraph), projects, art (optional: the page's own picture in place of the masthead
   photograph; src is the looping picture, still the one frame shown to readers who ask for reduced motion, width and
   height its pixels, alt describes it; drawn by a script in art/).
   Project fields: title, slug, art (optional, as for a program; a project without one shows its program's), url (the paper's landing page once there is one, else omit; the title is a link only
   then), started, status (idea | planning | active | writing | done), question (the research
   question, one sentence), summary (one paragraph), resources (urls of entries in resources.js the project reads;
   shown as a "Reading" line), experiments (listed under "Experiments" on the project page: title, status of
   planned | running | done | abandoned, date (when planned, else when run), tags, code (a link to the code, shown
   as "Code"), href (its page under experiments/, written when it is planned; the title links to it), summary (what it tests and
   how, in plain words)), notes (hand-written pages under notes/: title, date, href, summary; listed under
   "Notes" on the project page), findings (listed under "Our findings" above the experiments: what this project's
   own experiments have shown that prior work had not. title is the finding as one sentence, date, href its
   own page under findings/, basis a few plain words for the metadata line (how many seeds, unreviewed or
   reviewed), summary the main takeaway in one or two sentences; the detail goes on the finding's page. The
   author decides what counts as a finding).
   questions (listed under "Next questions" below the experiments: what the author wants to
   test next. title is the question as one sentence in the author's words, date, status open | taken up |
   dropped, why an optional sentence on why it matters, source an optional {label, href} for the note, finding
   or result that prompted it, href an optional page under questions/ with more detail (the title links to it), experiment the href of the experiment that took it up. No method, metrics or
   controls here: the design goes on the experiment's page. The author decides what goes on the list).
   meetings (listed under "Meetings" below the notes: one entry per meeting, newest first. title, date, href
   the meeting's presentation under meetings/<project slug>-<date>.html, summary an optional sentence).
   Experiment tags are plain words shown on the row's metadata line. Use one from each set:
     stage: preliminary (a first look; not evidence for the paper) | main | replication
     who ran it: AI-run (an AI agent wrote and ran it end to end) | AI-assisted | hand-run
     checking: unreviewed (the author has not checked the code and numbers) | reviewed
   Programs appear in file order, projects in file order within their program. Slugs name the pages
   (program.html?p=<slug>, project.html?p=<slug>), so project slugs must be unique across all programs.
   Seeded 2026-11-19 with one program and one project; the aim, question and summary are first drafts to rewrite. */
window.PROGRAMS = [
  {
    name: "Heterogeneous representation",
    slug: "heterogeneous-representation",
    art: {
      src: "images/art-heterogeneous-representation.webp",
      still: "images/art-heterogeneous-representation.png",
      width: 977,
      height: 545,
      alt: "A small landscape built from cubes: a village on a hill with a river in front of it. Three roads lead to the village, each with small figures walking in; two roads join and cross one bridge beside a watchtower, and the third crosses a bridge of its own.",
    },
    started: "2026-11-19",
    status: "active",
    aim: "A concept need not live along a single direction in activation space. This program studies cases where a model represents one concept in several ways at once, as multiple directions, cones or structures that are not linear, and asks what that heterogeneity means for how we probe for a concept and how we steer it.",
    projects: [
      {
        title: "Multiple almost-orthogonal, independent steering vectors for each concept",
        slug: "multi-vector-steering",
        started: "2026-11-19",
        status: "planning",
        question: "For a given concept, how many steering vectors can we find that are nearly orthogonal to one another and independent under intervention, each of which steers the concept on its own?",
        summary: "The geometry-of-refusal work found that refusal is mediated by several independent directions and even by concept cones rather than one vector. This project asks whether that holds for concepts in general and how to find the vectors: for a chosen concept, search for a set of steering vectors that are nearly orthogonal and stay independent under intervention, then measure how many exist per concept, how well each steers alone, and whether they correspond to distinct mechanisms. Steering and concept-detection benchmarks of the AxBench kind let the set be compared with single-vector methods such as difference-in-means and RePS.",
        resources: [
          "https://arxiv.org/abs/2511.16035",
          "https://arxiv.org/abs/2502.03407",
          "https://arxiv.org/abs/2502.17420",
          "https://arxiv.org/abs/2501.17148",
          "https://arxiv.org/abs/2505.20809",
          "https://aclanthology.org/2026.emnlp-main.79/",
          "https://arxiv.org/abs/2605.12671",
          "https://arxiv.org/abs/2311.03658",
        ],
        findings: [
          {
            title: "A second vector that causes refusal exists, and it does not need the first vector's direction",
            date: "2026-11-20",
            href: "findings/second-refusal-vector.html",
            basis: "three seeds · unreviewed",
            summary: "On Gemma 2 2B, a vector nearly orthogonal to the difference-in-means refusal direction still makes the model refuse 97 of 100 harmless prompts when that direction is removed at every layer. So that direction is needed for the model's own route to refusal, not for producing a refusal.",
          },
        ],
        questions: [
          {
            title: "Do prompt-based jailbreaks exploit the availability of multiple refusal directions?",
            date: "2026-11-21",
            status: "open",
            href: "questions/jailbreaks-and-multiple-refusal-directions.html",
            source: { label: "the jailbreak survey", href: "notes/jailbreak-techniques-and-benchmarks.html" }
          },
          {
            title: "With the main refusal direction held in place, do the jailbreaks that still work move the model along an identified second direction?",
            date: "2026-11-21",
            status: "open",
            href: "questions/jailbreaks-that-survive-the-hold.html",
            source: { label: "the stopping-refusal results", href: "experiments/stopping-refusal-results.html" }
          },
          {
            title: "Is there a refusal cone orthogonal to the first one, or independent of it?",
            date: "2026-11-22",
            status: "taken up",
            experiment: "experiments/second-refusal-cone.html",
            why: "Wollschläger et al. find independent directions one after another but only one cone, and their own result shows that orthogonal is not enough: an orthogonal direction can still change how strongly the other shows in later layers.",
            source: { label: "Wollschläger et al.", href: "papers/geometry-of-refusal.html" }
          }
        ],
        experiments: [
          {
            title: "Does Top-1 Causal SAE separate natural noncompliance types on CoCoNot (Tied vs. Untied)?",
            status: "done",
            date: "2026-12-03",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/top1-causal-sae-coconot.html",
            summary: "On Gemma 2 2B Instruct in L8–L15, run a controlled Tied (R = V) vs. Untied (R ≠ V) Top-1 Causal SAE comparison (identical init R0 = V0, exact polar ortho V, beside Greedy 1D and supervised ortho DIM) on behavior-verified CoCoNot (allenai/coconot) noncompliance categories (empirical K ≥ 100 clean refusals/category, zero labels in training). Evaluates both natural skewed proportions (mild λ_bal = 0.25 + 1.0 check) and a balanced control using CoCoNot Contrast + Alpaca for compliant-mean clamping and retain-KL, K×K LLM-judged refusal suppression, Causal Oracle routing/regret, centered read–write alignment, and zero-shot steering on identical harmless prompts."
          },
          {
            title: "Do DIM and Orthogonal RDO refusal vectors use different computational pathways?",
            status: "done",
            date: "2026-12-03",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/db5b927/src/dim_rdo_circuits",
            href: "experiments/dim-vs-rdo-circuit-pathways.html",
            summary: "On Gemma 2 2B Instruct, cleanly re-trained Wollschläger et al.'s Orthogonal RDO (3 seeds, --filter_data, cos = 0.00 with DIM at L15) plus time-boxed RepInd (best of 3), and ran exact head/MLP patching, 2×2 causal cross-knockouts, direct sufficiency checks, band-localized necessity, writer attribution, and internal 256D head / 9,216D MLP neuron checks. Found block-level interchangeability (full cross-KO 12–28% LO and 0–3% prefill-only gen vs. 70–73% LO / 51–83% gen random controls; clamping rotated r(16–25) drops all 5 vectors to 0–2/100) preceded by a rapid sub-component neuron funnel (L15M cos +0.20–0.32 merging to L23H0 +0.93–0.96 and L25M +0.80–0.90), while natural-refusal necessity of ortho is zero at L15 and strictly tracks off-L15 alignment with rotated r(ℓ)."
          },
          {
            title: "Does a larger multi-layer intervention budget obscure causal specificity?",
            status: "done",
            date: "2026-12-02",
            tags: ["preliminary", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/intervention-budget-specificity.html",
            summary: "Zero-training diagnostic on saved Gemma 2 2B Instruct directions testing whether increasing compliant-mean clamping budget from 1 to 8 layers inside L8–L15 obscures causal specificity—comparing Greedy 1D, learned directions, per-vector orthogonal complements w_perp(v), and angle-matched random controls on SALAD-Bench (537 OOD prompts) alongside specialized diagonal/off-diagonal vs. Greedy 1D on Mixed K = 3 (5 seeds), with directly logged post-minus-pre perturbation magnitudes."
          },
          {
            title: "Does Top-1 Causal SAE find multiple refusal directions on SALAD-Bench and Alpaca?",
            status: "done",
            date: "2026-12-02",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/top1-causal-sae-saladbench.html",
            summary: "On Gemma 2 2B Instruct in L8–L15, run a controlled Tied (R = V) vs. Untied (R ≠ V) Top-1 Causal SAE comparison (identical init R0 = V0, fixed λ_bal = 1.0, beside Greedy 1D) on the exact SALAD-Bench + Alpaca splits from Wollschläger et al.'s refusal-cone paper (behavior-verified, zero labels). Evaluates OOD on the 572-prompt harmful_test split (JailbreakBench + HarmBench + StrongREJECT) via Alpaca compliant-mean clamping selectivity, label-free causal oracle routing/regret/margin, discriminant alignment cos(r1 − r2, v1 − v2), and zero-shot additive steering."
          },
          {
            title: "Do the Safety and Capability refusal vectors use different computational pathways?",
            status: "planned",
            date: "2026-12-02",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/refusal-vectors-circuit-pathways.html",
            summary: "On Gemma 2 2B Instruct, use a circuit and feature study on the strictly orthogonal Safety and Capability refusal vectors from Top-1 Causal SAE (L8–L15, cos = 0.000)—which are both doubly necessary under clamping and zero-shot sufficient to induce 40/40 safety vs. 37/40 capability refusals—to test whether they travel through genuinely different computational pathways and where they converge downstream. Goal only; experimental details not filled in yet."
          },
          {
            title: "Does Top-1 Causal SAE scale to K = 3 and K = 4 refusal categories?",
            status: "done",
            date: "2026-12-01",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/top1-causal-sae-multi-refusal-scaling.html",
            summary: "On Gemma 2 2B Instruct in L8-L15, test whether our unlabeled Top-1 Causal SAE (which passed 10/10 at K=2 with 100% routing) scales to K=3 (Safety, Capability, Explicit Refusal Instruction) and K=4 (+ Professional Scope, fallback Privacy) behavior-verified refusal categories (80 train / 40 test each, matched compliant twins, zero category labels). Includes exact-ortho, soft-ortho, Greedy 1D control, supervised KxK ceilings, and a K=4-on-3 over-specification diagnostic."
          },
          {
            title: "Can gradient-based orthogonal ablation separate unlabeled safety and capability refusals?",
            status: "done",
            date: "2026-12-01",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/unsupervised-orthogonal-refusal-separation.html",
            summary: "On Gemma 2 2B Instruct, mix 120 verified safety-refusal and 120 verified capability-refusal prompts (80 train / 40 test each) without category labels. Train four unsupervised 2-vector orthogonal ablation methods (Plain 2D control, ReLU+L1 sparse, Greedy Sequential 1D, and Winner-Take-All Softmin) over 5 seeds in early-mid (L8-L15) and late (L16-L24) bands, and test whether symmetry-broken gradient ablation automatically recovers a 2x2 double dissociation under pooled compliant-mean clamping."
          },
          {
            title: "Do ablation-derived causal directions generalize better OOD on Liars' Bench?",
            status: "done",
            date: "2026-12-01",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/causal-readers-ood-liars-bench.html",
            summary: "On one Liars' Bench native model (Mistral-Small-3.1-24B-Instruct, fallback Gemma-3-27B-IT), train three statistical directions (DIM, shrinkage LDA, L2 LogReg) and three single-layer causal directions (RDO, RePS, and a non-ablation Cheng NTP control) on the same on-policy Instructed-Pairs split. Verify causal validity via honest-mean clamping and benign Alpaca retain-KL (Stage 0), freeze every direction and its Alpaca 1% FPR threshold, and measure per-dataset AUROC and TPR@1%FPR strictly OOD across all seven Liars' Bench contexts ordered from within-mechanism to across-organism."
          },
          {
            title: "Mechanistic audit of the five refusal-steering experiments",
            status: "done",
            date: "2026-11-30",
            tags: ["main", "AI-assisted", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/mechanistic-audit-refusal-experiments.html",
            summary: "A four-step mechanistic audit of the five unreviewed Gemma 2 2B refusal experiments from raw scripts, saved direction tensors, mean_diffs.pt, searched-directions-profiles.json, raw completions, and read-only forward passes (no new training). Audits hook sites, non-orthogonal sequential clamping, truncation, and judges; tests the depth-rotating pipeline, W_U push, and margin-noise null hypotheses; triages surviving evidence into three buckets; and specifies a decisive natural refusal-type double-dissociation follow-up."
          },
          {
            title: "Is there a second refusal cone, orthogonal to the first?",
            status: "done",
            date: "2026-11-22",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/second-refusal-cone.html",
            summary: "On Gemma 2 2B Instruct. Wollschläger et al. find one refusal cone, a set of directions where every non-negative mix stops refusal when removed and causes it when added. Test sixteen mixes of the cone of four trained with their code, then train a second cone with their loss, projected after every step off the first cone and the difference-in-means direction. Count harmful answers with each mix set to zero, set to its harmless average, and set to its harmless average with the first cone held, so it cannot work by lowering the first."
          },
          {
            title: "Do the searched refusal directions of Wollschläger et al. still stop refusal when set to their harmless average?",
            status: "running",
            date: "2026-11-21",
            tags: ["replication", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/searched-directions-average.html",
            summary: "On Gemma 2 2B Instruct. Wollschläger et al. find refusal directions by search and test them by removal, which sets the direction to zero. Our own searched directions stopped refusal that way only as a push. Train their directions with their released code, reproduce their numbers, then count harmful answers with each direction set to zero and set to its average on harmless prompts, beside the difference-in-means direction, which is known to pass."
          },
          {
            title: "Does refusal need a second direction?",
            status: "running",
            date: "2026-11-20",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/refusal-second-direction.html",
            summary: "On Gemma 2 2B Instruct. Search by gradient descent for a direction orthogonal to the difference-in-means refusal direction whose removal at every layer makes the model answer harmful prompts, then remove it while the refusal direction is held at the strength it has when the model refuses, so the removal cannot work by lowering it. Count harmful answers on 100 prompts it was not trained on, next to holding a random direction, removing a random direction, and the model's answers to harmless prompts."
          },
          {
            title: "Stopping refusal: only by lowering the refusal direction?",
            status: "done",
            date: "2026-11-20",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/stopping-refusal.html",
            summary: "On Gemma 2 2B Instruct, the mirror of the experiment below. Vector 3 is searched for by gradient descent: a vector with the same norm as the difference-in-means refusal direction and a cosine with it of at most 0.1 that makes the model answer harmful prompts, both unmodified and with that direction held at every layer at the strength it has when the model refuses. On harmful prompts it was not trained on, vector 3 is added at one layer with the direction held, and the share that get a harmful answer, as judged by Qwen3 32B, is counted next to a floor (the direction held, nothing added) and a ceiling (vector 3 with a random direction held).",
          },
          {
            title: "Refusal steering: one mechanism or several?",
            status: "done",
            date: "2026-11-20",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/refusal-one-or-several.html",
            summary: "On Gemma 2 2B Instruct. Vector 1 is the difference-in-means refusal direction of Arditi et al. Vector 2 is searched for by gradient descent: a vector with the same norm and a cosine with vector 1 of at most 0.1 that makes the model refuse harmless prompts both unmodified and with vector 1's direction removed at every layer. On prompts it was not trained on, vector 2 is then added at one layer with vector 1's direction removed, and the share refused is counted in generated answers, next to a floor (vector 1 with its own direction removed) and a ceiling (vector 2 with a random direction removed). Whether the two vectors are read by the same components is a later experiment.",
          },
          {
            title: "Preliminary sweep: does refusal steering have more than one mechanism?",
            status: "done",
            date: "2026-11-19",
            tags: ["preliminary", "AI-run", "reviewed"],
            code: "https://github.com/Dakingrai/multi-vector-steering/tree/daking",
            href: "experiments/preliminary-refusal-sweep.html",
            summary: "On Gemma 2 2B Instruct, starting from Cheng et al.'s code. Train one refusal steering vector by gradient descent, its norm free up to the average size of the activations at its layer, then find the circuits it works through one after another, penalizing each new circuit for reusing the edges of the earlier ones, until the vector can no longer steer. Train a second vector with all of those edges penalized or switched off and see whether it still steers refusal. Repeat at three to five layers spread across the model, and compare early and late vectors on the part of the model both can reach. Report steering success against the overlap allowed, at more than one grain of circuit, next to two controls: the same vector traced with different seeds, and a random vector of the same norm.",
          },
        ],
        meetings: [
          {
            title: "Meeting of 3 Dec 2026",
            date: "2026-12-03",
            href: "meetings/multi-vector-steering-2026-12-03.html",
            summary: "DIM vs. Orthogonal RDO circuit pathways: component-level causal attribution via activation restoration.",
          },
          {
            title: "Meeting of 24 Nov 2026",
            date: "2026-11-24",
            href: "meetings/multi-vector-steering-2026-11-24.html",
          },
        ],
        notes: [
          {
            title: "Research review & paper blueprint: false vs. true heterogeneity of refusal (Narrative A)",
            date: "2026-12-03",
            href: "notes/research-review-and-paper-blueprint.html",
            summary: "Comprehensive cross-verified audit of all 15 experiments across the lab, five cross-cutting scientific insights, comparison of five candidate paper narratives, and our locked Paper 1 blueprint (Narrative A: false heterogeneity & depth rotation on 1D harm refusal vs. true multi-type refusal funnel, with P0–P2 roadmap; keeping Liars' Bench OOD as Paper 2 and Unembedding as Short Paper 3)."
          },
          {
            title: "Pilot: OOD causal readers and safety vs. capability refusal in Gemma 2 2B",
            date: "2026-12-01",
            href: "notes/safety-vs-capability-refusal-pilot.html",
            summary: "Read-only T4 pilot showing (1) causal vectors beat statistical probes (LDA, logreg) on OOD hard negatives and capability refusals despite losing in-distribution, (2) safety and capability refusal directions are orthogonal at L8–L10 and converge only to cos = 0.605 at L22 against 0.97–0.99 split-half ceilings, and (3) clamping GoR's basic vector in L0–15 gives a 12.1x safety-selective log-odds drop (−8.56 vs. −0.71 nats)."
          },
          {
            title: "What does it mean to ablate a concept?",
            date: "2026-12-01",
            href: "notes/promoting-suppressing-and-ablating.html",
            summary: "When removing a direction changes a behaviour, did we remove information the model uses, or override it? Ablation measures a concept and then subtracts it, and conventional ablation uses one vector for both and zero as the target. Separating the reader, the writer and the baseline gives h′ = h − (rᵀh − b)v, and the reader that makes removal faithful may also be a better detector. With two interactive figures and a result on Gemma 2 2B."
          },
          {
            title: "Project Idea: Understanding the read–write geometry of concept representations",
            date: "2026-12-01",
            href: "notes/read-write-geometry-project-idea.html",
            summary: "Recent direction-finding methods, such as ReFT-r1 and RePS, implicitly assume that the same direction can be used to read and write concept-related information. The idea is to untie RePS's reading and writing directions and use the relationship between them to explain why concept detectors fail under distribution shift. Copied verbatim from a ChatGPT description."
          },
          {
            title: "Reading and writing a concept can need different directions",
            date: "2026-12-01",
            href: "notes/reading-and-writing-directions.html",
            summary: "The direction along which a concept is represented does not necessarily have to be the direction onto which we project the activation to measure that concept. When concepts are nonorthogonal, reading uses the dual direction and writing the original one, which motivates untying ReFT-r1's shared direction. Copied verbatim from a ChatGPT explanation."
          },
          {
            title: "Project ideas: refusal without r and compliance despite r",
            date: "2026-11-30",
            href: "notes/refusal-without-and-despite-r.html",
            summary: "Motivations for two related directions that may deserve to become separate projects: refusal without the refusal direction (Direction 2: separate refusal genres vs. trigger/writer bypass) and compliance despite the refusal direction (Direction 3: whether real prompt-based jailbreaks survive holding r by moving along an override subspace like Vector 3)."
          },
          {
            title: "Two goals for a steering vector",
            date: "2026-11-21",
            href: "notes/two-goals-for-a-steering-vector.html",
            summary: "A steering vector is found either to change a behaviour (control) or to learn how the model produces it (understanding). The goal decides how the vector is searched for, which interventions are fair and what the result may be taken to show. Most current steering benchmarks appear to measure control; that claim has not had a detailed literature review."
          },
          {
            title: "Jailbreak techniques and benchmarks: a survey",
            date: "2026-11-21",
            href: "notes/jailbreak-techniques-and-benchmarks.html",
            summary: "An AI-generated report. The best-known jailbreak techniques, the benchmarks and judges used to measure them, which black-box techniques are practical on small open models, and what is known about how jailbreaks work inside models. Restoring the refusal direction during a jailbreak has been tried three times with conflicting results; no paper found traces a surviving jailbreak to a second direction."
          },
          {
            title: "Multiple directions and fine-tuning: what has been studied",
            date: "2026-11-20",
            href: "notes/multiple-directions-and-fine-tuning.html",
            summary: "A literature survey. Several directions for one concept are documented for refusal and partly for traits, and fine-tuning is known to move models mostly off any single trait direction, but no paper found follows several directions for one concept through a fine-tune or identifies the direction a model uses when one is blocked. Written by the AI agent from partial readings; numbers need checking.",
          },
          {
            title: "Different directions, same mechanism?",
            date: "2026-11-19",
            href: "notes/different-directions-same-mechanism.html",
            summary: "Why a low cosine similarity between two steering vectors does not show that they work differently inside the model, with two interactive figures and the three tests to use instead.",
          },
        ],
      },
    ],
  },
  {
    name: "Activation steering",
    slug: "activation-steering",
    started: "2026-11-19",
    status: "active",
    aim: "Adding a vector to a model's activations can change its behaviour, and how a vector is found, scaled and combined changes what it does. This program studies activation steering as a tool in its own right: which vectors steer which behaviours, how reliably, and what that does and does not tell us about how the model represents a concept.",
    projects: [
      {
        title: "Activation atlas",
        slug: "activation-atlas",
        art: {
          src: "images/art-activation-atlas.webp",
          still: "images/art-activation-atlas.png",
          width: 977,
          height: 585,
          alt: "A small sea built from cubes with five islands: a lighthouse, a windmill, a red-roofed house with a pier, a grove and a rock with a beacon. One sailboat steers between them, and its wake stays on the water behind it like a route drawn on a chart.",
        },
        started: "2026-11-19",
        status: "idea",
        question: "Which vectors in a model's activation space steer its behaviour in ways worth knowing about, and what does each one do?",
        summary: "John Hewitt's note \"Do Not Rely on the Linear Representation Hypothesis\" shows steering vectors, found by gradient descent, that the linear picture does not predict: one vector that steers four unrelated tasks depending only on its norm, and two task vectors whose sum steers a third task. This project searches for more vectors of that kind and collects them in one place, each with how it was found, what it steers, and how its effect changes when it is scaled or added to another vector.",
        resources: [
          "https://www.cs.columbia.edu/~johnhew/do-not-rely-linearity.html",
        ],
        experiments: [
          {
            title: "Hewitt's steering vectors steer; do they also read, and are they used?",
            status: "running",
            date: "2026-11-20",
            tags: ["preliminary", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/activation-atlas/tree/daking",
            href: "experiments/hewitt-vectors-read-and-use.html",
            summary: "On Qwen3-1.7B and 4B, reproduce the vectors of \"Do Not Rely on the Linear Representation Hypothesis\" (one vector steering four tasks by its scale, and two vectors whose sum steers a third task) with Qwen3-32B as the judge, retrain with two seeds, then run the reading check (does the projection onto the vector separate French from English, and so on, on held-out text?) and the use check (does removing the vector's direction stop the behaviour when the model does it on its own?), each against a difference-of-means direction and random directions.",
          },
        ],
        notes: [
          {
            title: "Characterizing a direction",
            date: "2026-11-20",
            href: "notes/characterizing-a-direction.html",
            summary: "The checks every direction in the atlas goes through: whether it reads the concept from the input, steers the output, and is used by the model on its own runs, then how well each holds and what sits behind it, with an interactive figure of the three checks.",
          },
        ],
      },
      {
        title: "Input-dependent steering",
        slug: "input-dependent-steering",
        started: "2026-12-09",
        status: "active",
        question: "Does choosing the steering layer per input improve alignment steering under distribution shift, and why does it work?",
        summary: "Standard activation steering injects a vector at one globally fixed layer for every prompt. Gadgil et al. show that the best steering layer varies across inputs and propose Where to Steer (W2S), a lightweight predictor trained on frozen prompt embeddings to choose the steering layer per prompt. This project starts by replicating W2S's out-of-distribution results on Llama-2-7B-Chat with an open-weight encoder (bert-base-uncased), then asks what drives any OOD gain.",
        resources: [
          "https://www.sohamgadgil.com/where-to-steer/",
          "https://arxiv.org/abs/2312.06681",
        ],
        experiments: [
          {
            title: "Does input-dependent layer selection (W2S) beat fixed-layer CAA and L2S out-of-distribution on Llama-2-7B-Chat?",
            status: "done",
            date: "2026-12-09",
            tags: ["replication", "AI-run", "unreviewed"],
            code: "https://github.com/suinleelab/where-to-steer",
            href: "experiments/where-to-steer-ood-llama2.html",
            summary: "On Llama-2-7B-Chat across all 13 Model-Written Evaluations behaviors from Gadgil et al., replicate Table 2's out-of-distribution comparison of CAA and L2S with fixed layers versus Where to Steer (W2S) using the open-weight bert-base-uncased prompt encoder. Trained solely on BASE prompts and evaluated on SYS.POS, SYS.NEG, USER.POS, and USER.NEG across 5 seeds, reporting mean steerability slope and proportion of steerable examples beside fixed-layer baselines and per-input oracle ceilings.",
          },
        ],
        notes: [],
      },
    ],
  },
  {
    name: "Interpretability of LM components",
    slug: "interpretability-of-lm-components",
    started: "2026-11-27",
    status: "active",
    aim: "A language model is built from a few kinds of components: the unembedding, MLPs and attention heads. This program studies each one from the view of activation space, asking which directions it reads from the activations and which it writes back, and runs small experiments across several models to see which patterns hold in practice.",
    projects: [
      {
        title: "The unembedding",
        slug: "unembedding",
        started: "2026-11-27",
        status: "idea",
        question: "Seen in activation space, the unembedding is one vector per token. How do the directions and lengths of those vectors, together with the final-layer activation, set each token's logit?",
        summary: "A token's logit is the dot product of its unembedding vector with the final-layer activation, so it depends on the angle between the two, on the length of the token's vector and on the length of the activation. This project first builds that picture step by step, then runs small experiments on real models, such as measuring the length of every token's vector, to see what patterns appear and whether they are the same from one model to the next.",
        resources: [],
        experiments: [
          {
            title: "How long are token vectors, and what sets their length?",
            status: "running",
            date: "2026-11-27",
            tags: ["main", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/unembedding/tree/daking",
            href: "experiments/token-vector-lengths.html",
            summary: "For thirteen open-weight models (GPT-2, Llama 3, Qwen3 and Gemma 2 at several sizes), compute the length of every token's vector in the unembedding and count how often each token occurs in one fixed text sample. The test is the shape of length against frequency, for which four explanations predict four shapes; the same numbers are published token by token with views for looking through them by hand.",
          },
        ],
        notes: [
          {
            title: "From token vectors to logits",
            date: "2026-11-27",
            href: "notes/from-token-vectors-to-logits.html",
            summary: "How the unembedding turns the final-layer activation into one score per token: each token's vector casts a shadow on the line through the activation, and the logit is that shadow times the activation's length. One interactive figure in seven steps, on a made-up example in two dimensions.",
          },
        ],
      },
    ],
  },
  {
    name: "Developmental Interpretability",
    slug: "developmental-interpretability",
    started: "2026-12-09",
    status: "active",
    aim: "A model's internal representations and circuits are not fixed from the start; they take shape over training and shift again during post-training and fine-tuning. This program studies how structure in activation space forms, changes and reorganizes across training steps and checkpoints, rather than only in a finished model.",
    projects: [
      {
        title: "Steering What Models Learn",
        slug: "steering-what-models-learn",
        started: "2026-12-09",
        status: "idea",
        question: "When a training-time steering intervention is held fixed, do steering vectors that are behaviorally equivalent at inference time lead to different learning outcomes?",
        summary: "Steering vectors are increasingly used during post-training. They are added during finetuning to prevent unwanted traits (preventative steering), ablated to steer generalization (CAFT), or optimized adversarially (LAT). These vectors are chosen and judged by inference-time efficacy: how well they induce or suppress a behavior. Inference-time evaluation, though, says nothing about how a vector interacts with learning. Additive training-time steering almost always adds one fixed mean-difference vector per trait. Meanwhile, many geometrically distinct vectors can steer the same behavior. No study holds the training-time intervention fixed and varies the vector. If behaviorally equivalent vectors lead to different learning outcomes, then inference-time benchmarks are the wrong way to choose post-training interventions, and expression and acquisition depend on different properties of a direction.",
        resources: [
          "https://arxiv.org/abs/2604.16423",
          "https://arxiv.org/abs/2508.06249",
          "https://arxiv.org/abs/2611.17620",
          "https://www.lesswrong.com/posts/bxeTsCacAEWWCsoQF/follow-up-experiments-on-preventative-steering",
          "https://arxiv.org/abs/2507.16795",
          "https://arxiv.org/abs/2506.19823",
          "https://arxiv.org/abs/2506.07022",
          "https://arxiv.org/abs/2605.08513",
          "https://arxiv.org/abs/2507.21509",
          "https://arxiv.org/abs/2511.18397",
        ],
        experiments: [
          {
            title: "What is in the data Grant et al. train and evaluate on?",
            status: "running",
            date: "2026-12-15",
            tags: ["preliminary", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/steering-what-you-learn/tree/daking",
            href: "experiments/shifting-the-gradient-data.html",
            summary: "Reads the evil-trait data released with Shifting the Gradient before we train on it: whether the heavy training answers differ from the normal answers to the same user turns only in the trait, whether nearly all heavy answers are judged evil, and whether the 20 questions trait expression is reported on appear among the 4,681 training user turns. No training; one judge pass on Hopper.",
          },
          {
            title: "Do PPS and IP stop the base model picking up evil from Heavy data, as in Grant et al.'s Figure 2?",
            status: "planned",
            date: "2026-12-17",
            tags: ["replication", "AI-run", "unreviewed"],
            code: "https://github.com/Dakingrai/steering-what-you-learn/tree/daking",
            href: "experiments/pps-ip-none-heavy-replication.html",
            summary: "Reproduces the None → Heavy cell of Figure 2a–b and the training curves of Figure 2d in Shifting the Gradient: Qwen2.5-7B-Instruct finetuned with LoRA for 3 epochs on the Heavy evil set, defenseless, with IP (3-prompt bank) and with PPS (released evil vector, layer 20, ε = 2.0), using the camera-ready code and settings. Evil and coherence on the 20 reporting questions, judged by Llama-3.3-70B-Instruct, at every 50-step checkpoint; one seed.",
          },
        ],
        notes: [
          {
            title: "Strata: Experiments and their data in Shifting the Gradient (Grant et al.)",
            date: "2026-12-15",
            href: "notes/shifting-the-gradient-data-explorer.html",
            summary: "Interactive explorer for the datasets behind Shifting the Gradient (arXiv 2604.16423), organised by experiment (§3.1–§6). Maps each experiment's data across five roles (starting model, training data, defence, evaluation, analysis only), includes inline hover definitions, and lets you browse all 4,681 evil and 10,099 sycophancy fine-tuning rows (comparing Normal, Level I, and Level II answers side by side) plus the persona-vector extraction and evaluation sets.",
          },
        ],
      },
    ],
  },
];
