import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from build_portfolio import validate, build, update_readme, ROOT, files
from refresh_radar import public_activity

class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.catalog=json.loads((ROOT/"portfolio/catalog.json").read_text())
        self.activity=json.loads((ROOT/"portfolio/public-activity.json").read_text())

    def test_allowlist(self):
        validate(self.catalog,self.activity)
        self.assertEqual({p["id"] for p in self.catalog["projects"] if p["visibility"]=="private"},{"math","visual"})

    def test_private_url_rejected(self):
        c=copy.deepcopy(self.catalog)
        c["projects"][0]["url"]="https://github.com/example/private"
        with self.assertRaises(ValueError):validate(c,self.activity)

    def test_unapproved_private_rejected(self):
        c=copy.deepcopy(self.catalog)
        c["projects"][0]["id"]="unapproved"
        with self.assertRaises(ValueError):validate(c,self.activity)

    def test_offline_and_deterministic(self):
        tpl=(ROOT/"portfolio/template.html").read_text()
        h=build(self.catalog,self.activity,tpl,ROOT/"assets")
        self.assertEqual(h,build(self.catalog,self.activity,tpl,ROOT/"assets"))
        self.assertNotIn("__DATA__",h)
        self.assertNotIn("https://github.com/nguyenvanquoctrung/bach-khoa-toan-hoc",h)
        self.assertNotIn("https://github.com/nguyenvanquoctrung/visualchips",h)
        self.assertNotIn('<script src=',h)
        self.assertIn("data:image/svg+xml;base64,",h)

    def test_focus_preserves_other_markdown(self):
        m="start\n<!-- FOCUS:START -->\nplaceholder\n<!-- FOCUS:END -->\nend"
        result=update_readme(m,self.catalog)
        self.assertTrue(result.startswith("start"))
        self.assertTrue(result.endswith("end"))
        self.assertEqual(result,update_readme(result,self.catalog))

    def test_public_activity_privacy(self):
        base={"owner":{"login":"nguyenvanquoctrung"},"fork":False,"archived":False,
              "private":False,"visibility":"public","pushed_at":"2026-12-01T00:00:00Z"}
        rows=public_activity([{**base,"name":"public-example"},{**base,"name":"private-example","private":True}])
        self.assertEqual([r["name"] for r in rows],["public-example"])

if __name__=="__main__": unittest.main()
