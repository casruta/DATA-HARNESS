# Maintaining the data analysis harness

Follow [data-analysis-harness.md](data-analysis-harness.md) when editing this repository. Keep the [visualization style guide](DATA_VISUALIZATION_STYLE.md) and its [Velocity Matplotlib preset](styles/velocity.mplstyle) in sync.

Keep the workflow portable. Put project-specific datasets, paths, build commands and outputs in the adopting project's instructions.

Preserve the verbatim Velocity editorial sections and their attribution and license notice. When updating those sections, identify the upstream revision and compare the copied text against that source.

Before publishing documentation changes, review the complete diff, check Markdown links and heading anchors, and confirm that the README's adoption instructions still work with the file layout.

Before starting an article, follow [question confirmation](RESEARCH_DESIGN.md#confirm-the-article-question). Wait for explicit confirmation of the question alone. Apply the user's answers directly without summarizing them or asking for approval of a brief.

Before starting research, [signal whether the question needs a short answer or a full report](RESEARCH_DESIGN.md#signal-a-short-answer-or-a-full-report). Give the reason in one sentence and continue without waiting for approval.

For research tasks, start with [RESEARCH_DESIGN.md](RESEARCH_DESIGN.md) and follow [TOOL_SELECTION.md](TOOL_SELECTION.md) before choosing tools. Consult relevant entries in [tools/registry.yml](tools/registry.yml), document selection and acceptance criteria, and use [benchmarks/README.md](benchmarks/README.md) before promoting a candidate to a default.
