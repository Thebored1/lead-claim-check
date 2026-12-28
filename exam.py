#!/usr/bin/env python3
"""Score one exam: python3 exam.py 3 [--strict]"""
import json, os, sys
from collections import Counter
from claimcheck import Checker

a = [x for x in sys.argv[1:] if x != "--strict"] or ["3"]; c = Checker(strict="--strict" in sys.argv); T = Counter()
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exams", a[0])
for part in "AB":
    leads = json.load(open(f"{d}/{part}_leads.json"))
    for r in json.load(open(f"{d}/{part}.json")):
        v, why = c.check({"message": r["text"]}, leads[r["lead"]]); T[r["label"], v] += 1
        if (r["label"] == "false") == (v == "PASS"): print("wrong:", r["label"], v, "|", r["text"])
for l in ("false", "true", "no_claim"): print(f"{l:9}", {v: T[l, v] for v in ("PASS", "REVIEW", "FAIL")})
