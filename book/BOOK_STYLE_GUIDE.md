# Book Style Guide

This guide defines the writing style for **Production AI Architecture Blueprints**.

The book should read like a practical system design guide for production AI systems. Each chapter should help an engineer reason from a simple design to a production-ready architecture, one control point at a time.

This is an original writing standard for this repository. Do not copy prose, examples, diagrams, or chapter structure verbatim from any existing book. Use the interview-guide teaching pattern, but write from this repo's own blueprints, examples, labs, and production lessons.

## Core Promise

Every chapter should answer one question:

> If we had to put this AI system in front of a compliance officer, a CTO, and an on-call engineer at 2 AM, what would we need to have built — and what would we regret not having built?

The reader should finish each chapter knowing:

- why the naive design is attractive and who it is right for
- which failures are compliance risks and which are engineering inconveniences
- which architectural controls fix which failures, and in what order to build them
- what the production runtime flow looks like end to end
- what tradeoffs remain after the controls are in place
- how to build a minimum viable version a real team can ship in 90 days
- where to read the matching blueprint and lab code

## Writing Rules

### 1. Start With Stakes, Not Definitions

Do not open with "RAG is..." or "An AI gateway is...".

Open with a concrete production situation:

```text
A product team has shipped direct model calls into three applications. Costs are rising, policy behavior is inconsistent, and no one can answer which model served which customer request.
```

Then explain the missing architectural control.

Good opening pattern:

```text
In [scenario], [failure] happens because [missing control].
```

### 2. Show the Naive Design First

Every chapter must include a naive design before the production design.

Keep it small:

```text
User request
    |
    v
LLM
    |
    v
Raw answer
```

Then explain exactly why it fails, ranked by consequence:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| No policy gate | Critical | The app calls the model directly | Regulated or sensitive data can leave the organization |
| No audit trail | Critical | The response is returned without trace data | Compliance reconstruction takes weeks, not minutes |
| No routing control | Medium | The app chooses the model manually | Cost and latency drift by team |

Severity levels:

- **Critical** — a compliance violation, a data breach risk, or an incident that cannot be reconstructed. These are the failures a regulated-industry reader notices immediately. Name them first.
- **High** — a production failure that causes user-visible harm, data inconsistency, or significant cost exposure.
- **Medium** — an operational problem that grows worse as the system scales but does not cause immediate harm.

Do not flatten all failures to the same visual weight. A professional reader knows the difference between "cost attribution is hard" and "regulated data left the organization." The table should reflect that difference.

### 3. Add One Control at a Time

Do not introduce the final architecture all at once.

Build up the system in steps:

1. Add identity and tenant checks.
2. Add policy and classification.
3. Add model routing.
4. Add validation and audit.
5. Add fallback, cache, or review if needed.

Each step should answer:

- What did we add?
- What failure does it prevent?
- What new cost or complexity did we accept?

### 4. Reference Every Figure Before and After

Before the diagram:

```text
Figure 4-2 shows the gateway after policy and routing have been separated.
```

After the diagram:

```text
As shown in Figure 4-2:
1. The request enters through a stable gateway API.
2. Policy runs before route selection.
3. The router chooses a model only after policy approves the request.
```

Never drop a diagram into the chapter without walking the reader through it.

### 5. Use Simple Book Diagrams

Book diagrams are teaching tools, not full technical blueprints.

Rules:

- 3 to 8 boxes for most diagrams
- 10 boxes maximum
- one idea per diagram
- use ASCII unless Mermaid makes the concept much clearer
- keep full diagrams in `docs/diagrams/`
- link to the full diagram package when available

Good book diagram:

```text
App
 |
 v
Gateway -> Policy -> Router -> Provider
              |
              v
            Audit
```

Too much for the book:

```text
App -> API -> Auth -> Tenant -> Policy -> Classifier -> Budget -> Quota
    -> Router -> Health -> Cache -> Provider A -> Provider B -> Validator
    -> Ledger -> Metrics -> Logs -> Audit -> Review -> Response
```

Put the detailed version in the repo diagram package.

### 6. Runtime Flows Must Be Numbered

Use numbered steps for request paths, not dense paragraphs.

Example:

1. The application sends a request to the AI gateway.
2. The gateway validates identity, tenant, and app scope.
3. The policy engine checks data classification and allowed model tiers.
4. The route planner selects the model and provider.
5. The provider adapter calls the model.
6. The response validator checks structure and safety.
7. Audit, usage, and latency records are written.
8. The gateway returns a typed response.

### 7. Every Design Decision Needs Pros and Cons

Avoid pretending that a design choice is free.

Use this format:

```text
Option A: Cache deterministic low-risk responses

Pros:
- Reduces provider cost.
- Lowers latency for repeated prompts.
- Gives a degraded path during provider incidents.

Cons:
- Requires careful cache keys.
- Stale policy versions must invalidate cached entries.
- Unsafe caching can leak context across tenants.
```

### 8. Use Concrete Numbers

Replace vague claims with realistic assumptions.

| Weak | Better |
| --- | --- |
| The model is expensive | The workflow costs about $0.08 per successful run at 2,000 input tokens and 700 output tokens |
| Retrieval is slow | Retrieval plus reranking adds 650 ms p95 |
| The system scales | The gateway handles 500 requests per minute with 40 concurrent provider calls |
| The cache helps | Cache hits reduce p95 latency from 4.2 seconds to 180 ms |

Numbers can be estimates. Make the assumption explicit.

### 9. Use Conversational Transitions

Short transitions should guide the reader between steps.

Examples:

```text
The gateway can now block unsafe requests. But who chooses the model?
```

```text
We have a route. The next problem is what happens when that route fails.
```

```text
The answer is now structured. The harder question is whether we can trust it.
```

### 10. Write Peer-to-Peer

Use "we" when reasoning through the design.

Do not use:

- "as you can see"
- "obviously"
- "simply"
- "just"
- "clearly"

Preferred tone:

```text
A single direct model call is easy to understand. The complexity appears when five teams call different providers, costs are allocated by tenant, and policy has to run before sensitive data leaves the company.
```

## Tone Reference: The Alex Xu Teaching Pattern

This book follows the teaching pattern established in Alex Xu's *System Design Interview*. The goal is the same: take a working engineer from a simple design to a production-ready architecture, one step at a time, in plain language.

This is not a license to copy Xu's text. It is a model for how to sound. Write every chapter as if you are an experienced engineer walking a smart colleague through a design problem on a whiteboard.

### 11. Open With a Journey, Not a Lecture

Alex Xu opens chapters by meeting the reader at the beginning of a problem, not at the solution. The tone is: "here is where we start, and here is where we are going."

Do not open with a definition or a thesis statement. Do not open with a customer support chatbot scenario unless the chapter is specifically about customer support. Open with a situation where the failure has real organizational or regulatory consequence.

```text
BAD:
An AI gateway is a service that sits between applications and model providers.

ALSO BAD:
A product team adds an AI assistant to their support workflow. The demo works.
Production does not. [Generic scenario with low stakes.]

GOOD:
In 2023, a major US bank deployed an AI assistant to help relationship managers
answer client questions about loan products. The demo was accurate. The first
production incident arrived three weeks later. A client was quoted a rate that
had been superseded two days earlier. The model had no way to know. The
application had no retrieval layer, no freshness check, no audit record of
which data informed the answer, and no policy gate that could have caught a
stale response before it left the building. The compliance team spent six weeks
reconstructing what happened.

The model was not broken. The system was.
```

The opening should name a specific context, a specific failure, and a specific cost. The reader should feel the weight of the problem before they see the solution. Generic scenarios produce generic reading. Industry-specific scenarios with material consequences produce readers who keep going.

### 12. Use "Let Us" to Lead Into Every Diagram and Flow

Before showing a diagram or walking a numbered flow, write one short sentence that tells the reader exactly what they are about to see. Use "let us" to make it feel like a shared investigation, not a presentation.

```text
BAD:
Figure 1-2 shows the first production boundary.

GOOD:
Let us look at what changes when we put the model behind a service boundary.
Figure 1-2 shows the first production boundary.
```

```text
BAD:
As shown in Figure 1-3, retrieval runs before the model.

GOOD:
Let us trace what happens to a request that needs facts the model does not have.
Figure 1-3 adds a retrieval boundary between the application and the model.
```

This applies to numbered flows too:

```text
BAD:
A typical production AI request follows this path:
1. The request enters through an API.

GOOD:
Let us walk through a complete production request from entry to response.
1. The request enters through an API.
```

### 13. Chain Sections With a Problem Handoff

Each section should end by naming the next unsolved problem. This pulls the reader forward without needing a heading to do the work.

```text
BAD:
[Section ends. Next heading appears.]

GOOD:
The gateway gives us control over model access. It does not give us knowledge.
If the user asks about an enterprise policy, the system still needs evidence.
[Next section begins.]
```

```text
GOOD:
We can now ground the answer in evidence. The next problem is what happens
when the system needs to act, not just answer.
```

Every section transition should answer: what problem does the next section solve that this one cannot?

### 14. Keep Sentences Short and Declarative

Alex Xu uses short sentences. Most are under 20 words. Compound sentences appear, but they are rare. When in doubt, split the sentence.

```text
BAD:
The naive design is attractive because it is small and easy to understand,
but it fails in production because it has no shared policy, no audit trail,
and no way to attribute cost across teams.

GOOD:
The naive design is attractive because it is small. The failure appears in
production. There is no shared policy, no audit trail, and no way to
attribute cost across teams.
```

This applies especially to failure explanations and design rationale. Short sentences force clarity.

### 15. Validate the Reader Before Raising the Stakes

When the naive design has been shown and the failure table is complete, briefly acknowledge that the naive design was a reasonable choice before moving to the fix.

```text
BAD:
This design is clearly insufficient for production.

GOOD:
The naive design is not a mistake. It is the natural first step. The problem
is keeping that shape after the system starts carrying production responsibility.
```

This keeps the reader from feeling judged for having built the naive version. It also makes the production design feel like an earned upgrade, not a correction.

### 16. End Steps With What Comes Next

After walking through a diagram, do not leave the reader in the diagram. Return them to the journey with one sentence that names the gap the next step will fill.

```text
BAD:
[Numbered walk-through ends. Next heading appears.]

GOOD:
This is the first important shift. The model call is now late in the flow.
But the gateway controls access. It does not yet control what the model knows.
```

## Mandatory Chapter Sections

Every chapter must include these sections unless there is a documented reason to omit one.

### The Naive Approach

Show the simplest design someone would build first. Make it fair. The naive design should look reasonable before we explain why it fails.

### Why It Fails

Rank failures by severity before listing them. Compliance risks and data exposure issues come first. Operational and engineering inconveniences come last. Tie each failure to a concrete production consequence — not a vague category.

Consequence categories to draw from:

- compliance violation or regulatory exposure
- data breach or unauthorized data egress
- inability to reconstruct an incident
- tenant isolation failure
- user-visible quality degradation
- cost exposure without attribution
- latency or reliability impact
- evaluation gap that hides regressions

### Production Design

Add the missing controls incrementally. Do not jump directly from naive to complete.

### Runtime Flow

Use numbered steps.

### Tradeoffs

At least one serious design decision must include pros and cons.

### Back-of-the-Envelope

Include a compact sizing table when the chapter involves runtime systems.

Example:

| Item | Assumption |
| --- | --- |
| Requests | 100 requests per second at peak |
| Model latency | 2.5 seconds p95 |
| Gateway overhead | 30 ms p95 |
| Cache hit rate | 25 percent |
| Audit writes | one terminal event per request |
| Failure budget | 99.9 percent monthly availability |

### The Decision We Almost Got Wrong

Each chapter needs one production lesson.

Format:

```text
The tempting decision was [choice]. It looked correct because [reason].
The failure appeared when [specific condition]. The non-obvious problem was
[hidden constraint]. We changed the design by [new control].
```

Keep it specific. This section should sound like hard-earned engineering judgment, not a generic warning.

### Minimum Viable Version

Every chapter should include one practical box for a small team.

Use this format:

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days                |
|                                                            |
| Build this: [the smallest useful production control]       |
| Defer this: [what can wait]                                |
| Skip this: [what this team should not build yet]           |
| Risk accepted: [the honest remaining risk]                 |
+------------------------------------------------------------+
```

### Reference Code

Point the reader to the primary code path for this chapter in one sentence. If the same pattern appears in a second context, add one more sentence for that. Then close with a single line pointing to `source-map.md` under the chapter's ID for the full blueprint, pattern, and lab index.

Do not duplicate the source map table inside the chapter. That table lives in `source-map.md` and is maintained there.

### Wrap Up

End each chapter with:

```text
After this chapter, the system can:
- [capability]
- [capability]

It still cannot:
- [what the next chapter or later pattern solves]

Design principle:
[one sentence]
```

## Chapter Template

Use this as the starting point for every chapter.

```markdown
# Chapter N: Title

[Concrete production stakes in 2-4 sentences.]
[The missing architectural control this chapter solves.]

## The Naive Approach

[Explain the simple design.]

Figure N-1. Naive design

~~~text
[diagram]
~~~

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
|  |  |  |  |

## Step 1: Add [First Control]

[Explain the first improvement.]

Figure N-2. [First improvement]

~~~text
[diagram]
~~~

As shown in Figure N-2:
1. [step]
2. [step]
3. [step]

## Step 2: Add [Second Control]

[Explain the next improvement.]

## Production Runtime Flow

1. [step]
2. [step]
3. [step]

## Key Design Decision: [Decision]

Option A: [name]

Pros:
- [pro]

Cons:
- [con]

Option B: [name]

Pros:
- [pro]

Cons:
- [con]

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
|  |  |

## The Decision We Almost Got Wrong

[Specific production lesson.]

## Minimum Viable Version

~~~text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days                |
|                                                            |
| Build this:                                                |
| Defer this:                                                |
| Skip this:                                                 |
| Risk accepted:                                             |
+------------------------------------------------------------+
~~~

## Reference Code

[One sentence pointing to the primary code path for this chapter.]

[One or two sentences pointing to secondary code paths that show the same pattern in a different context, if relevant.]

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-N`.

## Wrap Up

After this chapter, the system can:
- 

It still cannot:
- 

Design principle:

[One sentence.]
```

## Source Material Rules

The book should synthesize the repo. It should not fork the repo.

For every chapter:

- link to the relevant blueprint in `docs/blueprints/`
- link to one or more patterns in `docs/patterns/`
- link to the owning example in `examples/`
- link to the lab when one exists
- link to `docs/diagrams/<slug>/diagrams.html` for the detailed architecture diagrams

If the chapter disagrees with a blueprint or lab, update the source material first.

## Book vs Repository Detail

Use the book for:

- mental models
- tradeoffs
- interview-style reasoning
- simple diagrams
- minimum viable production designs
- chapter-to-chapter narrative

Use the repository for:

- full blueprint detail
- runnable code
- implementation guides
- production-hardening notes
- complete diagram packages
- provider-specific reference code

## Editing Checklist

Before considering a chapter ready:

- The opening paragraph names a specific context, a specific failure, and a specific organizational or regulatory cost.
- The failure table includes a Severity column. Critical failures appear before Medium failures.
- The naive design appears before the production design.
- Every figure is introduced and then walked through.
- Runtime behavior is written as numbered steps.
- At least one design decision has pros and cons.
- Numbers are included where scale, latency, or cost matters.
- The "Decision We Almost Got Wrong" section is specific.
- The "Minimum Viable Version" box is practical for a small team.
- The reference code section points to the primary code path and defers the full index to source-map.md.
- The chapter ends with capabilities, remaining gaps, and one design principle.
- Every section transition hands off an unsolved problem to the next section.
- Every diagram is preceded by a "let us look at..." setup sentence.
- Sentences are short and declarative. No sentence over 25 words goes unchallenged.
- The naive design is validated before the production design is introduced.
- Generated HTML is refreshed with `python3 tools/generate_reading_html.py`.
