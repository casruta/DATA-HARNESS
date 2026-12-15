import unittest

from check_openings import openings


class Openings(unittest.TestCase):
    def test_paragraphs_in_order(self):
        text = ("## How did temperatures change?\n\n"
                "**Alberta’s average temperature rose in all six comparisons\n"
                "between complete calendar decades.** The largest rise was 0.84 °C.\n\n"
                "The smallest increase was 0.05 °C. It occurred in the 1990s.\n\n"
                "![Graph](plot.png)\n\n**Figure 1. Winter temperatures rose faster.** See below.")
        self.assertEqual(openings(text), [
            (3, 'Alberta’s average temperature rose in all six comparisons between complete calendar decades.'),
            (6, 'The smallest increase was 0.05 °C.'),
            (10, 'Winter temperatures rose faster.')])

    def test_markdown(self):
        text = """<details>
<summary>Compare years</summary>

| Year | Cost |
| --- | --- |
| 2020 | 2 |

- The [survey][ref] covered five cities. Most were small.
- The [records](data.csv) cover six years. [Data](data.csv)

</details>
[ref]: https://example.org

~~~python
ignore()
~~~
<!-- an editor
note -->
[Data](x.csv) · [Code](y.py)

> Dr. Lee measured a 0.31 °C increase. It was an estimate."""
        self.assertEqual(openings(text), [
            (8, 'The survey covered five cities.'),
            (9, 'The records cover six years.'),
            (21, 'Dr. Lee measured a 0.31 °C increase.')])

    def test_temperature_units_and_repeated_openings(self):
        text = "The mean rose 0.31 °C. Check the baseline."
        self.assertEqual(openings(text + "\n\n" + text),
                         [(1, 'The mean rose 0.31 °C.'), (3, 'The mean rose 0.31 °C.')])

    def test_protected_words_remain_in_the_reading(self):
        text = ("---\nauthorship: human-written\n---\n"
                "#!#Prices fell. More.\\#!#\n\n"
                "The #!#price fell.\\#!# More.\n\n"
                "<!-- my-words -->\nSales rose. More.\n<!-- /my-words -->")
        self.assertEqual(openings(text), [(4, 'Prices fell.'), (6, 'The price fell.'),
                                          (9, 'Sales rose.')])

    def test_weak_openings_stay_visible(self):
        self.assertEqual(openings("What happened? Rates fell.\n\nThe size of each change matters. Why?"),
                         [(1, 'What happened?'), (3, 'The size of each change matters.')])
