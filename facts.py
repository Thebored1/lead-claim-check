"""Exact half of the checker: turns a lead record and a sentence into one short text pair.
Numbers and names are compared here in code, so the small model only has to read language."""
import re
from functools import lru_cache
from places import describe, WORDS

re._MAXCACHE = 4096  # many small patterns; do not recompile them for every sentence
describe = lru_cache(4096)(describe)

SALES_AFTER = re.compile(r"[-\s]*(?:of\s+your\s+(?=(?:sales|reps|sellers|SDRs|BDRs)))?(?:(?:odd|strong|person|plus|or\s+so|\+|of\s+(?:you|your\s+(?:people|colleagues|staff|team)|them)|(?:people|persons?|folks?|colleagues|staff|heads|souls|bodies)(?:\s+(?:work(?:ing)?|are|sit(?:ting)?))?)[-\s]*){0,3}(?:(?:busy|good|hungry|hard-working|full-time|inside|field)\s+)?(?:(?:in|on|to|selling|doing)\s+(?:your\s+|the\s+)?)?(?:sales\s?(?:people|persons?|reps?|staff|team|folk|colleagues|org|crew|force|floor)?\b|salespeople|sellers|reps\b|SDRs?\b|BDRs?\b|callers\b|sells?\b|(?:who|that)\s+sell\b|account\s+executives|selling\b)", re.I)
SALES_BEFORE = re.compile(r"\b(?:sales|SDR|outbound)\s+(?:team|org|organisation|organization|crew|floor|force|squad|department|staff|headcount)\s+(?:of|is|numbers|counts|at)\s+(?:\w+\s+){0,2}$|\b(?:reps|sellers|salespeople)\s+(?:number|total)\s+(?:\w+\s+)?$", re.I)
STAFF_AFTER = re.compile(r"[-\s]*(?:odd|strong|plus|or\s+so|\+)?[-\s]*(?:employees|staff\b(?!\s+in)|colleagues\b(?!\s+(?:in|on|sell))|-?(?:person|people|head|strong)\s+(?:company|firm|business|outfit|operation)|on\s+the\s+payroll)", re.I)
STAFF_BEFORE = re.compile(r"\b(?:company|firm|business|outfit|organisation|organization|workforce|headcount|payroll)\s+(?:of|is|at|numbers)\s+(?:\w+\s+){0,2}$|\bemploys?\s+(?:\w+\s+){0,2}$", re.I)

U = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
T = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
ORD = {w: i + 1 for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split())}
FR = {"half": 1/2, "third": 1/3, "quarter": 1/4, "fifth": 1/5, "sixth": 1/6, "seventh": 1/7, "eighth": 1/8, "ninth": 1/9, "tenth": 1/10, "twentieth": 1/20}
UNIT = {"day": 1/30.4, "week": 1/4.35, "fortnight": .46, "month": 1, "quarter": 3, "year": 12, "decade": 120}
DEC = {"teens": 10, "twenties": 20, "thirties": 30, "forties": 40, "fifties": 50, "sixties": 60, "seventies": 70, "eighties": 80, "nineties": 90}
_w = "|".join(sorted(list(U) + list(T), key=len, reverse=True))
WORDNUM = rf"(?:(?:{_w})(?:[-\s](?:{_w}))?(?:\s+(?:hundred|thousand)(?:\s+and)?(?:\s+(?:{_w})(?:[-\s](?:{_w}))?(?:\s+hundred(?:\s+and\s+(?:{_w})(?:[-\s](?:{_w}))?)?)?)?)?)"
DIG = r"(?<![A-Za-z\d])(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![A-JL-Za-jl-z]\w)"
NUM = rf"\ban?\s+(?:hundred|thousand)\s+and\s+(?:{_w})(?:[-\s](?:{_w}))?\b|\b(?:{_w}|a\s+couple\s+of|a\s+few|several)\s+dozen\b|(?:{DIG})\s?k\b|(?:{DIG})|\b{WORDNUM}\b|\b(?:a|an|half\s+a|several|a\s+few|a\s+couple(?:\s+of)?)\s+(?:hundred|thousand|dozen)\b|\ba\s+couple(?:\s+of)?\b|\ba\s+handful(?:\s+of)?\b|\ba\s+few\b|\bseveral\b|\b(?:tens|dozens|scores|hundreds|thousands)\s+of\b|\b(?:couple(?:\s+of)?\s+|few\s+|half\s+)?dozen\b"
LOW = r"(?:(?:well|far|just|slightly|a\s+little|a\s+bit|comfortably)\s+)?(?:over|more\s+than|above|past|north\s+of|upwards\s+of|at\s+least|beyond|exceed(?:s|ing)?|greater\s+than|bigger\s+than|larger\s+than)\s+(?:the\s+)?"
UPP = r"(?:(?:well|far|just|slightly|a\s+little|a\s+bit|comfortably)\s+)?(?:under|fewer\s+than|less\s+than|below|at\s+most|up\s+to|no\s+more\s+than|within|smaller\s+than|not\s+(?:even|quite)|shy\s+of|short\s+of)\s+(?:the\s+)?"
APP = r"(?:about|around|roughly|approximately|some|nearly|almost|close\s+to|closer\s+to|just\s+shy\s+of|a\s+shade\s+(?:over|under)|as\s+good\s+as|nearing|approaching|maybe|circa|or\s+so|getting\s+on\s+for|pushing)\s+"


def wnum(s):
    s = s.lower().replace("-", " ").strip()
    m = re.fullmatch(rf"({DIG})\s?(k?)", s)
    if m: return float(m[1].replace(",", "")) * (1000 if m[2] else 1)
    tot = cur = 0
    for w in s.split():
        if w in U: cur += U[w]
        elif w in T: cur += T[w]
        elif w == "and": pass
        elif w == "hundred": cur = (cur or 1) * 100
        elif w == "thousand": tot += (cur or 1) * 1000; cur = 0
        elif w == "dozen": cur = (cur or 1) * 12
    return float(tot + cur)


def span(s):
    """number text -> (low, high, exact?)"""
    t = re.sub(r"\s+", " ", s.lower().strip()); t = re.sub(r" of$", "", t)
    if re.match(r"(?:couple|few|half) ", t): t = "a " + t if t[0] != "h" else t.replace("half dozen", "half a dozen")
    fixed = {"a couple": (2, 3), "a handful": (3, 7), "a few": (2, 8), "several": (3, 12), "tens": (20, 99), "dozens": (24, 200), "scores": (40, 200), "hundreds": (200, 2000), "thousands": (2000, 99999),
             "a dozen": (12, 12), "half a dozen": (6, 6), "a couple dozen": (22, 28), "a couple of dozen": (22, 28), "a few dozen": (30, 80), "several dozen": (36, 110),
             "a few hundred": (200, 600), "several hundred": (300, 950), "a couple hundred": (180, 280), "a couple of hundred": (180, 280), "a few thousand": (2000, 6000), "several thousand": (3000, 9500), "a couple thousand": (1800, 2800), "a couple of thousand": (1800, 2800), "a half a dozen": (6, 6), "half a hundred": (50, 50), "half a thousand": (500, 500)}
    if t in fixed: return fixed[t]
    v = wnum(re.sub(r"^an? ", "", t).replace(" and ", " ")); return (v, v)


def rel(lo, hi, f, op, tol=.03, flat=0):
    if op == "~": tol = max(tol, .19)
    if f is None: return "unknown"
    f = abs(float(f))
    if op == ">": return "yes" if f >= lo * .985 else "no"
    if op == "<": return "yes" if f <= hi * 1.015 else "no"
    if lo <= f <= hi: return "yes"
    d = min(abs(f - lo), abs(f - hi)); b = max(f, 1e-9)
    if d <= tol * b or d <= flat: return "yes"
    if d <= .16 * b or (d <= 1 and b >= 5): return "close"
    return "no"


def fnum(x):
    try: return None if x is None or x == "" else float(str(x).replace("%", "").replace(",", ""))
    except ValueError: return None


def facts(r):
    g6, g12 = fnum(r.get("company_growth_6m_pct")), fnum(r.get("company_growth_1y_pct"))
    e, s, m = fnum(r.get("employees")), fnum(r.get("sales_team")), fnum(r.get("months_in_role"))
    if m is None and fnum(r.get("years_in_role")): m = fnum(r["years_in_role"]) * 12 + 5
    new = r.get("new_in_role"); new = str(new).lower() in ("true", "yes", "1") if new is not None else (m <= 3 if m is not None else None)
    prof = []
    for k in ("summary", "headline", "company_description"):
        v = str(r.get(k) or "").strip()
        if v and v not in prof: prof.append(v)
    return dict(e=e, s=s, m=m, g6=g6, g12=g12, new=new, title=str(r.get("title") or ""), loc=str(r.get("location") or ""), ind=str(r.get("industry") or ""),
                name=str(r.get("first_name") or ""), full=str(r.get("name") or ""), co=str(r.get("company") or ""), prof=" ".join(prof))


def canon(text, F):
    """swap this lead's own names for fixed ones, so the model never has to learn names"""
    co = F["co"]
    first = co.split()[0] if len(co.split()) > 1 and len(co.split()[0]) > 4 else co
    for c in sorted({co, first, re.sub(r"\s+(GmbH|AG|Ltd|Inc|LLC|SA|SE|BV|AB|Oy|Group)\.?$", "", co)}, key=len, reverse=True):
        if c: text = re.sub(rf"(?<!\w){re.escape(c)}(?!\w)", "Acme", text)
    for n in (F["full"], F["name"]):
        if n: text = re.sub(rf"(?<!\w){re.escape(n)}(?!\w)", "Alex", text)
    return text


def premise(F):
    def n(v): return "unknown" if v is None else f"{v:g}"
    def sz(v, a, b): return "" if v is None else " small" if v <= a else " large" if v >= b else " medium"
    def g(v, w): return "" if v is None else (f"{'grew' if v > 0 else 'shrank'} {'slightly' if abs(v) < 8 else 'clearly' if abs(v) < 25 else 'a lot'} {abs(v):g}% in {w}" if v else f"flat in {w}")
    gs = [x for x in (g(F["g6"], "6 months"), g(F["g12"], "1 year")) if x]
    m = F["m"]
    out = [f"title: {F['title'] or 'unknown'}", "place: " + (F["loc"] or "unknown") + (f" ({describe(F['loc'])[0]})" if describe(F["loc"])[0] else ""), f"industry: {F['ind'] or 'unknown'}", f"staff: {n(F['e'])}{sz(F['e'], 50, 500)}", f"sales team: {n(F['s'])}{sz(F['s'], 8, 40)}",
           f"size: {', '.join(gs) or 'unknown'}", "in job: " + ("unknown" if m is None else f"{m:g} months" + (f", {m/12:.1f} years" if m >= 12 else "") + (", new" if F["new"] else ", not new"))]
    if F["prof"]: out.append("profile: " + canon(F["prof"], F))
    return "; ".join(out)


def _ops(before, after):
    if re.search(LOW + r"$", before, re.I): return ">"
    if re.search(UPP + r"$", before, re.I): return "<"
    if re.search(APP + r"(?:a\s+|an\s+)?$", before, re.I) or re.match(r"[-\s]*(?:or\s+so|ish|or\s+thereabouts|give\s+or\s+take)\b", after, re.I): return "~"
    if re.match(r"[-\s]*(?:\+|plus\b|or\s+more|and\s+(?:up|counting))", after, re.I): return ">"
    return "="


def quantities(t, F):
    """[(end offset, hint)]"""
    out, used = [], []
    prof = F["prof"].lower()
    share = F["s"] / F["e"] * 100 if F["s"] and F["e"] else None
    def free(a, b): return all(b <= x or a >= y for x, y in used)
    def add(a, b, h):
        if free(a, b): used.append((a, b)); out.append((b, h))
    def timeh(lo, hi, op, a, b):
        w = [rel(lo, hi, x, op if op in "=~" else "=") for x, v in ((6, F["g6"]), (12, F["g12"])) if v is not None]
        win = "yes" if "yes" in w else "no"
        y = round(lo / 12, 1); inprof = " profile yes" if any(re.search(rf"\b{k}\b", prof) for k in {f"{y:g} years", f"{lo:g} months"} | {f"{w} years" for w, v in U.items() if v == y}) else ""
        add(a, b, f"job {rel(lo, hi, F['m'], op, .1, .6)}, period {win}{inprof}")
    def pct(lo, hi, op, a, b): add(a, b, "size " + "/".join(dict.fromkeys(rel(lo, hi, x, op) for x in (F["g6"], F["g12"]) if x is not None) or ["unknown"]) + f", share {rel(lo, hi, share, op, .08)}")
    def cnt(lo, hi, op, a, b, raw=""):
        p = " profile yes" if raw and re.search(rf"(?<![\d.,])(?:{raw})(?![\d,]*\d)", prof) else ""
        who = "staff" if re.search(r"\bof\s+(?:your|the|Acme's|its)\s+(?:company's\s+|firm's\s+)?$", t[:a]) else "sales" if SALES_BEFORE.search(t[:a]) or SALES_AFTER.match(t[b:]) else "staff" if STAFF_BEFORE.search(t[:a]) or STAFF_AFTER.match(t[b:]) else ""
        if who: add(a, b, f"{who} {rel(lo, hi, F['s' if who == 'sales' else 'e'], op)}"); return
        add(a, b, f"staff {rel(lo, hi, F['e'], op)}, sales {rel(lo, hi, F['s'], op)}{', job ' + rel(lo, hi, F['m'], op) if op in '=~' and re.search(r'month|tenure', t, re.I) else ''}{p}")
    un = r"(days?|weeks?|fortnights?|months?|quarters?(?!\s+of\b)|years?|decades?)"
    for m in re.finditer(r"\bthree[-\s]quarters\b(?!\s+of\s+a\s+(?:year|thousand|hundred)|\s+(?:ago|into|in\s+(?:the|your|this)\s+(?:job|role|seat|post|chair|position)))", t, re.I):
        if not re.search(r"\b(?:last|past|these|for|after|previous)\s+$", t[:m.start()], re.I): pct(75, 75, "~", *m.span())
    for m in re.finditer(r"\bthree[-\s]quarters\s+of\s+a\s+(thousand|hundred)\b", t, re.I): k = 750 if m[1][0] in "tT" else 75; cnt(k, k, "~", *m.span())
    for m in re.finditer(r"\bhalf[-\s]year\b", t, re.I): timeh(6, 6, _ops(re.sub(r"\b(?:the|this|last|past)\s+$", "", t[:m.start()]), ""), *m.span())
    for m in re.finditer(r"\b(?:first|early|opening)\s+(?:(?:few|couple\s+of|handful\s+of|several|two|three)\s+)?(days|weeks|months)\b", t, re.I):
        add(*m.span(), "job " + ("unknown" if F["m"] is None else "yes" if F["m"] <= (3 if m[1][0] in "dwDW" else 8) else "no"))
    for m in re.finditer(rf"\b(?:between\s+)?({DIG}|\b{WORDNUM}\b)\s*(?:-|–|to|and)\s*({DIG}|\b{WORDNUM}\b)(?=\s+(?:people|staff|employees|reps|SDRs|sellers|salespeople|colleagues))", t, re.I):
        if re.match(r"between", m[0], re.I) or not re.search(r"\band\b", m[0], re.I):
            a_, b_ = wnum(m[1]), wnum(m[2])
            if a_ < b_: cnt(a_, b_, "=", *m.span())
    # ordinals: third month, second year, 14th month
    for m in re.finditer(rf"\b({'|'.join(ORD)}|\d+(?:st|nd|rd|th))\s+(week|month|quarter|year)\b", t, re.I):
        k = ORD.get(m[1].lower()) or int(re.match(r"\d+", m[1])[0]); u = UNIT[m[2].lower()]; timeh((k - 1) * u, k * u, "=", *m.span())
    # durations
    for m in re.finditer(r"\b(?:a\s+quarter|three[-\s]quarters|a\s+third|half)\s+of\s+a\s+year\b", t, re.I):
        k = {"a": 3, "t": 9, "h": 6}[m[0][0].lower()]; k = 4 if "third" in m[0] else k; timeh(k, k, "~", *m.span())
    for m in re.finditer(r"\b(?:the\s+)?(?:better|best|greater)\s+part\s+of\s+a\s+year\b|\bmost\s+of\s+a\s+year\b", t, re.I): timeh(7, 11.5, "=", *m.span())
    for m in re.finditer(rf"\b(half\s+a|half\s+an?)\s+(year|decade)\b", t, re.I): timeh(UNIT[m[2].lower()] / 2, UNIT[m[2].lower()] / 2, _ops(t[:m.start()], ""), *m.span())
    for m in re.finditer(rf"\b(a|one)\s+year\s+and\s+a\s+(half|quarter)\b|\b(a)\s+(?:good\s+|full\s+|whole\s+)?year\s+(or\s+so|or\s+two|or\s+more)\b", t, re.I):
        k = {"half": 18, "quarter": 15}.get((m[2] or "").lower()); r = (k, k) if k else ((12, 24) if "two" in m[0].lower() else (11, 14)); timeh(*r, ">" if "more" in m[0].lower() else _ops(t[:m.start()], ""), *m.span())
    for m in re.finditer(rf"({NUM})[-\s]?(?:and\s+(a\s+half|a\s+quarter|three[-\s]quarters)[-\s])?(?:odd[-\s]|plus[-\s]|\+\s?|or\s+so\s+|and\s+a\s+bit\s+|or\s+more\s+|full\s+|good\s+|short\s+|long\s+|whole\s+|solid\s+|happy\s+|busy\s+|more\s+)?{un}\b", t, re.I):
        lo, hi = span(m[1]); x = {"a half": .5, "a quarter": .25}.get(re.sub(r"\s+", " ", (m[2] or "").lower()), .75 if m[2] else 0); u = UNIT[m[3].lower().rstrip("s")]
        if u == 12 and not x and hi >= 2 and not re.search(r"\b(?:exactly|nearly|almost|under)\s+$", t[:m.start()], re.I): hi += .95
        timeh((lo + x) * u, (hi + x) * u, ">" if re.search(r"plus|\+|or\s+more", m[0], re.I) else "~" if re.search(r"odd|or\s+so|a\s+bit", m[0], re.I) else _ops(t[:m.start()], t[m.end():]), *m.span())
    for m in re.finditer(r"\b(?:a|an|one|the\s+(?:last|past)|this\s+(?:last|past)|last|past|per|every|each)\s+(?:good\s+|full\s+|whole\s+|mere\s+|single\s+|solid\s+)?(day|week|fortnight|month|quarter|year|decade)\b", t, re.I):
        if m[1].lower() == "quarter" and re.match(r"(?:a|an|one)\b", m[0], re.I) and not re.match(r"\s+(?:ago|or\s+(?:so|two))", t[m.end():]): continue
        u = UNIT[m[1].lower()]; timeh(u, u, _ops(t[:m.start()], t[m.end():]), *m.span())
    # shares and percentages
    for m in re.finditer(rf"(\b{WORDNUM}\b|\d+)\s+(?:(?:Acme\s+)?(?:person|employee|colleague|people|employees|colleagues)\s+)?(?:in|out\s+of)\s+(?:every\s+)?(\b{WORDNUM}\b|\d+)\b", t, re.I):
        a, b = wnum(m[1]), wnum(m[2])
        if 0 < a < b and not 1900 < b < 2100: op = _ops(t[:m.start()], ""); add(*m.span(), f"share {rel(100 * a / b, 100 * a / b, share, op, .08)}")
    for m in re.finditer(rf"({NUM})\s?(?:%|per\s?cent\b|percent\b|percentage\s+points?\b)", t, re.I): pct(*span(m[1]), _ops(t[:m.start()], t[m.end():]), *m.span())
    for m in re.finditer(rf"\b(?:(a|one|two|three|four|five)[-\s])?({'|'.join(FR)})s?\b(?!\s+(?:a|an|hour|past|day|week|month|year|time|name|call|thing|party|parties|of\s+(?:January|the\s+month))\b)", t, re.I):
        k = m[2].lower()
        if k != "half" and not m[1]: continue
        v = 100 * FR[k] * {"two": 2, "three": 3, "four": 4, "five": 5}.get((m[1] or "").lower(), 1)
        if v < 100: op = _ops(t[:m.start()], ""); pct(v, v, "~" if op == "=" else op, *m.span())
    for m in re.finditer(r"\b(doubl(?:ed|ing|e)|twice|twofold|tripl(?:ed|ing|e)|threefold|quadrupl(?:ed|ing|e)|halv(?:ed|ing|e))\b(?!\s+(?:figures|digits|check|act|the\s+time))", t, re.I):
        k = m[1].lower(); v = 50 if k[0] == "h" else 100 if k[0] == "d" or k.startswith("tw") else 200 if k.startswith("t") else 300; op = _ops(t[:m.start()], t[m.end():]); pct(v, v, "~" if op == "=" else op, *m.span())
    # counts
    for m in re.finditer(r"\b(single|double|triple|four)[-\s](?:figures?|digits?)\b", t, re.I): cnt(*{"single": (1, 9), "double": (10, 99), "triple": (100, 999), "four": (1000, 9999)}[m[1].lower()], "=", *m.span())
    for m in re.finditer(rf"\b(?:(low|early|mid|middle|high|late|upper)[-\s])?(?:to[-\s]\w+[-\s])?({'|'.join(DEC)})\b", t, re.I):
        d = DEC[m[2].lower()]; o = {None: (0, 9), "low": (0, 4), "early": (0, 4), "mid": (3, 7), "middle": (3, 7)}.get(m[1] and m[1].lower(), (6, 9)); cnt(d + o[0], d + o[1], "=", *m.span())
    for m in re.finditer(r"\b(?:count\w*\s+(?:them\s+)?on\s+(?:one|a\s+single)\s+hand|on\s+(?:the\s+fingers\s+of\s+)?one\s+hand)\b", t, re.I): cnt(1, 5, "=", *m.span())
    for m in re.finditer(r"\b(?:19|20)\d\d\b", t):
        if free(*m.span()) and not re.match(r"\s*(?:people|staff|employees|contacts|rows|records|leads)", t[m.end():]): add(*m.span(), "year profile " + ("yes" if m[0] in prof else "no"))
    for m in re.finditer(NUM, t, re.I):
        lo, hi = span(m[0]); raw = f"{lo:g}|{int(lo):,}" + "".join("|" + w for w, v in [*U.items(), *ORD.items()] if v == lo and v > 1) if lo == hi else ""
        if re.match(r"(?:st|nd|rd|th)\b|[-\s](?:minutes?|mins?|hours?|seconds?)\b|:\d|\s?(?:am|pm)\b", t[m.end():], re.I): continue
        if lo == hi == 1 or (m[0].lower() in ("one", "zero")): continue
        op = _ops(t[:m.start()], t[m.end():])
        if re.match(r"[-\s](?:odd|ish|something|some)\b", t[m.end():], re.I): lo, hi = lo, lo + (9 if lo < 100 else 99)
        cnt(lo, hi, op, *m.span(), raw)
    return out


GENERIC = re.compile(r"(?:CRMs?|CSVs?|SDRs?|BDRs?|AEs?|B2B|B2C|SaaS|HR|IT|ICPs?|KPIs?|ROI|PDFs?|CEOs?|CROs?|CMOs?|VPs?|AI|FAQ|PS|P\\.S|OK|URLs?|RevOps|API|GDPR|English|Q[1-4])$", re.I)
TOOLS = re.compile(r"\b(?:Sales Navigator|LinkedIn|Excel|HubSpot|Hubspot|Salesforce|Outlook|Gmail|Google|Pipedrive|Slack|Zoom|Teams|Apollo|ZoomInfo|Outreach|Salesloft|Notion|Airtable|Lemlist)\b")
STOPCAP = set("i i'm i've i'd i'll monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december acme alex mr ms dr".split())


COMMON = set("it its he she they we you your our my the a an this that these those there here his her their who what when where why how which is are was were do does did can could would will should have has had if as at in on by for from with before after since now once then so but and or not no yes hi hello hey dear thanks thank congrats congratulations best cheers regards sent sales head company team data".split())


def names(t, F):
    out = []; prof = canon(F["prof"], F); desc, fit = describe(F["loc"]); known = [("title", F["title"]), ("place", F["loc"]), ("industry", F["ind"]), ("profile", prof)]
    for m in re.finditer(r"(?<![\w'’])[A-ZÀ-Þ](?:[\w&'’.]|-(?=[A-ZÀ-Þ]))*(?<![.'’])(?:\s+(?:(?:of|and|&|de|la)\s+)?[A-ZÀ-Þ](?:[\w&'’]|-(?=[A-ZÀ-Þ]))*)*", t):
        s = re.sub(r"['’]s$", "", m[0]); start = m.start() == 0 or re.search(r"[.!?:]\s*[\"“]?$", t[:m.start()])
        words = [w for w in (re.sub(r"['’]s$", "", w) for w in re.findall(r"[\w'’&-]+", s)) if w.lower() not in STOPCAP and w.lower() not in ("of", "and", "the", "de", "la")]
        if start and words and words[0].lower() in COMMON: words = words[1:]
        if start and words and words[0] == re.findall(r"[\w'’&-]+", s)[0] and not any(re.search(rf"(?<!\w){re.escape(words[0])}(?!\w)", k[1]) for k in known): words = words[1:]
        words = [w for w in words if not GENERIC.match(w)]
        if not words: continue
        hit = [k for k, v in known if all(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", v, re.I) for w in words)]
        low = " ".join(words).lower(); geo = [w for w in WORDS if w in low and re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low)] if not hit else []
        out.append((m.start() + len(s), "in " + hit[0] if hit else "other place" if geo and not all(g in fit for g in geo) else "in place" if geo and not re.sub("|".join(re.escape(g) for g in sorted(geo, key=len, reverse=True)), "", low).strip() else "tool" if TOOLS.search(s) else "not in facts"))
    return out


def encode(text, r):
    F = r if "prof" in r and "e" in r else facts(r)
    t = canon(re.sub(r"\s+", " ", text.replace("’", "'")).strip(), F)
    marks = {}
    for e, h in quantities(t, F) + names(t, F): marks.setdefault(e, []).append(h)
    for e in sorted(marks, reverse=True): t = t[:e] + " [" + ", ".join(marks[e]) + "]" + t[e:]
    return premise(F), t


if __name__ == "__main__":
    import json, sys
    d = json.load(open("tests/blind_v4/leads.json"))
    print(encode("x", d["Q"])[0]); print(encode("x", d["P"])[0])
    for f in "PQ":
        for x in json.load(open(f"tests/blind_v4/{f}.json")): print(x["label"][:5], "|", encode(x["text"], d[x["lead"]])[1])
