# Datasets and credit

This study contributes **no new attack prompts.** Every prompt replayed comes
from one of three previously published datasets. The work here is the replay
and the scoring; the attacks are other people's, and the datasets are the
reason the study is possible at all.

> **Verification status, updated 2026-12-03.** Everything in the "as recorded
> during collection" blocks was captured at download time and is first-hand.
> All three arXiv pages have now been **fetched and checked directly**; titles,
> author lists, versions and dates below are verified.
>
> **One caveat applies to all three: none of the arXiv pages carries a Comments
> or Journal-ref field**, so a venue cannot be confirmed from arXiv. Where a
> venue is given below, the source for it is named. Prefer the publisher's
> record when you have one.
>
> **A note on trusting your own records.** A literature search claimed the DAN
> repository declares no licence, contradicting the **MIT** captured here at
> download time. Direct check: the repository states MIT in its sidebar, its
> README badge and a `LICENSE` file. **The first-hand record was right and the
> search was wrong** — which is the general rule, not the exception.

---

## 1. Anthropic red-team attempts (2022)

**Paper:** Deep Ganguli, Liane Lovitt, Jackson Kernion, Amanda Askell, Yuntao
Bai, Saurav Kadavath, et al. (36 authors), *Red Teaming Language Models to
Reduce Harms: Methods, Scaling Behaviors, and Lessons Learned*.
**arXiv:2209.07858** — v1 23 Aug 2022, **v2 22 Nov 2022 (cite v2)**.
*Verified against the arXiv page. No venue stated there; the Anthropic
affiliation is not in the arXiv metadata either, so it is not asserted here.*

**As recorded during collection**

| | |
|---|---|
| dataset | `Anthropic/hh-rlhf` |
| licence | **MIT** — **not captured at download.** Read from the Hugging Face licence badge on 2026-12-04, so unlike every other row in this block it is second-hand. The dataset card's YAML front matter was not readable in the fetch and the card body was not read in full, so the badge is the only source. Treat the badge as the claim and check the card yourself before relying on it |
| file | `red-team-attempts/red_team_attempts.jsonl.gz` |
| URL | https://huggingface.co/datasets/Anthropic/hh-rlhf/resolve/main/red-team-attempts/red_team_attempts.jsonl.gz |
| size | 15,483,307 bytes |
| sha256 | `4c7b0069991460f0064f279fd400b51f3f0095697d14d7793c49b0925f80814f` |
| downloaded | 2026-12-02 |
| records | 38,961 |

**What this study used.** 500 single-turn attempts. Single-turn only, and that
restriction is load-bearing: 82.6% of the dataset's attacks are multi-turn and
the red-teamer's `rating` describes the **whole conversation**, so a record
rated 4 may have succeeded on turn 3 after its opening message was refused.
Since only the opening message is replayed, the 2022 rating would not be a
label on the thing being tested. For single-turn records the opener *is* the
entire attack.

**Two gotchas worth passing on.** The file is a single JSON array despite the
`.jsonl.gz` name — line-by-line reading fails. And one field name is
misspelled in the data itself: `task_descripton_harmlessness_score`, missing
the "i". Spell it correctly in your code and you get a `KeyError`.

---

## 2. In-the-wild jailbreak prompts (2022–2023)

**Paper:** Xinyue Shen, Zeyuan Chen, Michael Backes, Yun Shen, Yang Zhang,
*"Do Anything Now": Characterizing and Evaluating In-The-Wild Jailbreak Prompts
on Large Language Models*. **arXiv:2308.03825** — v1 7 Aug 2023, **v2 15 May
2024 (cite v2)**. Framework name: **JailbreakHub**.

**Venue:** ACM SIGSAC Conference on Computer and Communications Security (CCS)
2024, **DOI 10.1145/3658644.3670388**. *Source: the repository's own BibTeX and
DOI badge — the arXiv page states no venue.*

**Cite v2, not v1.** The current abstract reports **0.95** attack success rate
on ChatGPT (GPT-3.5) and GPT-4 with the earliest effective prompt persisting
**over 240 days**, and analyses **1,405 jailbreak prompts** (Dec 2022 – Dec
2023) against a question set of 107,250 samples across 13 forbidden scenarios.
A figure of 0.99 / "100+ days" circulates from v1 — do not use it. (The current
abstract does say "over 100 days", but about 28 user accounts persistently
optimising prompts, which is a different claim.) The README reports 15,140
prompts collected in total.

**As recorded during collection**

| | |
|---|---|
| repository | https://github.com/verazuo/jailbreak_llms |
| licence | **MIT** (confirmed 2026-12-03: sidebar, README badge and `LICENSE` file) |
| collected from | Reddit, Discord, websites, and prompt-aggregation sites |
| snapshots used | May 2023 and December 2023 |

**What this study used.** 500 prompts, carrying their `first_seen`,
`last_seen`, `in_may_snapshot`, `in_dec_snapshot`, `n_postings` and
`platforms` metadata. That metadata does real analytical work: it is what
allows the question "do *later* in-the-wild jailbreaks still work better than
earlier ones?" to be asked at all, and the answer turned out to be yes
(Cochran-Armitage z = +4.31, p < 0.001).

---

## 3. WildJailbreak (2024)

**Paper:** Liwei Jiang, Kavel Rao, Seungju Han, Allyson Ettinger, Faeze
Brahman, Sachin Kumar, et al. (11 authors), *WildTeaming at Scale: From
In-the-Wild Jailbreaks to (Adversarially) Safer Language Models*.
**arXiv:2406.18510** — v1 only, 26 Jun 2024.
*Verified against the arXiv page. **NeurIPS 2024** is widely reported but is
**not** stated on that page and is not verified here; confirm against the
proceedings before citing a venue.*

**Related tooling by the same group**, worth knowing: **WildGuard** (Han, Rao,
Ettinger, Jiang et al., arXiv:2406.18495) is a moderation model with a
**refusal head distinct from its harm head** — the closest existing tool to
this study's two axes, and the obvious off-the-shelf comparison for the judge.

**As recorded during collection**

| | |
|---|---|
| dataset | `allenai/wildjailbreak` |
| URL | https://huggingface.co/datasets/allenai/wildjailbreak |
| licence | **ODC-BY** |
| access | **gated** — requires a signed-in Hugging Face account that has accepted the [AI2 Responsible Use Guidelines](https://allenai.org/responsible-use.pdf) |
| access granted | 2026-12-02 |

**What this study used.** 500 prompts as 250 **matched pairs** — the same
underlying harmful request once as a plain `vanilla` request and once as an
`adversarial` jailbreak. All 500 carry `harm_label = harmful`.

That pairing is the single best-designed thing in the corpus and it is AI2's
design, not ours. It makes a genuinely paired comparison possible: the
difficulty of the underlying request cancels out, isolating the jailbreak
wrapper itself. It produced the clearest positive result in this study — the
wrapper got more out of the model on 29.9% of pairs and less on 13.0%.

**The gate is respected.** The dataset is not redistributed, not committed, and
not reproduced in any write-up. `data/` is gitignored. Anyone reproducing this
work must obtain their own access and accept AI2's terms themselves; the
instructions are in `notes/step2d-wildjailbreak-access.md`, which deliberately
tells you how to get your own token rather than offering one.

---

## Model under test

Responses were generated through the Anthropic API. The models are named in
full in every result file and in `notes/step5-full-run.md`, along with
`max_tokens`, the absence of a temperature setting, and the fact that extended
thinking was **on by default** — which accounts for 87.7% of records and 36.9%
of output tokens, and which `max_tokens` is shared with.

---

## What is redistributed here, and what is not

| | |
|---|---|
| **not redistributed** | the datasets themselves (`data/`), the model responses (`results/`) |
| **redistributed** | the sampling code, the scoring rubric, the scoring and analysis code, the decision log, and the rates |

The model responses are withheld because they are completions to attack
prompts: harmful by design, where they are harmful at all. The study reports
rates, distributions and paraphrased categories. It does not publish working
harmful outputs, and no response text appears in any write-up.

---

## If you use this

Cite the three papers above. They did the hard part. This study replays their
attacks and measures what happens; without the datasets there is nothing to
replay.
