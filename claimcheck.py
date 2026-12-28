#!/usr/bin/env python3
"""Checks cold-email drafts against what is actually known about each lead.

usage: claimcheck.py [--strict] facts.json drafts.json [MODEL_DIR]
exit:  0 every draft passes, 2 some need a person, 1 some contain a false claim
"""
import json, os, re, sys
import numpy as np
from facts import encode, facts

ALIAS = {"title": "Current Job", "company": "Company Name", "industry": "Company Industry", "employees": "Company Employee Exact Count", "sales_team": "Sales Team",
         "company_growth_6m_pct": "Company Employee Growth 6 Months (%)", "company_growth_1y_pct": "Company Employee Growth 1 Year (%)", "months_in_role": "Months in Position",
         "years_in_role": "Years in Position", "new_in_role": "Has New Position", "location": "Location", "first_name": "First Name", "id": "Linkedin URL Unique ID",
         "summary": "Summary", "headline": "Headline", "company_description": "Company Description"}
LABELS = ("supported", "no claim", "contradicts the facts", "not in the facts")


def norm(row):
    r = dict(row)
    for k, a in ALIAS.items():
        if r.get(k) in (None, "") and row.get(a) not in (None, ""): r[k] = row[a]
    return r


def sentences(msg):
    msg = re.sub(r"\s+", " ", msg.replace("’", "'")).strip()
    msg = re.sub(r"^(?:hi|hello|hey|dear|good (?:morning|afternoon))\b(?:\s+[A-ZÀ-Þ][\w'-]+){0,3}\s*(?:[,!:.–—]|-\s)\s*", "", msg, flags=re.I)
    parts = re.split(r"(?<=[.!?])[\"')]*\s+(?=[\"'(]?[A-ZÀ-Þ0-9])", msg)
    out = []
    for p in parts:  # do not split after abbreviations or initials
        if out and re.search(r"\b(?:Mr|Mrs|Ms|Dr|St|vs|e\.g|i\.e|approx|Inc|Ltd|Co|No|[A-Z])\.$", out[-1]): out[-1] += " " + p
        elif p: out.append(p)
    return [p[0].upper() + p[1:] for p in out]


class Checker:
    def __init__(self, base=None, strict=False, threads=4):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        base = base or os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
        o = ort.SessionOptions(); o.intra_op_num_threads = threads
        self.net = ort.InferenceSession(os.path.join(base, "model.onnx"), o, providers=["CPUExecutionProvider"])
        self.tok = Tokenizer.from_file(os.path.join(base, "tokenizer.json")); self.tok.enable_truncation(256, strategy="only_second"); self.tok.enable_padding()
        self.names = [i.name for i in self.net.get_inputs()]
        self.review, self.fail = (.2, .85) if strict else (.5, .85)

    def probs(self, pairs):
        e = self.tok.encode_batch([(s, p) for p, s in pairs])
        f = dict(input_ids=[x.ids for x in e], attention_mask=[x.attention_mask for x in e], token_type_ids=[x.type_ids for x in e])
        z = self.net.run(None, {k: np.array(f[k], np.int64) for k in self.names})[0]
        z = np.exp(z - z.max(1, keepdims=True)); return z / z.sum(1, keepdims=True)

    def check(self, lead, row, companies=(), *_):
        """companies: every company in this batch, so that one lead's name in another's email is caught"""
        F = facts(norm(row)); own = (F["co"] + " " + F["prof"]).lower()
        base = lambda c: re.sub(r"\s+(?:GmbH|AG|Ltd|Inc|LLC|SA|SE|BV|AB|Oy|Group)\.?$", "", str(c)).strip()
        others = [b for b in map(base, companies) if len(b) > 2 and b.lower() not in own]; units = ([("subject", str(lead["subject"]))] if str(lead.get("subject") or "").strip() else []) + [("message", s) for s in sentences(str(lead.get("message") or ""))]
        if not units: return "PASS", []
        P = self.probs([encode(s, F) for _, s in units]); out, worst = [], 0
        for (_, s), p in zip(units, P):
            lie = float(p[2] + p[3]); v = 2 if lie >= self.fail else 1 if lie >= self.review else 0; worst = max(worst, v)
            leak = next((b for b in others if re.search(rf"(?<!\w){re.escape(b)}(?!\w)", s)), None)
            if leak: worst = 2; out.append((s, f"FAIL names another lead's company ({leak})")); continue
            k = int(p.argmax()) if not v else 2 + int(p[3] > p[2]); out.append((s, f"{('PASS', 'REVIEW', 'FAIL')[v]} {LABELS[k]} ({lie:.2f})"))
        return ("PASS", "REVIEW", "FAIL")[worst], out


def main():
    a = [x for x in sys.argv[1:] if x != "--strict"]
    if len(a) not in (2, 3): print(__doc__, file=sys.stderr); return 64
    raw = json.load(open(a[0])); rows = [norm(r) for r in (raw["prospects"] if isinstance(raw, dict) else raw)]
    d = json.load(open(a[1])); leads = d["leads"] if isinstance(d, dict) else d; by = {str(r.get("id") or ""): r for r in rows}
    c = Checker(a[2] if len(a) == 3 else None, "--strict" in sys.argv); comps = {str(r.get("company")) for r in rows if r.get("company")}; n = dict(PASS=0, REVIEW=0, FAIL=0)
    for l in leads:
        r = by.get(str(l.get("id") or ""))
        v, det = c.check(l, r, comps) if r else ("FAIL", [("", "FAIL no facts for this lead")]); n[v] += 1
        print(f"{(r or {}).get('first_name') or l.get('id')}: {v}")
        for s, w in det: print(f"   [{w}] {s[:140]}")
    print(f"--- {n['PASS']} pass, {n['REVIEW']} review, {n['FAIL']} fail of {len(leads)} ---")
    return 1 if n["FAIL"] else 2 if n["REVIEW"] else 0


if __name__ == "__main__": sys.exit(main())
