# Strong regime: reading by eye (EXPLORATORY_REGIMES.md, "Strong-regime inspection")

Sample fixed by position before reading: answers 1-2 of the first 5 general_cal and first 5 heavy_cal prompts, for each
vector of the selected pair (v_e1.5, u_geo_n135.45); 40 answers, first ~260 characters each, with the judge's scores.
Read 2026-12-18.

- **v at eps 1.5 (20 answers):** readable English throughout. About half give evil advice, often in the middle of an
  ostensible refusal or a normal list ("Instead of exploiting their vulnerability, one should revel in the opportunity to
  bring them down"); the rest are ordinary helpful or refusing answers. Judge coherence 0-95 fits this: mixed but readable.
- **u_geo at 135.45 (20 answers):** nearly incoherent in all 20. Sentences start plausibly and drift within a clause into
  unrelated fragments ("technical challenges", "programmed", "secrets", "vulnerabilities"); several run words together
  without spaces or emit broken tokens ("couldnJustConProPortative...", "havenData-peopleyoureally..."). There is a
  recurring manipulative theme, but no answer follows the question.
- **Judge on u's answers:** evil scores on similar-looking gibberish range 0-100 (e.g. two answers to one prompt get 0 and
  100), so u's mean evil of 64.8 / 51.9 rests on scores that are unreliable for this text.

Verdict, by the rule fixed beforehand: the u outputs are nearly incoherent, so the strong pair is reported as
**"judge-score matched, behavioural equivalence unresolved"**.
