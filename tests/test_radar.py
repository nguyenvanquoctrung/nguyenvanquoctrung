import sys
import unittest
from unittest.mock import patch
import json
import io
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from refresh_radar import OWNER, START, END, eligible, radar, replace_block, metric_svg, unique_public, fetch_public


def repo(name, **kw):
    data = {"name": name, "owner": {"login": OWNER}, "private": False,
            "visibility": "public", "fork": False, "archived": False,
            "pushed_at": "2026-12-01T01:00:00Z"}
    data.update(kw)
    return data


class RadarTests(unittest.TestCase):
    def test_public_only(self):
        items = [repo("visible-project"), repo("private-example", private=True),
                 repo("internal-example", visibility="internal"), repo("fork-example", fork=True),
                 repo("archived-example", archived=True), repo(OWNER),
                 repo("someone-else", owner={"login": "other"}), repo("malicious|name")]
        rendered = radar(items)
        self.assertIn("visible-project", rendered)
        for item in items[1:]:
            self.assertNotIn("[" + item["name"] + "]", rendered)

    def test_sort_limit(self):
        items = [repo(f"demo-{i}", pushed_at=f"2026-12-0{i+1}T00:00:00Z")
                 for i in range(5)]
        output = radar(items)
        self.assertLess(output.index("demo-4"), output.index("demo-3"))
        self.assertNotIn("demo-0", output)

    def test_markers_and_idempotence(self):
        doc = "head\n" + START + "\nold\n" + END + "\nfoot\n"
        updated = replace_block(doc, "new")
        self.assertEqual(updated, "head\n" + START + "\nnew\n" + END + "\nfoot\n")
        self.assertEqual(replace_block(updated, "new"), updated)
        with self.assertRaises(ValueError):
            replace_block("missing", "new")

    def test_empty_and_missing_visibility(self):
        self.assertIn("Browse public repositories", radar([]))
        ambiguous = repo("ambiguous")
        del ambiguous["private"]
        self.assertFalse(eligible(ambiguous))

    def test_metrics_count_public_only(self):
        rows = [repo("visible", language="Python", stargazers_count=2),
                repo("other", language="Rust", stargazers_count=3),
                repo("private", private=True, language="SECRET", stargazers_count=99),
                repo("fork", fork=True, language="SECRET", stargazers_count=99),
                repo("visible", language="Python", stargazers_count=2)]
        svg = metric_svg(rows)
        ET.fromstring(svg)
        self.assertIn("2 public repositories, 5 stars received, 2 primary languages", svg)
        self.assertNotIn("SECRET", svg)
        self.assertEqual(len(unique_public(rows)), 2)

    def test_svg_escaping_and_empty(self):
        self.assertIn("0 public repositories", metric_svg([]))
        ET.fromstring(metric_svg([repo("test", language="C<&", stargazers_count=1)]))

    def test_more_than_three_languages_grouped(self):
        rows = [repo(f"demo-{i}", language=f"L{i}") for i in range(6)]
        svg = metric_svg(rows)
        self.assertIn("6 primary languages", svg)
        self.assertIn("Other / unclassified", svg)
        ET.fromstring(svg)


    def test_pagination_uses_no_auth_and_collects_all(self):
        first = [repo(f"page-one-{i}") for i in range(100)]
        second = [repo("page-two")]
        responses = [io.BytesIO(json.dumps(rows).encode()) for rows in (first, second)]
        with patch("refresh_radar.urllib.request.urlopen", side_effect=responses) as request:
            data = fetch_public()
        self.assertEqual(len(data), 101)
        self.assertEqual(request.call_count, 2)
        for call in request.call_args_list:
            self.assertNotIn("Authorization", dict(call.args[0].header_items()))


if __name__ == "__main__":
    unittest.main()
