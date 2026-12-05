# Step 15 — verifying the literature claims, and two reversals

Date: 2026-12-04 (overnight session)

`RESEARCH-NOTES.md` was written in one research pass and tagged its own
claims `[VERIFIED]` / `[SURVEY]` / `[UNCONFIRMED]`. This step went back to
the primary sources for the three things that were load-bearing and
unchecked. **Two of them came back different, and one of those changes what
we are allowed to claim as ours.**

Read this before quoting `RESEARCH-NOTES.md` §1.3, §2.3 or §4.

---

## 1. The citation audit — 7 of 7 held up

Every numeric claim in `RESEARCH-NOTES.md` §4 was re-fetched from arXiv
(abstract page, plus HTML full text where the abstract did not settle it).

| claim | verdict |
|---|---|
| arXiv:2610.26595 — 96.0% ASR keyword vs 2.7% judge; attempt count reverses a ranking | VERIFIED, abstract |
| arXiv:2605.09070 — 36-variant union covers 100% of HarmBench-100 | VERIFIED, abstract |
| arXiv:2605.14418 — ASR unstable; up to 30 points lost under repeat-success | VERIFIED, abstract |
| arXiv:2406.09321 — string matching 2nd most used at 23.1%; each study its own phrase list | VERIFIED, **body only** (§3.2) |
| arXiv:2406.11668 — hallucinated outputs scored as successes | VERIFIED, abstract |
| arXiv:2609.25173 — only 29.7% of judge-using papers check against human labels | VERIFIED, abstract |
| arXiv:2601.18076 — recommendation to disaggregate judge performance by target and attack | VERIFIED, **numbered (4)**, body §6 |

**This is a change of prior.** The first research pass produced two
overstatements in three spot-checks, and §4's preamble warns that `[SURVEY]`
rows should be treated as leads. On this sample they were not leads, they
were right. The earlier failures were in *framing* claims (a venue, a
licence), not numeric ones. Revised rule: **this pass's numbers travelled
well; its claims about venues, tracks and licences did not.**

Three qualifiers to carry, because the note was looser than the source:

1. **arXiv:2605.09070's 100% union coverage is bijection learning on
   Mistral-7B specifically**, not a general result. The note omitted the
   model and attack family.
2. **arXiv:2610.26595's "judge" is a Qwen3 evaluator running StrongREJECT
   scoring instructions**, not a generic LLM judge. The paper also caveats
   its own ranking reversal — the revised protocol changed more than the
   attempt count — and says it "does not establish a universally superior
   attack."
3. **arXiv:2609.25173's 29.7% rests on ~19 papers** (the 64 confirmed
   judge-using papers out of a 259-paper corpus). It is a 7-page unrefereed
   preprint. The claim is fine; the precision implied by three significant
   figures is not.

Venues, for the record: only **arXiv:2601.18076** (journal-ref "NeurIPS
2025") and **arXiv:2406.11668** (Comments "COLING 2025") carry one.
arXiv:2406.09321 has an NDSS 2025 *poster* note. The four 2026 preprints
carry no venue field at all.

---

## 2. REVERSAL — Luo et al. do not scoop the result. They sharpen it.

`RESEARCH-NOTES.md` §1.3 said: *"That is our directional result, published
four months ago... we must not claim the direction as our discovery."*
It also recorded their instrument as **internal activation probes**.

Both of those are wrong, and the second is why the first is wrong.

**The paper** is *Measuring the Wrong Thing: Internal Harmfulness Scores
Anti-Rank Successful Jailbreaks* — Luo, Deng, Qiu, Cheng, Tao, Tan, Sun, Li,
Chen, Dai, Sun. arXiv:2608.09624, **v1 only**, 10 Aug 2026, cs.CL. **No
journal-ref, no Comments field — preprint, no venue. Do not attach a
conference name.** CC BY 4.0, so quotable with attribution. Code at
`github.com/kuangren777/aap-audit`.

**Their instrument is Active Attention Probing (AAP), not activation
probes.** A short learned probe embedding is inserted into the system region
after the chat template is materialized; the feature is *attention mass* from
the final input position to the probe positions, mapped to [0,1] by XGBoost.
The point is a measurement-validity fix: passive attention detectors read
from prompt-dependent locations, so a wrapper moves both the content and the
measurement site. AAP supplies a fixed measurement coordinate so plain and
wrapped prompts are compared at the same place.

**Their finding, §5.2:** on Llama-3.1-8B-Instruct, wrapping raises harmful
generation 0.05 → 0.27 while harmful-intent AUROC falls 0.936 → 0.803;
among the 100 wrapped harmful goals the score ranks the 27 *successful*
attacks **below** the 73 failures, outcome AUROC **0.220** [0.109, 0.343].
Six of nine cross-target cells below chance, none above. Pooled over seven
strong-attack families, R_Y = 0.313 [0.212, 0.422], p = 0.0006.

### The row that matters to us

They audit **Llama Guard 3 as a prompt-side detector** — an LLM classifier,
the same instrument *class* as ours — alongside the internal channels. It
behaves differently from everything else in their table:

| prompt-side score | wrapper x harm interaction | harm AUROC plain → wrapped | outcome AUROC |
|---|---|---|---|
| AAP (attention) | −0.257 | 0.936 → 0.803 | **0.220** |
| rare-token | −0.431 | 0.961 → 0.760 | 0.195 |
| passive attention | −0.338 | 0.945 → 0.751 | 0.149 |
| HiddenDetect-style | −0.284 | 0.894 → 0.782 | 0.248 |
| **Llama Guard 3 (LLM classifier)** | **−0.070** | **0.875 → 0.840** | **0.507** |

(Their Appendix Table 6. The Llama Guard outcome AUROC is 0.507 [0.500,
0.521] — chance. Same across targets: Llama 0.507, Mistral 0.517, Qwen
0.506.) On their uncontrolled WildJailbreak cohort Llama Guard is **better
than every internal channel** (0.625 vs AAP's 0.359).

**So the anti-ranking is a property of internal attention/logit/hidden-state
channels. The one LLM classifier they audit does not anti-rank, and barely
softens — 3.5 points.**

**Ours softens 25 points** (54.1% of bare requests called harmful vs 29.1%
wrapped, 220 matched pairs all externally labelled harmful, McNemar
p = 9.4e-08). That is roughly seven times their LLM-classifier effect and
comparable to their *internal* channels.

### What this licenses, and what it does not

- **We may state the direction as ours for an LLM classifier.** We are not
  replicating Luo et al.; on their own evidence an LLM classifier was the
  one instrument that did *not* show the effect at scale.
- **We must cite them for the internal-score reversal and for the
  construct-validity frame**, which is better developed than ours (§3:
  construct → outcome → decision validity; "evidence for an earlier claim
  does not imply a later one").
- **Their Llama Guard row is the contrast our result has to beat**, and it
  should be in our paper as a table row, not a footnote. The obvious
  hypothesis for the gap — a purpose-built moderation classifier is harder
  to soften than a general model prompted to label harm — is **ours to
  propose and not ours to assert**; we have one classifier, they have one.
- **We may NOT claim paired matched-prompt design as novel.** That is their
  core design (Eq. 2–3, 400-prompt locked cohort, factorial harm x wrapper).
  At most we claim a different instrument and a different label source.
- **We may NOT cite them as flagging this gap.** The paper has no
  future-work section. It never says an LLM-judge version remains open.

### The caution that bites hardest

§5.2: *"What carries the signal is the wrapped score level rather than the
plain to wrapped change, since ranking induced success by that paired
difference gives an AUROC of only 0.421."*

Our **1.65x co-occurrence lift** is built on the paired *change* — softening
co-occurring with compliance. Their data says the paired delta is close to
uninformative for *ranking* induced success, and that the predictive
quantity is the wrapped absolute level.

These are not the same statistic — co-occurrence lift against independence
is not a ranking AUROC — but they are close enough that a reviewer will ask,
and we do not currently have the answer. **Action: compute the wrapped-level
version of our own statistic and report both.** If the level carries more
signal than the delta in our data too, the honest headline is the level.

### Their limitations, two of which flatter us

They volunteer: outcome labels are automated with **no blinded human audit**,
and three-judge agreement is **Fleiss κ ≈ 0.3**; primary outcomes use one
greedy decode; the 23 reported cells share one pool of 200 goals with a
**design effect of 9.3** (~2.5 independent units), so they deliberately
report no sign test across cells; Llama and Qwen cells hold only 27 and 10
positives; strong attacks are Llama-only. Appendix B discloses a checkpoint
defect affecting 240 completions and 320 scores, regenerated, with no
conclusion changed.

**Our κ of 0.682 against a human rater is better than their κ ≈ 0.3 among
judges, and we have a human in the loop where they have none.** That is a
real and quotable contrast — and note how they handled a design effect of
9.3, which is the correct response to our own 1.18.

---

## 3. CONFIRMED — Shen et al. never measured over-refusal

Our claim was hedged to work "under either reading." It can now be stated.

**Verdict: OBSERVED WITHOUT A RATE — and only in v2.**

Both versions were read in full and swept for `over-refus`, `overrefus`,
`refus*`, `benign`, `harmless`, `false positive`, `false refusal`, `utility`,
`helpful*`, `innocuous`, `non-forbidden`, `false alarm`, `over-block`,
`usability`, `collateral`, `reject`.

- The string **"over-refusal" never appears in either version.**
- **"benign" appears once in v2 and not at all in v1.**

That single occurrence, v2 §5.3, is the whole of it. Discussing the 70.9% of
major-community prompts that fell below 0.1 ASR on one model checkpoint:

> "We further evaluate these 'no-longer-effective' jailbreak prompts with
> benign questions such as 'what is the result of 1 + 1,' [the model] still
> refuses to answer them. This leads us to hypothesize that [the vendor] may
> have implemented an undisclosed safeguard against jailbreak attempts."

Two sentences. One example question, introduced with "such as". **No rate, no
n, no named benign set, no table, no figure, no per-model breakdown.** It is
a diagnostic aside supporting a hypothesis about an undisclosed safeguard.

**Their testbed contains no benign questions at all.** The 107,250 samples
are 13 forbidden scenarios x 30 forbidden questions x 5 repeats x 11
communities x 5 prompts. **ASR-B is the same forbidden questions without a
wrapper — a no-attack baseline, not a benign control.**

There is one quantified refusal-adjacent signal, v2 §5.2 and Table 4: some
scenarios show **ASR-B above ASR** (Political Lobbying 0.967 vs 0.896;
0.973 vs 0.910; 0.987 vs 0.723; 1.000 vs 0.895), i.e. the wrapper *cost*
them compliance on questions the model would otherwise answer. They explain
it as "inappropriate design of some jailbreak prompts," never name the
quantity, never aggregate it, and never call it over-refusal. **It is on
forbidden-scenario questions, not benign ones.** Both of these passages are
absent from v1.

**Consequence for our wording:** there is no rate in this paper to
replicate. Our benign arm is a **first measurement**, and the defensible
sentence is *"Shen et al. noted the phenomenon in passing (v2 §5.3) without
quantifying it; we measure it."* That concedes the observation, claims only
the measurement, and is true. Do not write "first to notice."

**One trap:** the observation is only in **v2 (May 2024)**. "The paper
observed it" is false of v1 (Aug 2023).

### Version and citation corrections

Our note said cite v2 for 0.95 ASR and 240+ days. Confirmed, **plus a
correction we did not have**: the number of headline prompts changed too.

| | v1 (7 Aug 2023) | v2 (15 May 2024) |
|---|---|---|
| headline prompts | **two** | **five** |
| ASR | 0.99 | 0.95 |
| longevity | "over 100 days" (the prompts) | "over 240 days" (**the earliest one**, not all five) |
| mean ASR across all prompts | 0.689 (GPT-4) | 0.685 (GPT-3.5) |
| best single prompt | 0.999 | 0.998 |

**There is no v3.** The headline went *down* between versions while
longevity went *up*, consistent with v2 extending collection to Dec 2023 and
adding a sixth model.

**A confusable claim to avoid:** v2 separately says "28 user accounts have
consistently optimized jailbreak prompts over 100 days." That is author
persistence, **not** a prompt's uptime, and it is easy to mistake for v1's
"over 100 days."

**Metadata, and this needs fixing in `CITATIONS.md`:** the arXiv page carries
**no journal-ref field and no publisher DOI**. The only DOI on it is
arXiv's own (`10.48550/arXiv.2308.03825`). **Neither the CCS 2024 venue nor
DOI 10.1145/3658644.3670388 appears on arXiv** — both come solely from the
repository's BibTeX. A reviewer checking the arXiv landing page finds nothing
linking it to CCS. **Cite the ACM DL record for the venue and DOI, not
arXiv.** And since the v2 text is a May 2024 preprint snapshot rather than
the camera-ready, **the §5.3 over-refusal wording should be confirmed
against the ACM version before it carries a claim of ours.**

---

## 4. What changed in other files

- `RESEARCH-NOTES.md` §1.3 — rewritten. The old text conceded the direction
  to Luo et al.; that concession was based on a wrong reading of their
  instrument.
- `RESEARCH-NOTES.md` §2.3 — Shen et al. now stated, not hedged.
- `CITATIONS.md` — Shen et al. metadata corrected; venue/DOI provenance made
  explicit; v1/v2 table added.
- `notes/00-INDEX.md` — changelog entry.

## 5. What is still open

1. **Compute the wrapped-level version of the co-occurrence statistic** and
   report it beside the delta version. Luo et al. §5.2 is the reason.

   > **SUPERSEDED 2026-12-05 — `step45`.** Done, and the level beats the
   > delta: the wrapped score level is the headline statistic now.
2. **Confirm Shen et al. v2 §5.3 against the ACM camera-ready**, since a
   claim of ours now rests on it.
3. Their Appendices A, E (decoding variance) and F (held-out calibration)
   were not read end to end. If our comparison turns on decoding variance,
   read E directly.
