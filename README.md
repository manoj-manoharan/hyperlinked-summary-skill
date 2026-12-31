# Hyperlinked Summary

> **Deprecated.** This project has moved to [make-wiki](https://github.com/manoj-manoharan/make-wiki). Use the new skill for a guided chat workflow, reusable presets and linked Markdown, HTML or Git wikis. Choose the Argument template and HTML output for the original reading experience.

A portable [Agent Skill](https://agentskills.io/specification) that turns a reading goal and one or more texts into a **single, offline HTML reader**. Start with the answer, follow a linked phrase to see the reasoning, or jump to the exact passage behind a claim.

## Why use it?

A one-sentence exception in a long report can change a decision. A short summary might leave it out. This skill keeps the full text and lets the reader decide how much to open.

The purpose determines what comes first. Ask “Can we ship?” and the opening should give the release decision and any conditions. Ask “What failed?” and the same material can open with the test results. Both readers retain the original texts.

![Example showing a release decision, linked reasons, a contents tree and source references](docs/reader.png)

## Get started with any agent

The model writes linked paragraphs. A local Python 3.9+ script checks the structure and builds the HTML using only the standard library. You can change models or agent tools without changing the skill. The reader needs only a browser with JavaScript enabled.

For an agent that can read files and run commands, clone the repository into your working directory.

```sh
git clone https://github.com/manoj-manoharan/hyperlinked-summary-skill.git
```

Point the agent to [SKILL.md](SKILL.md) as in the example below. For a chat model without file or command access, use the [two-step workflow](#using-a-chat-model-without-local-tools).

### Optional automatic discovery

If your agent supports skills, you can clone the repository directly into one of its skill directories instead. Choose one location and keep the folder named `hyperlinked-summary-skill`, with `SKILL.md`, `scripts/` and `assets/` together inside it.

| Agent | Project directory | Personal directory |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/` | `~/.config/opencode/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` |
| [Oh My Pi (OMP)](https://github.com/can1357/oh-my-pi/blob/main/packages/coding-agent/examples/sdk/04-skills.ts) | `.omp/skills/` | `~/.omp/agent/skills/` |

For example, to install in a Claude Code project, run this from the project root.

```sh
git clone https://github.com/manoj-manoharan/hyperlinked-summary-skill.git .claude/skills/hyperlinked-summary-skill
```

Start a new session and use “Use hyperlinked-summary-skill to create release.html” as the first line of the example.

## Try it

Give the skill a **purpose** and the **texts**. Paste the material or point to files, attachments or conversation turns your agent can read. Here is a complete fictional example.

```text
Read hyperlinked-summary-skill/SKILL.md and follow it to create release.html.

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

The model reads the supplied texts, identifies the stated conclusions and premises, and writes short, linked paragraphs for the requested purpose. The skill requires source support for every claim. Interpretation is included only when explicitly requested and labeled separately.

The paragraphs form a rooted directed acyclic graph (DAG). Links lead toward supporting details without looping back. A premise can appear in multiple branches with distinct IDs and the same citations. Breadcrumbs follow the outline independently of visit history.

The [Python builder](scripts/build.py) numbers source passages, checks the links and embeds the result in the [HTML template](assets/reader.html). It rejects missing references, cycles and unreachable paragraphs. **It cannot establish that a passage supports a claim.** The skill calls for checking the wording against the evidence, especially exceptions, uncertainty and negations.

### Using a chat model without local tools

With a chat-only model, you or a script run the two Python commands locally. [SKILL.md](SKILL.md#build) includes a matching example of both JSON files. Run the commands from the repository root.

1. Save the purpose and original texts in `input.json`. Print the numbered passages.

```sh
python3 scripts/build.py input.json
```

2. Give the model the contents of `SKILL.md`, the purpose and the numbered passages. Ask it to “Return only the JSON plan array, without Markdown fences.” Check the citations against the passages and save the response as UTF-8 in `plan.json`. Build the reader using the unchanged input.

```sh
python3 scripts/build.py input.json plan.json summary.html
```

For automation, pipe the model’s raw JSON array into `python3 scripts/build.py input.json - summary.html`. Both modes apply the same checks. Choose a fresh output filename for each build. The script leaves existing files untouched.

## License

The skill and reader software are available under the [MIT License](LICENSE), which includes a warranty disclaimer and a limitation of liability. Each generated HTML file carries the notice for the reader code. The source texts retain their existing terms.
