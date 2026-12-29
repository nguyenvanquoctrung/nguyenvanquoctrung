import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from refresh_radar import OWNER, START, END, eligible, radar, replace_block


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


if __name__ == "__main__":
    unittest.main()
