# Hyperlinked Summary

A Codex skill that turns a reading goal and one or more texts into a **single, offline HTML reader**. Start with the answer, follow a linked phrase to see the reasoning, or jump to the exact passage behind a claim.

## Why use it?

A one-sentence exception in a long report can change a decision. A short summary might leave it out. This skill keeps the full text and lets the reader decide how much to open.

The purpose determines what comes first. Ask “Can we ship?” and the opening should give the release decision and any conditions. Ask “What failed?” and the same material can open with the test results. Both readers retain the original texts.

![Example showing a release decision, linked reasons, a contents tree and source references](docs/reader.png)

## Install

You need Codex and Python 3.9 or later to generate a reader. The renderer uses only the Python standard library. On macOS or Linux, clone this repository into your Codex skills directory.

```sh
git clone https://github.com/manoj-manoharan/hyperlinked-summary-skill.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/hyperlinked-summary-skill"
```

Start a new Codex chat. To try the skill from an existing checkout, point Codex to the local [SKILL.md](SKILL.md) and supply the same two inputs.

## Try it

Give the skill a **purpose** and the **texts**. You can paste material, attach documents, name local files or specify the current conversation. Here is a complete fictional example.

```text
Use $hyperlinked-summary-skill to create release.html.

Purpose
Can we ship on Friday, and what would change that decision?

Texts
1. Release policy
   Both the checkout test and the restore test must pass before release.
2. Test log
   Checkout passed on Thursday. The restore test failed on a missing backup.
3. Release decision
   Friday’s release is on hold. The team will rerun the restore test at
   9 a.m. Friday. If it passes, the release can proceed.
```

Open the resulting HTML file in a browser with JavaScript enabled. Reading, navigation and search work offline. You can send just that one file to another reader.

**Before sharing, remember that the HTML contains the complete source texts**, including material omitted from the opening summary.

## Reading the result

| To find out… | Use |
| --- | --- |
| Why does this follow? | An underlined phrase opens a supporting paragraph. |
| Where does the text say that? | A numbered source link beneath the paragraph highlights the original passage in context. |
| Where am I in the argument? | The contents tree and breadcrumbs show the current topic’s place in the document. |
| How did I get here? | Back and Forward retrace your visits, including jumps to the sources. |
| What comes next in the outline? | Previous and Next follow document order. |
| What else did the sources say? | Open **Original texts** or press `/` to search the summaries and originals. |

## How it works

Codex reads the supplied texts, identifies the stated conclusions and premises, and writes short, linked paragraphs for the requested purpose. The skill requires source support for every claim. Interpretation is included only when explicitly requested and labeled separately.

The paragraphs form a rooted directed acyclic graph (DAG). Links lead toward supporting details without looping back. A premise can appear in multiple branches with distinct IDs and the same citations. Breadcrumbs follow the outline independently of visit history.

The [Python builder](scripts/build.py) numbers source passages, checks the links and embeds the result in the [HTML template](assets/reader.html). It rejects missing references, cycles and unreachable paragraphs. **It cannot establish that a passage supports a claim.** The skill calls for checking the wording against the evidence, especially exceptions, uncertainty and negations.

### Running the renderer directly

Codex normally prepares the working files. If you want to build a reader by hand, [SKILL.md](SKILL.md#build) includes a matching `input.json` and `plan.json` example. Run these commands from the repository root.

```sh
python3 scripts/build.py input.json
python3 scripts/build.py input.json plan.json summary.html
```

The first command prints the numbered passages for citing in the plan. The second renders the authored plan. Choose a new output filename for each build. The script leaves existing files untouched.
