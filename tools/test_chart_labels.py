import unittest

from chart_labels import aligned_values, check_labels

try:
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
except ImportError:
    Figure = None


@unittest.skipIf(Figure is None, "Rendering requires Matplotlib")
class LabelTests(unittest.TestCase):
    def setUp(self):
        self.fig = Figure(figsize=(6.4, 4.2))
        FigureCanvasAgg(self.fig)
        self.ax = self.fig.add_axes([.12, .3, .68, .6])
        self.ax.set(xlim=(-.5, 5.5), ylim=(-.5, 5.5))

    def test_grouped_rows(self):
        values = [1.23, -4, 0, -.001, None, float("nan")]
        rows = [aligned_values(self.ax, range(6), values, offset=d) for d in (30, 46)]
        check_labels(self.fig, rows[0] + rows[1])
        for row in rows:
            self.assertEqual([t.get_text() for t in row],
                             ["+1.23", "−4.00", "0.00", "0.00", "—", "—"])
            self.assertEqual(len({t.get_window_extent().y0 for t in row}), 1)
            for i, t in enumerate(row):
                b = t.get_window_extent()
                self.assertAlmostEqual((b.x0+b.x1)/2, self.ax.transData.transform((i, 0))[0])

    def test_column(self):
        labels = aligned_values(self.ax, [1, 2], [-12, 1], horizontal=True, suffix="%")
        check_labels(self.fig, labels)
        self.assertEqual(len({t.get_window_extent().x1 for t in labels}), 1)
        self.assertEqual(labels[0].get_text(), "−12.00%")

    def test_reject_overlap_clipping_and_plot_intrusion(self):
        for offset in (24, 240, -10):
            labels = aligned_values(self.ax, [1, 1.01] if offset == 24 else [1],
                                    [1, 2] if offset == 24 else [1], offset=offset)
            with self.assertRaises(ValueError):
                check_labels(self.fig, labels)
            for t in labels:
                t.remove()
