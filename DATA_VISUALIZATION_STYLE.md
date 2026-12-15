# Data visualization style guide

Use this style for every final figure in a harness project’s report and its supporting material. The chart type, scales, and marks should fit the research question and the data. Apply the same typography, palette, layout, and export settings across plotting tools and reports.

The Government of Alberta’s Velocity White Papers site supplies the colour and type references. The harness uses the site’s default cream paper, dark ink, navy and rust accents, and two type families. Chart dimensions and series order are harness conventions. [Velocity White Papers](https://thevelocitywhitepapers.com/en/) · [Source design tokens](https://github.com/GovAlta/THE-VELOCITY-WHITE-PAPERS/blob/ab4ce6dea46b9a02c065391797e9ffeefcd1446d/app/site/styles/tokens.css)

## Dashboard layout

**Velocity sets the visual identity. Power BI guides the layout.** Use Python to render exploratory and published charts with the Velocity palette, typefaces and export settings below. Carry the same theme into any interactive view, including its controls, tooltips and selected states. Keep styling in the renderer so the same clean numeric data can support tables, charts and downloads.

### Summary cards and panels

- Start with a left-aligned title and a short line stating the population, coverage and comparison. Give the most important measure the clearest position.
- For a dashboard, group related metrics into aligned cards on cream paper. Use thin rules, a restrained accent and an Inter label above a large value. Put the unit and comparison period on the card or in a shared heading. Reserve JetBrains Mono for compact metadata and panel numbers.
- Place the chart that explains the cards directly below them. Introduce a new heading when the time window, denominator or population changes. Keep the same visual meaning for each accent across panels. Show direction with words or signs as well as colour.
- Keep the editorial layout flat. Avoid gradients, drop shadows, decorative gauges and simulated controls on static graphics. If cards become crowded at phone width, stack or split panels.
- Review the rendered output against the Velocity preset. Check the actual fonts, background, contrast, card values and date ranges at desktop and phone widths. A reader should be able to match each card to the right chart and identify its baseline.

### Choosing a view

- For one question, lead with a single graphic. Use a line for a trend, bars for categories or a heatmap for a grid of comparable values.
- For related questions, place a few key figures above aligned charts. Label each figure with its unit, time period and comparison. Keep different populations or scales in separate panels.
- Generate every number and mark from the validated chart inputs. Check the values, filters, signs and dates against the underlying analysis. Keep gaps visible.
- For static images, show the selected filters and comparison directly. Check labels at full size and phone width. Provide useful alt text and a link to the underlying table.

## Palette

Use opaque cream paper for the chart canvas and plot area. Static figures have the same colours in both GitHub viewing themes.

| Role | Colour | Use |
| --- | --- | --- |
| Canvas and plot area | `#F7F4ED` | Cream background for the figure and plot |
| Primary text | `#0B0C0F` | Titles, axis labels, data labels, legend text |
| Secondary text | `#5E5F66` | Ticks, subtitles, source notes |
| Grid and frame | `#D8D1C2` | Thin guides and borders |
| Essential reference | `#5E5F66` | Zero lines, index baselines, comparators |
| Series 1 | `#1A3A6E` | Navy |
| Series 2 | `#B23F15` | Rust |
| Series 3 | `#356B4F` | Green |
| Series 4 | `#2E5A9E` | Blue |
| Series 5 | `#3D3E45` | Charcoal |

- Assign each recurring measure the same colour and visual encoding throughout a report. Start a new comparison in palette order. Use navy and rust for signed comparisons, with a visible zero line and signed labels to indicate direction.
- Distinguish lines through stroke styles or markers. Start with solid and dashed, then use dash-dot or dotted as needed. Pair colours on bars or points with labels, hatch patterns, or shapes. Separate adjacent fills with a contrasting boundary where the separation conveys information.
- Use primary-colour text for labels even when the marks use different colours. Measure at least **4.5:1** for text and **3:1** for essential marks against adjacent colours in the rendered figure, including any opacity. Keep the muted grid colour for nonessential guides and use the essential reference colour for a meaningful baseline. [W3C guidance on text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [W3C guidance on graphical contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

## Typography

Use **Inter** for titles, labels, and explanatory text. Use **JetBrains Mono** for short figure numbers, source notes, and other compact metadata. Verify that the renderer resolves the font for each role before publishing. The sizes below use a 640-pixel design canvas. The Matplotlib values assume a 100 DPI design figure.

| Text role | Design size | Matplotlib | Typeface, weight, and colour |
| --- | ---: | ---: | --- |
| Title | 26 px | 18.72 pt | Inter Bold, primary |
| Subtitle | 16 px | 11.52 pt | Inter Regular, secondary |
| Axis titles | 16 px | 11.52 pt | Inter Regular, primary |
| Tick labels | 15 px | 10.8 pt | Inter Regular, secondary |
| Legend and data labels | 15 px | 10.8 pt | Inter Regular, primary |
| Figure metadata | 13 px | 9.36 pt | JetBrains Mono Regular, secondary |

Left-align the title and any subtitle. Use sentence case. Wrap long titles or move supporting details to a subtitle or caption. Put the measure and unit on the relevant axis and show the period, geography, comparison year, or index reference wherever needed to read the chart. Use consistent number formatting within each measure. Round labels from the underlying values.

## Layout and chart marks

- Design at **640 × 420 px** for a single panel, with about 20 px of outer padding. Add height for long category names, additional rows, or panels. Keep chart alignment, label hierarchy, and padding consistent across the report.
- Use 2 px data lines at the design size, approximated by 1.6 pt in the preset. Use thin gridlines on the quantitative axis, horizontal guides for a vertical scale and vertical guides for a horizontal scale. Keep top and right borders hidden by default. Place a necessary legend consistently above the plot or label the data directly with space for the labels.
- Start bar lengths at zero and include zero in signed-change charts. Share axis ranges across panels intended for direct comparison. State when panels need separate ranges. Leave gaps where observations are missing. Distinguish observed values and forecasts with a stroke or marker change and a label. Identify uncertainty bands or intervals in the caption.
- Increase height, use fewer columns, or split dense panels to preserve readable labels at smaller widths. Keep source citations and detailed interpretation in the README caption, with a short source line on the figure when it needs to stand alone.

## Reports and tables

- Use short, descriptive, sentence-case headings. Keep the finding, its supporting figure or table, and the source close together. Use whitespace and consistent alignment to establish hierarchy.
- Left-align table labels and right-align comparable numbers. State units once in the header or caption, and use light rules and paper tones where the renderer supports custom styling.
- Use Markdown headings, captions, and native tables in GitHub READMEs. GitHub controls the prose and table fonts and colours. Exported charts carry the Velocity typography and palette in either GitHub theme. [GitHub’s rendering pipeline](https://github.com/github/markup#github-markup)

### Write captions that stand on their own

Write the explanation in complete sentences. Start with a finding or a question that names what you compared. Give the place, population, period and unit a reader needs to interpret the result. Figure numbers, axis labels and source links can stay short.

Explain how to read the comparison. For a trend, distinguish a fixed reference year from the previous year. For a rate, say what you counted and who is in the denominator. Explain what zero, an index of 100 or a shaded interval means if a reader could mistake it for something else. When a scale is unfamiliar, interpret one actual value in words. Avoid repeating every label or listing every result.

Read the caption without the surrounding section. Ask another reader to describe the comparison and interpret one point. Check that answer against the plotted rows. If the reader has to guess the reference period, unit or direction, revise the caption and repeat the check. Use the [worked caption examples](benchmarks/captions.md) to practise this review.

## Export and publication

Export the standard GitHub figure as an opaque **2× PNG**, 1280 × 840 px at the default size. For taller figures, retain the 1280 px export width. Use the shared canvas colour, give the figure meaningful alt text, and link its exact plotted data and source beside it in the README. Keep the plot and data generated from the same inputs.

Inspect the image inside the README at normal width and at roughly **375 px**. Check that the meaning is clear from the labels or captions and the marks still differ without colour. Review titles, units, axis ranges, label clipping, and the linked data. Provide the exact values in a linked accessible table or CSV and link the full-size figure when detail requires it.

## Matplotlib preset

Use the [Velocity preset](styles/velocity.mplstyle) after any library theme setup. Install the static Inter Regular and Bold faces and JetBrains Mono Regular in the rendering environment. Where system installation is unavailable, register the local font files with Matplotlib’s `font_manager.fontManager.addfont()` at the start of each plotting process. The preset uses DejaVu fallbacks for previews when the preferred faces are unavailable. Use the preferred faces for final exports. [Inter releases](https://github.com/rsms/inter/releases) · [JetBrains Mono releases](https://github.com/JetBrains/JetBrainsMono/releases)

Run the example from an adopting repository’s root after copying the bundle to `docs/`. The preset applies the canvas, type defaults, palette, spacing, and 2× export. Set the subtitle and data annotations using the typography table. For a short source note, use `fontfamily="monospace"`, `fontsize=9.36`, and `color="#5E5F66"`.

```python
from pathlib import Path

import matplotlib.pyplot as plt

style = Path("docs/styles/velocity.mplstyle")
with plt.style.context(style):
    fig, ax = plt.subplots()
    ax.plot(years, values, linestyle="-", marker="o")
    ax.set_title(title, wrap=True)
    ax.set(xlabel="Year", ylabel=unit)
    fig.savefig(output_path)
    plt.close(fig)
```

For other renderers, use the same palette, role sizes, and typeface in their equivalent theme settings. Compare the exported chart with this guide before publishing.

## Standalone comparison review

Read the exported graphic without its surrounding report. Identify the population, geography, dates, unit, source, baseline and any price adjustment from the image alone. Explain unfamiliar levels or codes in plain language. State the denominator directly. Distinguish percent from percentage points. Review exported slide titles and accompanying posts against the same register.

For categories with different starting sizes, sort on the measure answering the question. Show starting and ending rates, the rate difference and relative growth in aligned columns or paired panels when rankings diverge. Keep the bar scale in one unit. Draw signed differences from zero. Mark undefined growth explicitly. Label a small starting value and show counts if precision is fragile. Avoid naming an overall winner when growth and contribution rankings differ.

For money, label actual spending versus budget, total versus per user, and current versus constant dollars. Show the price reference year. Check whether user growth reverses the interpretation. For charts without room for these distinctions, split the graphic or provide a standalone table. Flag truncated axes, inconsistent scales and dual axes for justification. Review mobile, monochrome and print exports for legibility and overlap. Record the review alongside the plotted data.
