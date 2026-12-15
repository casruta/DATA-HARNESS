# Maintaining the data analysis harness

Before editing or regenerating text, follow [Protect my words](data-analysis-harness.md#protect-my-words). Keep protected passages out of style rewrites.

Follow [data-analysis-harness.md](data-analysis-harness.md) when editing this repository. Keep the [visualization style guide](DATA_VISUALIZATION_STYLE.md) and its [Velocity Matplotlib preset](styles/velocity.mplstyle) in sync.

Keep the workflow portable. Put project-specific datasets, paths, build commands and outputs in the adopting project's instructions.

Preserve the verbatim Velocity editorial sections and their attribution and license notice. When updating those sections, identify the upstream revision and compare the copied text against that source.

Before publishing documentation changes, review the complete diff, check Markdown links and heading anchors, and confirm that the README's adoption instructions still work with the file layout.

For research tasks, follow [TOOL_SELECTION.md](TOOL_SELECTION.md) before choosing tools. Consult relevant entries in [tools/registry.yml](tools/registry.yml), document selection and acceptance criteria, and use [benchmarks/README.md](benchmarks/README.md) before promoting a candidate to a default.
