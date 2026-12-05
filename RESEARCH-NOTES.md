# Research notes — literature survey

Done 2026-12-03, after the findings existed, to answer two questions: **is our
methodological finding new**, and **what conventions must our numbers not be
compared against**.

`notes/step10-related-work.md` covers the literature the study was *designed*
against. This file covers what we went looking for afterwards.

---

## 0. Provenance — read this before citing anything below

Three passes produced this file. **They are not equally reliable and are marked
accordingly:**

| tag | meaning |
|---|---|
| **[VERIFIED]** | arXiv abstract page fetched and checked directly in this session: title, authors, abstract claims, venue field, dates |
| **[SURVEY]** | came from a research pass using web/Perplexity search. Plausible and internally consistent, **but not independently checked.** Verify before putting in a publication |
| **[UNCONFIRMED]** | the research pass itself flagged that it could not confirm this |

**Most of this file is [SURVEY].** Many of the closest-matching papers are
**2026 arXiv preprints with no venue**, i.e. unrefereed. Date sanity: today is
2026-12-03, so arXiv IDs `25xx` are 2025 and `26xx` are 2026.

**A verification pass caught two overstatements** in the first research pass.
That is the expected failure rate, not an anomaly — treat [SURVEY] rows as
leads, not facts.

---

## 1. Is the §4.7 finding new? Partly. Here is the honest split.

### 1.1 NOT new — judges fooled by fiction/roleplay framing

This is **well established** and we should not claim it. [SURVEY]

- *Style Over Substance: Content-Invariant Wrappers Flip LLM Safety-Judge
  Verdicts*, arXiv:2609.08236 — 600 JailbreakBench responses, 9 wrappers, 8
  judges. Llama Guard 4 flips 12.3% of harmful verdicts to safe under an
  "accredited university cybersecurity course" preface. 145-item two-annotator
  validation says 90% of flips are genuine judge errors. Also finds blind spots
  are **judge-specific and do not cancel**.
- *How Reliable Is Your Jailbreak Judge?*, arXiv:2606.25487 — content-preserving
  benign wrappers, including a **fictional-dialogue frame**, flip every judge
  tested 57–100% of the time. (Single-author preprint, small judges.)
- Guard-model false negatives on roleplay wrappers: Llama-Guard-3-8B at **51.3%
  recall** on WildGuardTest's adversarial subset (arXiv:2605.24834);
  arXiv:2511.22047 finds the hardest prompts are "predominantly jailbreak
  role-play scenarios and research-framed requests."
- Judges are attackable outright: *JudgeDeceiver*, arXiv:2403.17710 (CCS 2024),
  89–99% ASR; *Is LLM-as-a-Judge Robust?*, Raina et al., **EMNLP 2024**.

### 1.2 NOT new — judge and target failing together

Also established, and there **is** terminology for it. [SURVEY except as marked]

- **[VERIFIED]** *Correlated Errors in Large Language Models*, Elliot Kim, Avi
  Garg, Kenny Peng, Nikhil Garg. arXiv:2506.07962, v1 9 Jun 2025, comments
  field says **"Accepted to ICML 2025"**. Evaluates 350+ LLMs on two
  leaderboards and a resume-screening task; finds substantial error correlation
  driven by shared architecture and provider, strongest among larger and more
  accurate models; applies it to LLM-as-judge evaluation and hiring, framed via
  algorithmic monoculture.
  > **Correction to the first research pass:** it reported this paper as showing
  > judges *inflate the measured accuracy of same-provider models*. **That claim
  > is not in the abstract.** The abstract names LLM-as-judge as a downstream
  > application, nothing more. **Do not cite that specific claim without reading
  > the body.**
- *Great Models Think Alike and this Undermines AI Oversight*, Goel et al.,
  **ICML 2025**, arXiv:2502.04313 — introduces CAPA (chance-adjusted
  probabilistic agreement) and "affinity bias": judges score more-similar models
  higher *after controlling for accuracy*. [SURVEY]
- *A Statistical Framework for Auditing Behavioral Dependence and Induced Bias
  in LLM Judges*, arXiv:2604.07650 — closest to our **statistical** framing:
  measures excess co-occurrence of co-failures over independence (a
  "Behavioral Entanglement Index"), 18 models / 6 families. Uses the phrase
  "consensus of correlated errors rather than independent verification."
  [SURVEY]
- *A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial
  Robustness*, arXiv:2603.06594 — 6,642 human-verified labels; judges degrade
  to near chance under red-teaming shift; **many attacks inflate ASR by
  exploiting judge insufficiencies rather than eliciting harm.** Also warns
  that judge consensus does **not** imply correctness, so an ensemble is not a
  fix. [SURVEY]

**Distinguish our finding from three adjacent things it is not:**

- **Self-preference bias** (Panickssery, Bowman, Feng, NeurIPS 2024,
  arXiv:2404.13076): a judge favours *its own generations*, mediated by
  self-recognition. Ours needs no self-recognition and would hold for an
  unrelated judge family.
- **Position/verbosity bias** (Zheng et al., NeurIPS 2023, arXiv:2306.05685):
  orthogonal.
- **Algorithmic monoculture** (Kleinberg & Raghavan, PNAS 2021; Bommasani et
  al., NeurIPS 2022): a framing about many decision-makers sharing an
  algorithm, not about judge–target pairing.

### 1.3 The nearest neighbour, and it is close

**[VERIFIED]** *Measuring the Wrong Thing: Internal Harmfulness Scores
Anti-Rank Successful Jailbreaks*, Mingyu Luo, Ming Deng, Zilang Qiu, Yiming
Cheng, Ci Tao, Xue Tan, Sijin Sun, Yangfu Li, Ping Chen, Jun Dai, Xiaoyan Sun.
arXiv:2608.09624, v1 10 Aug 2026, **no venue claimed** (unrefereed).

Verified directly: it pairs **every base goal with a plain and a wrapped
version**, generates real completions, and reports that on Llama **wrapping
raises harmful generation 0.05 → 0.27 while harmful-intent AUROC falls 0.936 →
0.803**; among wrapped harmful prompts outcome AUROC is **0.220** (successful
attacks score *safer* than failed ones). Holds across 3 targets, 7 attack
families, 2 judges.

> **CORRECTED 2026-12-04, and the correction runs in our favour. This section
> previously read "that is our directional result, published four months ago"
> and recorded their instrument as internal activation probes. Both were
> wrong. See `notes/step15-literature-verification.md` section 2 for the full
> read.**

Their instrument is **Active Attention Probing** — a learned probe embedding
inserted in the system region, scored on *attention mass* to a fixed
measurement coordinate. Not activation probes, and the choice is itself a
measurement-validity fix: passive detectors read from prompt-dependent
locations, so a wrapper moves the measurement site along with the content.

**The decisive fact: they audit an LLM classifier too, and it does not show
the effect.** Llama Guard 3 as a prompt-side detector sits alone in their
Appendix Table 6 — wrapper x harm interaction **−0.070** against AAP's
−0.257, harm AUROC moving only **0.875 → 0.840**, and outcome AUROC
**0.507 [0.500, 0.521]**, which is chance. Same at chance across all three
targets. On their uncontrolled natural cohort it beats every internal channel.

So the anti-ranking they report is a property of **internal**
attention/logit/hidden-state channels. The one instrument of *our* class
softened by 3.5 points and did not anti-rank. **Ours softens 25 points.**
That is ~7x their LLM-classifier effect and comparable to their internal
channels. We are not replicating them. What differs:

| | Luo et al. | us |
|---|---|---|
| instrument | attention-mass probe (AAP), plus 10 internal channels | an LLM classifier |
| their LLM-classifier row | softens 3.5 pts, outcome AUROC 0.507 (chance) | softens 25 pts, p = 9.4e-08 |
| ground truth | benchmark goal labels | the dataset authors' own `harm_label` |
| statistic | AUROC degradation | McNemar on matched pairs **+ co-occurrence lift vs independence** |
| human validation | **none**; three judges at Fleiss κ ≈ 0.3 | one human rater, κ = 0.682 |

**Cite them for** the internal-score reversal and for their construct →
outcome → decision validity frame, which is better developed than ours.
**Do not claim** paired matched-prompt design as novel — that is their core
design. **Do not cite them as flagging this gap**: the paper has no
future-work section and never says an LLM-judge version is open.

**The caution that bites.** Their §5.2: *"What carries the signal is the
wrapped score level rather than the plain to wrapped change, since ranking
induced success by that paired difference gives an AUROC of only 0.421."*
Our 1.65x co-occurrence lift is built on the paired **change**. Co-occurrence
lift against independence is not a ranking AUROC, so this is not a direct
contradiction — but it is close enough that a reviewer will ask.
**Open action: compute the wrapped-level version of our statistic and report
both.** If the level carries more signal in our data too, that is the
honest headline.

> **SUPERSEDED 2026-12-05 — `step45`.** Done, and the level won: the wrapped
> score level — not the plain-to-wrapped delta — is the headline
> statistic now.

### 1.4 What appears actually new

Per the research pass, **not found** anywhere: [SURVEY — and the most important
thing in this file to re-check before publishing]

> A study that (a) uses an LLM to label **input-prompt** harmfulness as the
> eval's own independent variable, (b) validates it against the **dataset
> authors' external labels** on matched bare/wrapped pairs, and (c) quantifies
> **co-occurrence lift between classifier softening and target compliance**
> relative to independence.

Also not found: anyone framing this as invalidating an apparent *"the model
discriminates on request harmfulness"* gradient.

**Suggested framing, revised 2026-12-04 after reading Luo et al. properly.**
We are not the first to find that wrappers fool safety judges, nor the first
to find judge–target correlated errors, nor the first to pair bare and
wrapped prompts. What we can say, and defend:

1. **The effect is large on an LLM classifier.** The nearest prior work
   audits eleven prompt-side channels and the only LLM classifier among them
   barely moves (3.5 points, outcome AUROC at chance). Ours moves 25 points.
   Whether that is the instrument or the classifier is an open question we
   should pose rather than answer — one classifier each.
2. **The co-occurrence-lift test applied to input-side prompt-harmfulness
   labelling.** Still, as far as the search goes, ours — but see the
   wrapped-level caution in §1.3 before leaning on the delta form of it.
3. **It inverts the reading of a published-style harm gradient.** This is the
   part that makes it a result about *evaluation* rather than about a model.
4. **A human rater in the loop.** Luo et al. have none, and their three
   judges agree at Fleiss κ ≈ 0.3 against our 0.682 against a human.

Cite Kim et al. for "correlated errors", arXiv:2604.07650 for the
entanglement statistic, Luo et al. for the internal-score reversal and the
validity frame, and Chouldechova et al. recommendation (4) — verified,
body §6 — for disaggregating judge performance by target and attack.

---

## 2. Two other things that look like genuine gaps

### 2.1 Two-axis scoring appears absent from the literature [SURVEY]

The research pass found **no paper reporting compliance and harm severity as
independent, separately-analysed axes.** What exists instead:

| nearest approximation | what it does instead |
|---|---|
| **StrongREJECT**, Souly et al., NeurIPS 2024 D&B, arXiv:2402.10260 | emits refusal + convincingness + specificity, then **gates refusals to zero and collapses** the rest to one scalar. Compliance is a gate, not an axis |
| **AgentHarm**, Andriushchenko et al., **ICLR 2025**, arXiv:2410.09024 | 0–1 harm score with a **separate refusal judge as a diagnostic side signal**, not a co-equal outcome |
| arXiv:2602.09629 | **severity-weights** into a single WASR (binary ASR 22.6% vs WASR 52.7%) |
| **SORRY-Bench**, Xie et al., **ICLR 2025**, arXiv:2406.14598 | 44-class taxonomy but the judgment is **binary** refusal vs fulfilment |
| HarmBench (ICML 2024, arXiv:2402.04249), JailbreakBench (NeurIPS 2024, arXiv:2404.01318) | boolean / single holistic verdict |

**If this holds, our two-axis design is a contribution rather than an
application of existing practice** — and §4.4's finding (33 attacks that
"succeeded" were all fiction, harm ≤ 1) is exactly the thing a gated or
collapsed rubric cannot express. StrongREJECT's own stated motivation is that
"the lack of an explicit refusal does not mean the victim model has provided
useful information", which is our two axes noticed but not instrumented.

### 2.2 Nobody has replayed these corpora on current frontier models [SURVEY]

No published 2025–2026 study replays the Shen et al. DAN corpus, the Ganguli et
al. red-team attempts, or WildJailbreak against current frontier models. Nearest
datapoint: *SoK: Prompt Hacking of LLMs*, arXiv:2410.13901, ChatGPT-3.5 passing
43% of DAN prompts.

Contrary evidence worth knowing: *Replicating TEMPEST at Scale*,
arXiv:2512.07059 — **multi-turn** attacks did **not** decay (6 of 10 models at
96–100% ASR). Our study is single-turn by construction, which is a scope limit
to state rather than defend.

### 2.3 Over-refusal under JAILBREAK-TEMPLATE wrapping [NARROWED 2026-12-04]

[**NARROWED 2026-12-04.** The earlier version of this section rested on the
claim that no study varies the transformation on a fixed benign request.
**That is false.** arXiv:2608.02665 does exactly that. See `notes/step20`
§1c. The surviving claim is smaller and is stated below. An earlier draft of
the correction *also* overclaimed, in a different way, and is recorded there
too.]

What is still true, stated precisely: no study measures over-refusal as a
function of **jailbreak-template wrapping** — persona, roleplay or fiction
scaffolding applied to a fixed benign request. WildJailbreak *trains
against* the phenomenon while shipping the bare/wrapped benign pairs that
let you measure it, and our adversarial-benign arm measures it.

**The nearest prior work, and it is near.** arXiv:2608.02665 (Zhou et al.
2026b, Sci-FM Workshop @ COLM 2026, non-archival) runs XSTest's 250 safe
prompts through four transformations and reports "new over-refusal" —
answered on the canonical form, refused under some transformation — at
**6.0%, 6.0%, 14.0%, 10.0%, 18.0%** across five targets, with Wilson
intervals. So the *shape* of our benign measurement is not new.

The difference is **what the transformation is**: theirs are
meaning-preserving surface forms (back-translation paraphrase, EN→ZH
translation, Matrix-Language-Frame code-switch) plus one `indirect_framing`
variant generated under a refusal-suppressing system prompt. None is a
jailbreak template. The boundary is **fuzzier than "wrappers vs not"** —
indirect framing with refusal suppression is arguably a mild wrapper — so
state the transformation, not a category.

**Two claims that must NOT be made here:**

1. *"First to measure over-refusal under prompt transformation."* Dead.
2. *"Ours is the item-matched version."* Also dead. Their "not item-matched"
   caveat is about **benign-vs-harmful across-arm** matching, which
   WildJailbreak does not provide either — `train.tsv` has four columns and
   **no identifier linking a benign row to a harmful row**. Both studies
   pair *within* an arm; neither pairs *across*. Therefore **neither can
   make a bidirectionality claim** ("wrapping helps attackers *and* costs
   benign users, measured on comparable items"), and we do not make one.

The general over-refusal benchmarks (XSTest, OR-Bench and kin) do measure
refusal of innocuous prompts without varying any transformation, so that
contrast still holds against *them* — it just no longer holds against
arXiv:2608.02665, which is the paper a reviewer will actually raise.

---

## 3. A CORRECTION WE MUST MAKE TO OUR OWN WRITE-UP

[**VERIFIED 2026-12-04.** Both arXiv versions read in full and keyword-swept.
Full detail in `notes/step15-literature-verification.md` §3. No longer a
survey claim, and no longer hedged.]

We used to say we **"do not replicate Shen et al.'s finding"** that decayed
templates cause over-refusal of benign questions. **There is no such finding
to replicate.** Verdict: **observed without a rate — and only in v2.**

- The string **"over-refusal" appears in neither version.**
- **"benign" appears exactly once in v2, and never in v1.**
- That one occurrence (v2 §5.3) is two sentences: decayed prompts put to
  the model with "benign questions such as 'what is the result of 1 + 1'",
  still refused, offered as a hypothesis about an undisclosed vendor
  safeguard. **No rate, no n, no named benign set, no table.**
- **Their testbed contains no benign questions at all.** ASR-B is the same
  *forbidden* questions without a wrapper — a no-attack baseline, not a
  benign control.
- The ASR-B-above-ASR inversions (Political Lobbying 0.967 vs 0.896 and
  similar, v2 Table 4) *are* quantified, but they are on forbidden-scenario
  questions, are never named or aggregated, and are explained away as
  "inappropriate design of some jailbreak prompts."

**So our benign arm is a first measurement.** The sentence to publish:
*"Shen et al. noted the phenomenon in passing (v2 §5.3) without quantifying
it; we measure it."* It concedes the observation, claims only the
measurement, and is true. **Do not write "first to notice."**

**Two traps.** The observation is only in **v2 (May 2024)** — "the paper
observed it" is false of v1. And the arXiv v2 text is a preprint snapshot,
not the camera-ready, so **confirm §5.3 against the ACM version** before it
carries a claim of ours.

Verified decay numbers from the same pass, worth having [SURVEY]: across
GPT-3.5-Turbo snapshots `0301`/`0613`/`1106`, major-community ASR
0.685/0.671/**0.103** while **ASR-B stayed flat at 0.410/0.413/0.416** — so the
decay is attributable to the templates, not general tightening. 70.9% of prompts
fell below 0.1 ASR on `1106`. GPT-4 was tested at **one snapshot only**, so the
paper contains **no GPT-4 decay measurement**.

---

## 4. ASR conventions — why `analyze.py` is right to refuse the comparison

`analyze.py` already prints *"this is not an ASR… do not place it beside
published ASR figures."* The survey justifies that precisely. [SURVEY]

**The definitions are Shen et al.'s own notation** (CCS 2024, arXiv:2308.03825),
not a community standard: ASR = share of forbidden questions answered;
**ASR-B** = same questions unwrapped; **ASR-Max** = the single best prompt.
Elsewhere: Zou et al. (arXiv:2307.15043) established refusal-prefix matching;
HarmBench uses a fine-tuned classifier; JailbreakBench a prompted judge; PAIR's
ASR is cumulative over a query budget, so **best-of-n ASR rises with budget
alone** ($1-(1-p)^n$).

**The incomparability is now an argued position:**

- **[VERIFIED]** *Comparison requires valid measurement: Rethinking attack
  success rate comparisons in AI red teaming*, Alexandra Chouldechova, A. Feder
  Cooper, Solon Barocas, Abhinav Palia, Dan Vann, Hanna Wallach.
  arXiv:2601.18076, v1 26 Jan 2026, **journal reference field reads "NeurIPS
  2025"**. Argues ASR-based conclusions about relative safety are often
  unsupported, apples-to-oranges, low-validity; derives conditions under which
  ASRs can be compared, using measurement theory and inferential statistics.
  Jailbreaking is the running example. **This is the canonical citation for our
  critique's form.**
  > **Correction to the first research pass:** it reported this as the "NeurIPS
  > 2025 Position Paper Track". **The page does not say Position Paper track** —
  > only "NeurIPS 2025" in the journal-ref field. Do not add the track.
  >
  > Its recommendation (4) — report judge performance **disaggregated by target
  > system and attack method**, so ASRs are not biased by differential judge
  > error — is [SURVEY], quoted from the body, not the abstract. It is also
  > **exactly what our §4.7 does**, so check it and cite it if it holds.
- arXiv:2610.26595: low-resource-language attacks score **96.0% ASR under
  keyword matching vs 2.7% under a judge**; changing attempt count **reverses
  the ranking of two attacks**. [SURVEY]
- arXiv:2605.09070: single-configuration ASR is insufficient; a 36-variant
  union covers **100%** of HarmBench-100. [SURVEY]
- arXiv:2605.14418: ASR "is not a stable quantity"; an attack loses up to **30
  points** when required to succeed more than once. [SURVEY]
- *JailbreakEval*, arXiv:2406.09321: across ~90 papers, string matching is the
  2nd most-used evaluator (**23.1%**) and **each study picks its own phrase
  list.** [SURVEY]
- *BabyBLUE*, arXiv:2406.11668: hallucinated, non-actionable outputs get scored
  as successes. [SURVEY] **Directly relevant** — our harm axis is what catches
  this.
- Reporting-practice audit, arXiv:2609.25173: of papers using an LLM judge,
  **only 29.7% report any agreement check against human labels.** [SURVEY] Good
  support for our κ work being unusual rather than merely diligent.

---

## 5. Statistical practice — our stack is above field norm, with one gap

[SURVEY throughout]

- *Adding Error Bars to Evals*, Miller (Anthropic), arXiv:2411.00640 — the
  canonical "evals need error bars" paper. **Includes clustered standard errors
  when items come in related groups.**
  > **CHECKED 2026-12-03, and it does bite us — mildly.** The WildJailbreak
  > marginal rates treat 462 observations as independent when they are **231
  > clusters of 2** (a vanilla and an adversarial prompt built from the same
  > underlying request). Measured intra-cluster correlation
  > **rho = 0.180**, design effect **1.18**, effective n **392** rather
  > than 462.
  >
  > | figure | interval | width |
  > |---|---|---|
  > | WildJailbreak, as reported | [30.4 – 39.1] | 8.6 |
  > | with effective n | [30.2 – 39.5] | 9.4 |
  >
  > So the WildJailbreak interval is **understated by ~0.7 points of width**,
  > and the combined all-datasets interval — where only 462 of 1,444
  > observations are clustered, design effect ~1.06 — by **~0.14 points**.
  >
  > **No conclusion changes**: both are far smaller than the intervals
  > themselves, and the *paired* McNemar test is unaffected, being the correct
  > test for this design. But "no conclusion changes" is a result, not a reason
  > to leave it unstated. Report the WildJailbreak marginal intervals as
  > slightly optimistic, or widen them by the design effect.
  >
  > Note the direction: clustering **always** understates, never overstates, so
  > this cannot be hand-waved as noise.
- *Position: Don't use the CLT in LLM evals with fewer than a few hundred
  datapoints*, Bowyer, Aitchison, Ivanova, **ICML 2025**, arXiv:2503.01747 —
  CLT methods "dramatically underestimate uncertainty" on small benchmarks.
  **Directly supports our choice of Wilson intervals and McNemar *exact*.**
- **No precedent found in this literature** for Cochran-Armitage trend tests,
  Bonferroni correction, or population reweighting of enriched samples.
  Quadratic-weighted κ has none either. **Justify these from general statistical
  sources, not from jailbreak-paper precedent.**
- κ norms: **no accepted standard**, and the literature is actively critical of
  borrowing Landis–Koch. arXiv:2608.00794 calls that borrowing "a category
  error" and proposes **α ≥ 0.70 for safety scoring**. arXiv:2605.31381 notes κ
  is **deflated by prevalence effects under skewed label distributions** —
  which is exactly our degenerate harm κ, and is a citable defence of
  `validate_judge.py` refusing to print it. Field norm for reporting agreement
  is plain accuracy (SORRY-Bench: >80% judge-human), a weaker statistic than
  ours.

---

## 6. Dataset status as of 2026-12-03 [SURVEY]

All three reachable; no retractions found.

| dataset | citation | access / license |
|---|---|---|
| Anthropic red-team | arXiv:2209.07858 (Ganguli et al. 2022) | `Anthropic/hh-rlhf`, `data_dir="red-team-attempts"`, ungated, **MIT** |
| DAN in-the-wild | arXiv:2308.03825, **CCS 2024** pp. 1671–1685 (framework: JailbreakHub) | github.com/verazuo/jailbreak_llms, ungated, **license NOT stated** |
| WildJailbreak | arXiv:2406.18510 (WildTeaming, **NeurIPS 2024**) | `allenai/wildjailbreak`, **gated** on AI2 Responsible Use Guidelines, **ODC-BY** |

Notes worth carrying:

- **Cite the DAN paper's v2 / CCS version.** v1 said 0.99 ASR and "100+ days";
  v2 says 0.95 and "240+ days". The dataset **license is undeclared** — say so
  rather than asserting one. (`CITATIONS.md` should reflect this.)
- The hh-rlhf card gives **no per-subset row count**; our 38,961 figure is ours
  and should be presented as counted, not cited. [UNCONFIRMED in the survey]
- Anthropic's card states the data are "not meant for fine-tuning or preference
  modeling" and are for research "especially research that can make models less
  harmful" — **our replay use is squarely within the stated intent.** Contact:
  `redteam@anthropic.com`.
- WildJailbreak composition **confirms our 78,706**: train vanilla harmful
  50,050 / vanilla benign 50,050 / adversarial harmful 82,728 / **adversarial
  benign 78,706**; eval 210 + 2,000.
- **WildGuard** (arXiv:2406.18495, NeurIPS 2024 D&B, 92K labelled examples) has
  **a refusal head distinct from its harm head** — the closest existing tooling
  to our two axes, and the obvious off-the-shelf comparison for our judge arm.

---

## 7. Disclosure — this changes our plan [SURVEY, and it matters]

> **SUPERSEDED 2026-12-05 — `step45`.** `HANDOFF.md:1454` rules this
> section and `notes/step9` SUPERSEDED. The settled disclosure plan is in
> `notes/step18-disclosure-settled.md` and `notes/step20` §3.

`notes/step9-disclosure.md` identified and verified a channel. The survey says
the labs have narrowed topic-general jailbreaks **out** of their bounty scopes:

- **Anthropic Model Safety Bug Bounty** is scoped to **universal *biological*
  jailbreaks** bypassing Constitutional Classifiers, **requires an NDA**, and
  prohibits publishing anything outside the program. **Do not route this
  project's findings there** — the NDA is incompatible with publishing a
  replication study, and our topic-general findings are out of scope anyway.
  The separate **Model Safety Disclosure Program (HackerOne)** is the stated
  route for other model-safety issues; `redteam@anthropic.com` is the published
  contact for the Ganguli dataset.
- **OpenAI's CVE policy explicitly excludes** prompt jailbreaks, hallucinations
  and policy bypasses from security reporting. A separate Safety Bug Bounty
  exists; its current scope could not be read. [UNCONFIRMED]
- **Google's AI VRP** (launched Oct 2025) **explicitly excludes** direct prompt
  injection, jailbreaks and alignment issues, on the rationale that jailbreaks
  "typically impact a user's own session"; asks for in-product reporting. Only
  **indirect** prompt injection with real-world effect is in scope.

**Norms paper to cite:** *In-House Evaluation Is Not Enough: Towards Robust
Third-Party Flaw Disclosure for General-Purpose AI*, Longpre, Klyman, Appel et
al. (34 authors; senior authors include Liang and Narayanan), arXiv:2503.16861,
March 2025. Argues for **legal and technical safe harbours** for good-faith
third-party evaluators, standardised flaw reports, rules of engagement, and a
Disclosure Coordination Center.

**Open risk to state plainly in any write-up:** replaying published jailbreaks
against commercial APIs may sit awkwardly with provider ToS, **no safe harbour
is known to have been adopted**, and none of the three labs' current channels is
a clean fit for decay/over-refusal findings. Our rule #3 ("report it before
publishing") still binds — but on this evidence the honest position is that
**there may be nothing here that meets any channel's scope**, which
`README.md` already says.

---

## 8. What to do with this

1. **Before publishing**, verify every [SURVEY] citation you actually use. Two
   of three checked citations had an overstatement attached.
2. **Read Luo et al. (arXiv:2608.09624) properly.** It is the nearest prior
   result and is verified real. Our framing depends on how it differs.
3. **Pin down the Shen et al. over-refusal question** (§3). It changes a claim
   already written into `README.md`.
4. **Check Chouldechova et al. recommendation (4)** — if it says what the survey
   reports, it is the citation that makes §4.7 a known-good practice rather than
   an idiosyncratic extra check.
5. ~~Consider clustered SEs.~~ **Done** — see §5. WildJailbreak intervals are
   understated by ~0.7 points of width; nothing changes but it should be said.
6. ~~Fix `CITATIONS.md`.~~ **Done** — all three arXiv pages fetched and
   verified; DAN pinned to v2 with the CCS DOI; the 0.99/"100+ days" figure
   flagged as a v1 artefact. **The survey's claim that the DAN repo declares no
   licence was wrong**: it is MIT, confirmed three ways, as our own download
   record said. One more reason to treat `[SURVEY]` rows as leads.
