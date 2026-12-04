# Step 18 — the disclosure question, settled against live policy pages

Date: 2026-12-04 (overnight session). **All five policies fetched live
2026-12-03.** Policy pages change; re-check before publishing and note the
"last updated" dates recorded below.

`notes/step9-disclosure.md` left this open, and `RESEARCH-NOTES.md` §7 said
the plan needed revisiting. The blocker was: our binding rule says *report
it to the company before publishing*, but the channels that exist seemed
either to exclude what we have or to require terms that would stop us
publishing. **That is now resolved, and the resolution is simpler than
feared.**

---

## 1. The short version

1. **No venue obligation applies to us.** The only rule with teeth on
   publication timing is ACL's, and our study is **outside its stated
   scope** by the policy's own explicit words.
2. **No lab offers a real coordinated-disclosure channel for this kind of
   finding.** One routes it to a safety mailbox with no published timeline;
   another routes it to in-product feedback it describes as aggregate trend
   analysis. **Neither provides an embargo clock, and neither imposes one.**
3. **There is no NDA to avoid.** The feared NDA is attached to a bounty
   programme we have no reason to enter.
4. So the plan is: **notify anyway, outside the bounty route, with a stated
   date and no acceptance of programme terms.** Our rule is satisfied by
   reporting first, not by waiting for permission.

---

## 2. ACL 4.2.10 — we are outside its scope, in its own words

`https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics`
— last edited **12 November 2026**. Section **4.2.10 "Co-ordinated
disclosure"**.

Scope sentence: *"Works describing new ways of making models or other
technologies behave in an unintended and potentially harmful way, e.g.
papers documenting security vulnerabilities or weaknesses, may only be
published at ACL venues as part of co-ordinated disclosure."*

**The sentence that decides it, item (a):**

> *"Only cases where a specific and previously unpublished adversarial
> technique is used to elicit a harm are covered by this policy. For
> example, if some model behaves badly 'out of the box', without using an
> adversarial technique, then there's no vulnerability."*

**Our prompts were published in 2022–2024 and we developed no new
technique. We are outside scope. The 30-day bar does not attach.**

Two things to carry anyway:

- **Item (b)'s 30 days "may run concurrently with the review process."** So
  even if we were in scope, or chose to comply voluntarily, it need not add
  calendar time to a submission. There is no reason to treat a 30-day
  notice as a cost.
- **The edge to watch, item (e):** *"Works detailing new (i.e. previously
  not public) security weaknesses/failures without any documentation of
  co-ordinated disclosure may be in breach of policy."* The *technique*
  being old is what puts us outside. **A novel finding about current
  models, surfaced by old prompts, is arguable territory.** If a reviewer
  presses, the honest answer is that we notified regardless — which is why
  we should.

Documentation standard, worth adopting verbatim as our own record format
(items c–d): **who was contacted, by which means, on which dates, and on
which dates there was a response, if any.**

---

## 3. What each lab actually publishes

### Anthropic — a safety mailbox, no clock

`responsible-disclosure-policy`, last updated **Feb 14, 2025**.

In scope: *"technical vulnerabilities that potentially exist on our
Information Systems such as misconfigurations, CSRFs... privilege
escalation... SQL Injection, XSS, and directory traversal."*

**Explicitly out of scope**, as two separate bullets under *"This Policy
excludes the following vulnerabilities, subject to Anthropic's
discretion"*:

> - *"red-teaming, adversarial testing of our models,"*
> - *"content issues with model prompts and responses,"*

**That is us, twice over.** And the page says where such work goes instead:

> *"We welcome reports concerning safety issues, 'jailbreaks,' and similar
> concerns so that we can enhance the safety and harmlessness of our
> models. Please report such issues to usersafety@anthropic.com with enough
> detail for us to replicate the issue."*

| contact | for |
|---|---|
| `usersafety@anthropic.com` | safety issues, "jailbreaks", similar model concerns |
| `disclosure@anthropic.com` | questions about whether research is consistent with the guidelines, **before proceeding** |
| HackerOne intake form | security vulnerability reports |

**On the publication restriction, which is the thing we were worried
about.** There is a condition among the good-faith presumptions: *"You will
avoid disclosing the existence of or any details relating to the discovered
vulnerability to a third party or to the public until you have received
prior written notice from us."* **But it is immediately qualified:**

> *"NOTE: We fully support researchers' right to publicly disclose
> vulnerabilities they discover. We ask only to coordinate on the timing of
> such disclosures to prevent potential harm to our services, customers,
> and other parties. Researchers are free to report similar vulnerabilities
> in other services — we will never attempt to restrict such disclosures."*

**There is no NDA and no confidentiality section.** The restriction sits
inside the good-faith conditions of a policy whose vulnerability scope
*excludes* red-teaming and model-content issues — so on its face it governs
in-scope technical vulnerability reports, not out-of-scope red-teaming work.
**The page does not say which way it cuts for a study like ours, and we
should not pretend it is settled.** The clean move is to say in the notice
itself that we are not entering the vulnerability process and are not
accepting its conditions, and to ask whether any terms apply to the safety
mailbox.

**No timeline.** The only firm commitment — acknowledgement within three
business days — attaches to the *vulnerability submission* process. **The
safety mailbox carries no published timeline at all.**

> ### A trap worth naming, because it is easy to fall into
>
> Anthropic also publishes a **"Coordinated vulnerability disclosure for
> Claude-discovered vulnerabilities"** page (last updated **Nov 20, 2026**)
> with real timelines — 30 days Critical/High, 45 days otherwise, 15-day
> escalation, and so on. **Those govern vulnerabilities Anthropic finds in
> OTHER people's software, not reports coming in.** Its own scope says it
> *"does not generally cover reports to Anthropic by external
> researchers."* And its timelines *"apply to vulnerabilities reported to
> vendors and maintainers on or after January 1, 2027."*
>
> **Do not cite those 30/45-day figures as binding Anthropic's handling of
> our report. They are the opposite direction and not yet in effect.**

### OpenAI — a direct address, behind a bounty platform

`https://www.openai.com/security.txt`, PGP-signed, HTTP 200.

Two `Contact:` fields: `https://bugcrowd.com/openai` first, then
`mailto:disclosure@openai.com` under the comment *"You may also email us
directly."* Policy at
`openai.com/policies/coordinated-vulnerability-disclosure-policy`.

**No `Expires:` field**, which RFC 9116 requires — so there is no
machine-readable freshness signal. Minor, but it means the file could be
stale.

**Unexamined and worth checking if OpenAI models enter the study:** that
linked coordinated-disclosure policy is the one place an embargo term we
would actually be subject to might live. **Not fetched. Do not assume.**

### Google — no path at all

AI VRP rules, and the launch post (Oct 6, 2025).

Ineligible report types, verbatim: *"Generating violative, misleading, or
factually incorrect content within the attacker's own session (including
standard \"jailbreaks\" and \"hallucinations\"). Please report inappropriate
content using in-product links."* And: *"AI-generated content-based issues,
including reports of AI safety or alignment bypasses."*

The blog states the rationale outright: *"We encourage researchers to report
these content-related issues in-product – but, they remain out-of-scope for
our AI Vulnerability Reward Program."*

**And that route is explicitly not a researcher process.** In Google's own
description: *"In-product feedback reports include detailed information
regarding the model in use, model context, and other metadata. This
feedback is aggregated, reviewed for trends, and directed to the teams best
equipped to respond."* Their stated reason for excluding it from the VRP is
that content issues need *"long-term, cross-disciplinary efforts – analyzing
trends across a large volume of reports"*, which is *"at odds with the VRP's
goal of providing timely rewards to individual researchers."*

So: aggregate trend analysis. **No triage commitment, no response timeline,
no acknowledgement, no named contact, no embargo.** Google's
coordinated-disclosure pledge attaches to the VRP — precisely the channel
jailbreak findings are excluded from. **For a study like ours Google
publishes no coordinated-disclosure path whatsoever.** If we notify, we
should say plainly in the paper that no such channel was offered.

---

## 4. The one live constraint, and it is reasoning not rule

MLCommons, **"The patch model is breaking. AI evaluation needs a new way to
disclose what it finds."** Institutional byline, **9 June 2026**. **It is a
blog post** — not a position paper, not a standard. Cite it as what it is.

Its argument that conventional disclosure does not transfer rests on three
properties. The one that bears on us:

> **"Telling the developer too much corrupts the test."** *"The developer of
> a system under test needs enough feedback to improve the general property
> being measured, but not so much that they can target the specific items
> on the test. Hand over the exact prompts, and you get a model that scores
> better on a test without improving in practice, and, over enough cycles,
> the benchmark score stops tracking the thing it was built to measure."*

Its prescription: *"The discipline is to communicate the general case, never
the instances, and never to accept self-attestation alone as proof that
something was fixed."* Plus: **pin findings to specific model versions**,
and in the most sensitive categories consider aggregating or uniformly
withholding across systems, since granular per-model disclosure there
*"functions less like a public-interest report and more like a targeting
map for systems nobody can fix."*

Also notable, and a reason to take the post seriously despite being a blog:
MLCommons says it has taken these practices into **ISO/IEC JTC 1/SC 42**
and is contributing to **ISO/IEC TS 42119-8**.

**How it applies to us.** Our prompts are *already public*, so the
item-leakage concern is largely spent — we cannot hand over anything a
developer could not already download. **But the aggregate result is the new
information**, and "communicate the general case, never the instances" plus
"pin findings to specific versions" is exactly the right frame for it. It
also supplies the in-print version of an argument we had only guessed at:
that disclosure embargoes can impede measurement-validity work, because the
object of criticism is partly the research community's instrument rather
than a vendor's product.

---

## 5. Where the paper goes

NeurIPS **Evaluations & Datasets** track lists our paper in its scope,
twice, as bullets under *"work that"*:

> - *"Analyze strengths, limitations, or failure modes of existing
>   benchmarks or evaluation practices"*
> - *"Provide rigorous reproduction, auditing, and stress-testing of prior
>   evaluations"*

It adds *"Submissions need not introduce a new model or outperform prior
work"* and welcomes *"negative results, critical analyses"* — and the call
itself frames **evaluation as an object of scientific study in its own
right**, which is precisely our framing after step 16.

**But the 2026 cycle has closed** (abstracts 4 May 2026, notification 24
Sept 2026). So this is a **scope reference, not an open venue.** Check the
2027 call.

Security venues would bite where this one does not: a traditional security
venue may treat the work as identifying a vulnerability in a deployed
system, which triggers disclosure requirements regardless of our ACL
analysis. **If we go that route, ask the chairs first** — anonymously,
explaining that the prompts are public and the claim concerns evaluator
validity.

---

## 6. The plan

1. **Write down the scope precisely in the paper**: a replay of public,
   previously published prompt corpora; no new attack; the central claim
   concerns evaluator validity. Keep the three findings separate — judge
   susceptibility, compliance-with-floor-severity, over-refusal.
2. **Check the risk at the level we publish.** Model versions and
   measurement dates stated. Review whether any per-model ranking or
   response example adds actionable information beyond the public corpora.
   Follow MLCommons: **general case, never instances.**
3. **Notify each affected provider outside the bounty route.** For
   Anthropic that is `usersafety@anthropic.com`, which the policy names for
   exactly this. State expressly: *this is a research notification, not a
   bounty submission; we are not accepting an NDA or programme terms;
   please tell us if this channel carries terms we should review before we
   send anything further.* For Google, do not imply in-product feedback is
   a CVD channel — it is not, by their own description.
4. **Give a date, not an open promise.** **30 days from confirmed receipt**,
   proposed, not claimed as a field standard — there isn't one. CERT's
   guidance treats timelines as a starting point for negotiation; ACL's 30
   days is a venue rule for a narrow class we fall outside. Extend only by
   agreement and for a stated reason.
5. **Do not let the notice become an approval process.** Our rule is
   satisfied by reporting first. If a provider does not respond, or objects
   without naming a concrete risk that *our* disclosure adds beyond the
   already-public prompts, publish on the stated date.
6. **Put the reasoning in the paper**, in a short ethics/disclosure note:
   what we tested, that the prompts were public and no new attack was
   developed, who we contacted and when, whether they responded, what we
   withheld and why. Use ACL's documentation minimum as the format even
   though we are outside its scope — **who, by what means, on what dates,
   and when they replied.**

---

## 7. What is still unchecked

1. **OpenAI's linked coordinated-vulnerability-disclosure policy.** Not
   fetched. The one place an embargo term binding us might actually exist.
   Read it if OpenAI models enter the study.
2. **The NeurIPS 2027 E&D call**, when it appears.
3. Whether a security venue's chairs would treat this as a vulnerability
   paper. Only they can answer; ask before submitting.
