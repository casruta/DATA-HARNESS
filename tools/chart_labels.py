"""Velocity bar labels. Reserve space below or to the right of the axes."""
from math import isfinite, isnan


def aligned_values(ax, positions, values, *, horizontal=False, offset=None,
                   decimals=2, signed=True, suffix=""):
    """Use category coordinates and a common distance in points from the frame.

    For grouped columns pass the group centres and a distinct offset per series.
    Call check_labels after all panels and text have been placed.
    """
    if offset is None:
        offset = 54 if horizontal else 26
    labels = []
    for pos, value in zip(positions, values, strict=True):
        if value is None or isnan(value):
            text = "—"
        elif not isfinite(value):
            raise ValueError("Expected a finite value or a missing observation")
        else:
            text = f"{abs(value):.{decimals}f}"
            if float(text):
                text = ("−" if value < 0 else "+" if signed else "") + text
            text += suffix
        labels.append(ax.annotate(
            text, (1, pos) if horizontal else (pos, 0),
            xycoords=ax.get_yaxis_transform() if horizontal else ax.get_xaxis_transform(),
            xytext=(offset, 0) if horizontal else (0, -offset),
            textcoords="offset points", ha="right" if horizontal else "center",
            va="center", fontsize=10.8, annotation_clip=False, clip_on=False))
    return labels


def check_labels(fig, labels):
    """Reject clipped labels and collisions with plots, ticks or other text."""
    from matplotlib.text import Text

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    obstacles = [(item, item.get_window_extent(renderer)) for item in fig.findobj(Text)
                 if item.get_visible() and item.get_text()]
    for label in labels:
        box = label.get_window_extent(renderer).padded(2 * fig.dpi / 72)
        if (not all(fig.bbox.contains(*p) for p in box.get_points())
                or any(box.overlaps(ax.bbox) for ax in fig.axes if ax.get_visible())
                or any(other is not label and box.overlaps(bounds)
                       for other, bounds in obstacles)):
            raise ValueError(f"Reserve more room or use a table for {label.get_text()}")
