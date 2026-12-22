# Use subagents for large tasks

A subagent works in its own context window and returns only a short answer. Use one when the reading would crowd out the conversation, so the main agent keeps room for the question, the decisions and the final wording. Do small tasks directly. Each subagent starts cold and uses its own tokens.

If the project requires [question confirmation](RESEARCH_DESIGN.md#confirm-the-article-question), get it before giving out any work.

## Decide who does the work

| Situation | What to do |
| --- | --- |
| One small file, one figure or a quick edit | Do it directly |
| A large data file | Run [the data steps](DATA_STEPS.md) or a script and read only the output. Never open the whole file, in any agent. |
| Two or more datasets to download, clean and describe | One [dataset worker](templates/agents/dataset-worker.md) for each dataset |
| Text over about 40 KB (roughly 10,000 tokens), or a PDF over about 20 pages | One [record reader](templates/agents/record-reader.md). Over about 50 pages, split the record by chapter or page range and give each reader one part. |
| A finding that needs an independent calculation | One [independent checker](templates/agents/independent-checker.md) that hasn't seen the answer |
| A draft that needs a first-time reader | One [fresh reader](templates/agents/fresh-reader.md) that hasn't seen the brief, the data or earlier drafts |
| Work that depends on the previous step, or needs the person's input along the way | Keep it in the main conversation |

Size is a guide. A long file that needs one search is still a small task. Run independent tasks at the same time, three or four at once, and start more as those finish.

## What the main agent keeps

The main agent talks to the person, holds the plan, compares results and writes the final answer. It also makes every judgment that affects the conclusion, such as which definition to use or whether to drop a record. A subagent reports that choice instead of making it.

Only the main agent edits shared files, including the source register, the research records and the draft. Give each subagent its own output folder so two agents never write to the same file. Don't let subagents start more subagents.

## Give a complete task

A subagent can't see the conversation. Put everything it needs in the task:

1. The question to answer, and what is out of scope.
2. The exact files, pages or table numbers to use.
3. The definitions, units, period and geography that matter.
4. The folder it may write to, and the path for its handoff.
5. The one or two guide sections it needs, by link. Don't tell it to read the whole harness.

Leave the expected answer out of a task for an independent checker or a fresh reader. Give a checker the question, the original files and the method's definitions. Give a reader only the text or figure to read.

> Clean Statistics Canada table 17-10-0005-01 for Alberta, all ages, 2015 to 2025. Follow docs/DATA_STEPS.md#clean. Write only to data/population-ab. Save your handoff to work/handoffs/population-ab.json. Report any symbol or footnote that affects those years.

## Get back a short handoff

Dataset workers, record readers and checkers save a JSON handoff and reply with its path and one sentence. Anything longer in the reply fills the main conversation twice. Start from [the handoff template](templates/handoff.json). Long tables, extracts and logs stay in files that the handoff lists.

Every finding names its source file, the place in that file and an exact quote or data row. Check the handoffs from the project root before using them:

```sh
python docs/tools/check_handoff.py work/handoffs/*.json
```

In this repository, use `tools/` in place of `docs/tools/`. The command prints a digest short enough to read in the main conversation. It stops if a handoff is too long, a listed file is missing or a quote isn't in its source. It searches text files, zip files that hold text and, if `pdftotext` is installed, PDFs. It lists any quote it can't confirm in a PDF or workbook for you to open and check.

A matching quote shows that the words exist. It doesn't show that the claim follows from them. Before a finding reaches the person, open the source at the stated place for every headline number and anything surprising.

## When something goes wrong

- **Partial or blocked:** read the open questions, then give a new subagent the missing piece only. Tell the person if the gap affects the answer.
- **Two agents disagree:** compare their sources, definitions and periods yourself. Never settle it by majority or by averaging.
- **A quote fails the check:** treat the finding as unsupported until you find it in the source.
- **Your own context is filling up:** save the question, decisions, open issues and handoff paths to the research notes. Continue from those notes and the handoffs without reopening the sources.

## Set up the agents

The four agent files in [templates/agents](templates/agents/) use Claude Code's format. From the adopting project's root, copy them once. The `-n` option keeps any file of the same name that you already have.

```sh
mkdir -p .claude/agents work/handoffs
cp -n docs/templates/agents/*.md .claude/agents/
```

Start a new Claude Code session after copying them. A session that is already open doesn't pick up new agent files. To check that they loaded, ask for an agent that doesn't exist, such as `claude --agent list-agents -p hello`. The error lists every agent Claude Code found.

In another tool that has subagents, use the text below each file's header as the subagent's instructions. If the tool has none, do the parts one at a time, save a handoff after each and start a clean conversation for the independent check and the fresh reading. Record when that wasn't possible, as the [review workflow](AGENT_WORKFLOW.md#resolve-objections-before-release) asks.
