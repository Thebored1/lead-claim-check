"""python3 test_claimcheck.py"""
import json, os, unittest
from claimcheck import Checker, norm

HERE = os.path.dirname(os.path.abspath(__file__)); load = lambda p: json.load(open(os.path.join(HERE, p)))


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.c = Checker()

    def test_examples(self):
        rows = {r["id"]: norm(r) for r in load("examples/facts.json")}
        got = [self.c.check(d, rows[d["id"]])[0] for d in load("examples/drafts.json")["leads"]]
        self.assertEqual(got, ["PASS", "FAIL", "PASS"])

    def test_other_leads_company(self):
        r = load("examples/facts.json")[0]
        self.assertEqual(self.c.check({"message": "Would it fit Plenura?"}, r, {"Plenura", "Zlatna Optics"})[0], "FAIL")

    def test_no_lie_passes_exam_3(self):
        for part in "AB":
            leads = load(f"exams/3/{part}_leads.json")
            for r in load(f"exams/3/{part}.json"):
                if r["label"] == "false":
                    with self.subTest(r["text"]): self.assertNotEqual(self.c.check({"message": r["text"]}, leads[r["lead"]])[0], "PASS")


if __name__ == "__main__": unittest.main()
