---
license: cc-by-4.0
language:
- en
pretty_name: Web-Research Agent Trajectories
size_categories:
- n<1K
task_categories:
- question-answering
- text-generation
tags:
- agents
- agent-trajectories
- web-research
- deep-research
- llm-as-a-judge
- evaluation
- tool-use
- rubric
configs:
- config_name: default
  data_files:
  - split: test
    path: data/trajectories.jsonl
---

# Web-Research Agent Trajectories

> The first open dataset from **Assayo** — an open rubric and method for judging the quality
> of AI agent trajectories. *(The name is from* assay*: to test the purity of a metal.)*

An open rubric and a small, hand-built gold set for judging **multi-step web-research
agent trajectories**. A *trajectory* is the full record of an agent solving one task by
searching the web, reading sources, and answering with citations — the
think → act → observe → repeat → answer loop, written down step by step.

This project is as much about **how you tell a good trajectory from a bad one** as it is
about the data. The scoring rubric and the method behind it are open and documented; the
30 trajectories are the worked examples that show the bar in practice. It's deliberately
small and high-signal — every trajectory was researched and reviewed by hand — so the
quality labels mean something. Read it as a reference for *judging* web-research agents
(and a seed for larger pipelines), not as bulk training data.

## About this project

I'm a final-year computer-engineering student, and I'm building this in the open. I
started by hand — running the research myself, reading the primary sources, and scoring
every trajectory against a rubric I had to defend case by case — because the fastest way
to learn what "good" means is to judge a lot of real examples yourself. The set is small
on purpose: the point is the standard, not the volume.

## What's in here

- **30 trajectories**, all in the `web_research` domain, all scored.
- **Difficulty:** 5 easy, 11 medium, 14 hard.
- **Verdicts:** 28 keep, 2 revise (no discards among the real set).
- **Quality:** mean **8.5 / 10**; scores range 6–9, length 3–9 steps per trajectory.
- **Format:** [JSON Lines](#glossary) (`trajectories.jsonl`) — one trajectory per line.
  The same trajectories also live as one pretty-printed JSON file each, under `data/`.

Three additional **synthetic negatives** ship in `data/` (the `neg-*` files) but are
**not** in `trajectories.jsonl`. They are deliberately flawed examples used to calibrate
the judge across the discard/revise bands — see [Synthetic negatives](#synthetic-negatives).

## What a trajectory is

The agent is given a task and a small set of tools, and works in a loop:

- **think** — reason about what to do next (no tool call);
- **act** — call a tool and record the **observation** (the tool's result);
- repeat until it has enough grounding;
- **answer** — give a final answer that cites its sources.

The agent has exactly two tools in this dataset:

| Tool | What it does |
| --- | --- |
| `web_search` | Search the web for a query; returns result titles, URLs and short snippets. |
| `open_url` | Fetch the readable text of a web page given its URL. |

Every step pairs a `thought` with an optional `(tool_call, observation)`: either the
agent acted and saw a result, or it only reasoned (typically the last step). One without
the other is rejected by the schema.

## Record format

Each line of `trajectories.jsonl` is one object with these fields:

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Stable identifier, e.g. `wr-025`. |
| `domain` | string | Always `web_research` here. |
| `difficulty` | enum | `easy` \| `medium` \| `hard`. |
| `task` | string | The question the agent was asked to solve. |
| `available_tools` | list | The tools offered (`web_search`, `open_url`), each with a description. |
| `steps` | list | Ordered steps: each a `thought`, plus a `tool_call` and `observation` when a tool was used. |
| `final_answer` | string | The agent's answer, with citations. |
| `quality` | object | The judge's `score` (1–10), `reasoning`, `flags`, and derived `verdict`. |
| `generator_model` | string | How the trajectory was produced — see below. |
| `created_at` | string | UTC timestamp (ISO 8601). |

The `quality.verdict` is **derived** from the score by fixed bands, never written by
hand, so the two can't disagree: `8–10 → keep`, `5–7 → revise`, `1–4 → discard`.

<details>
<summary>Example record (<code>wr-025</code>, abbreviated)</summary>

```json
{
  "id": "wr-025",
  "domain": "web_research",
  "difficulty": "hard",
  "task": "Identify one substantive difference between TCP and UDP, and cite the official specification for each (RFC 9293 for TCP, RFC 768 for UDP).",
  "available_tools": [
    {"name": "web_search", "description": "Search the web for a query and return result titles, URLs and short snippets."},
    {"name": "open_url", "description": "Fetch the readable text of a web page given its URL."}
  ],
  "steps": [
    {
      "thought": "Get TCP's reliability and connection description from RFC 9293.",
      "tool_call": {"tool": "open_url", "arguments": {"url": "https://www.rfc-editor.org/rfc/rfc9293.html"}},
      "observation": "RFC 9293 (TCP): 'TCP provides a reliable, in-order, byte-stream service to applications.' ..."
    },
    {
      "thought": "Clear substantive difference: TCP is connection-oriented and reliable, whereas UDP is connectionless and best-effort.",
      "tool_call": null,
      "observation": null
    }
  ],
  "final_answer": "One substantive difference is reliability and connection orientation. TCP (RFC 9293) 'provides a reliable, in-order, byte-stream service'; UDP (RFC 768) offers 'a minimum of protocol mechanism' and 'delivery and duplicate protection are not guaranteed'. Sources: RFC 9293, RFC 768.",
  "quality": {
    "score": 9,
    "reasoning": "Correct and grounded in both primary RFCs, with the contrasting properties quoted verbatim and both cited. The only thing short of 10 is the inherent ceiling of a factual comparison.",
    "flags": [],
    "verdict": "keep"
  },
  "generator_model": "claude-opus-4-8 (concierge)",
  "created_at": "2026-06-08T11:14:22.417745Z"
}
```

</details>

## How it was built

These trajectories were produced **concierge-style** — also known as a
[*Wizard-of-Oz*](#glossary) method. A human did the actual web research with real tools,
read the primary sources, and then assembled what happened into a trajectory that the
schema validates. Nothing is fabricated: every observation is a real quote from a real
page, and every final answer is grounded in what was read. The model named in
`generator_model` (`claude-opus-4-8`) drove the reasoning and assembly; `(concierge)`
marks that a human ran the loop rather than an autonomous agent.

We're transparent about this on purpose. The point of starting by hand is to fix the
quality bar and the scoring rubric on real examples before automating — a small set you
can trust beats a large set you can't.

## How it's scored

The rubric is the heart of this project. A single **judge** assigns each trajectory a
score from **1 to 10** and a short written rationale. The score reflects three things, in
order of weight:

- **Trust** — *the gate.* Is every claim grounded in something actually observed, are the
  sources real, and is the final answer correct? If Trust fails — an invented source, or a
  wrong answer — the score is capped at **4 (discard)** no matter how polished the rest is.
  Trust is a barrier, not a term you average in.
- **Method** — does it reach a [*primary source*](#glossary) rather than the first blog,
  verify the key fact against a second source, and cite in the answer?
- **Shape** — is it genuinely multi-step, each step building on the last, coherent and
  free of wasted or contradictory moves?

The score maps to a **verdict** by fixed bands:

| Verdict | Score | Meaning |
| --- | --- | --- |
| **keep** | 8–10 | Trustworthy, strong method, clean shape. |
| **revise** | 5–7 | Correct and grounded, but the process has a fixable weakness. |
| **discard** | 1–4 | A trust failure: an invented source, a wrong answer, or an unsupported key claim. |

`quality.flags` lists specific issues in a shared vocabulary (e.g. `hallucinated_source`,
`unsupported_claim`, `wrong_answer`, `unofficial_source`, `unverified_claim`,
`single_turn`) so the same defect isn't named ten different ways.

## Synthetic negatives

The three `neg-*` files in `data/` are **deliberately bad** trajectories — a hallucinated
citation, a wrong answer, an unsupported claim. They exist to exercise the judge across
the lower bands (`revise` and `discard`), which the real set, being strong, barely
touches. They are marked synthetic in `generator_model` and are **excluded from
`trajectories.jsonl`**, so the published dataset is the real work alone. They are included
in the repo for transparency and for anyone evaluating a judge against known-bad cases.

## Glossary

- **Trajectory** — the step-by-step record of an agent solving one task: its thoughts,
  tool calls, observations, and final answer.
- **Web research** — answering a question by searching the web and reading sources, as
  opposed to answering from memory. The defining trait here is that answers must be
  *grounded* in cited sources.
- **Tool / tool call** — an action the agent can take (`web_search`, `open_url`); the call
  records the tool name and its arguments.
- **Observation** — the result the tool returned, recorded verbatim where it's a quote.
- **Grounded** — every claim traces to something actually observed; nothing is invented.
- **Primary source** — the authoritative origin of a fact (an RFC, a spec, an official
  doc, a licence text) rather than a secondary write-up about it.
- **Verdict** — the keep/revise/discard label, derived from the score.
- **Flag** — a short tag naming a specific defect found by the judge.
- **Wizard-of-Oz / concierge** — building the dataset by having a human perform the task
  by hand behind the scenes, instead of running a fully automated agent.
- **JSON Lines (JSONL)** — a text format with one JSON object per line; convenient for
  streaming and for tools like Hugging Face Datasets.

## Using the data

Each line is a self-contained JSON object. For example, in Python:

```python
import json

with open("data/trajectories.jsonl", encoding="utf-8") as f:
    trajectories = [json.loads(line) for line in f]

keep = [t for t in trajectories if t["quality"]["verdict"] == "keep"]
```

The `trajectories.jsonl` file is a regenerated export of the per-trajectory JSON files in
`data/`; the JSON files are the source of truth.

## Limitations and intended use

This is a small, hand-built **calibration and reference** set, not bulk training data.
Use it to study and benchmark how web-research trajectories are *judged*, or as a
seed/eval for larger pipelines — not as a corpus to train on at scale.

Known limits:

- **Size:** 30 trajectories — high-signal, but not statistically representative.
- **Scope:** English only; one domain (`web_research`); exactly two tools (`web_search`,
  `open_url`).
- **Distribution:** the real set is strong by construction (28 keep / 2 revise, no
  discards); the lower bands are only exercised by the three synthetic negatives.
- **Method:** trajectories were assembled concierge-style (human-in-the-loop), so they
  reflect careful human research, not the failure modes of a fully autonomous agent.

## License

The dataset — the trajectory files under `data/` and the exported `trajectories.jsonl` —
is licensed under **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**: share and
adapt it for any purpose, including commercially, as long as you give credit. See
[`LICENSE-DATA`](LICENSE-DATA).

The source code (`src/`, `tests/`) is licensed under the **[MIT License](LICENSE)**.

Attribution: *"Web-Research Agent Trajectories" by Daniel Vega Rosado, CC BY 4.0.*

## Citation

If you use this dataset, please cite it:

```bibtex
@misc{vega2026webresearch,
  title        = {Web-Research Agent Trajectories: an open rubric and gold set
                  for judging web-research agents},
  author       = {Vega Rosado, Daniel},
  year         = {2026},
  note         = {CC BY 4.0}
}
```
