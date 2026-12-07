"""Pull durations, money amounts and dates out of clauses, with the exact sentence they came from."""
import re
from datetime import date, timedelta
from typing import Optional
import calendar

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "twenty-four": 24, "thirty": 30,
         "thirty-six": 36, "forty": 40, "forty-five": 45, "sixty": 60, "ninety": 90, "180": 180, "365": 365}
UNIT_DAYS = {"day": 1, "week": 7, "month": 30, "year": 365}
DUR = re.compile(r"\b(?P<n>\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|twenty-four|thirty|thirty-six|forty|forty-five|sixty|ninety|180|365)"
                 r"\s*(?:\(\s*\d+\s*\)\s*)?(?:calendar\s+|working\s+|business\s+)?(?P<u>day|week|month|year)s?\b", re.I)

KIND_KW = [
    ("notice", r"\bnotice\b"),
    ("probation", r"probation"),
    ("lock_in", r"lock-?\s?in"),
    ("bond_period", r"\bbond\b|minimum (?:service|tenure|period)"),
    ("payment_days", r"\b(?:invoice|payment|pay|paid|remit)\w*"),
    ("vacate", r"vacate|evict|hand(?:ing)? over (?:the )?(?:possession|premises)"),
    ("non_compete", r"non[- ]?compete|not to (?:directly or indirectly )?engage in|not (?:join|work for|consult for|provide.*services)"),
    ("confidentiality", r"confidential\w*|non[- ]?disclosure"),
    ("exclusivity", r"exclusiv\w*"),
    ("warranty", r"warranty|defect liability"),
    ("term", r"(?:term|duration) of (?:this |the )?(?:agreement|contract|lease|tenancy|engagement)|"
             r"(?:agreement|contract|lease|tenancy|engagement)[^.]{0,40}(?:for a (?:period|term) of|valid for|for a duration)"),
    ("renewal_notice", r"renew"),
]
LABEL_KW = [
    ("bond", r"\bbond\b|liquidated damages|recover\w*|reimburs\w*|training (?:cost|expense)"),
    ("deposit", r"deposit|advance"),
    ("rent", r"\brent\b|rental"),
    ("salary", r"\bctc\b|salary|gross|stipend|compensation|remuneration|package|\blpa\b|per annum"),
    ("liability_cap", r"liabilit\w+|indemnif\w+|aggregate liability"),
    ("fee", r"\bfees?\b|charges|consideration|retainer|project (?:cost|value)"),
    ("penalty", r"penalt\w+|late fee|\bfine\b|damages"),
]

CURRENCY_MAP = {
    "₹": "INR", "rs.": "INR", "rs": "INR", "inr": "INR", "rupees": "INR", "rupee": "INR",
    "$": "USD", "usd": "USD", "us$": "USD", "dollars": "USD", "dollar": "USD",
    "€": "EUR", "eur": "EUR", "euros": "EUR", "euro": "EUR",
    "£": "GBP", "gbp": "GBP", "pounds": "GBP", "pound": "GBP",
    "a$": "AUD", "aud": "AUD",
    "c$": "CAD", "cad": "CAD",
    "s$": "SGD", "sgd": "SGD",
    "aed": "AED", "dirhams": "AED",
    "¥": "JPY", "jpy": "JPY", "cny": "CNY"
}

MONEY = re.compile(
    r"(?P<sym>₹|\$|€|£|¥|\brs\.?|\binr|\busd|\beur|\bgbp|\baud|\bcad|\bsgd|\baed)\s*"
    r"(?P<val>[\d,]+(?:\.\d+)?)\s*"
    r"(?P<mult>lakhs?|lacs?|crores?|k\b|m\b|millions?|billions?)?|"
    r"(?P<val2>[\d,]+(?:\.\d+)?)\s*"
    r"(?P<mult2>lakhs?|lacs?|crores?|k\b|m\b|millions?|billions?)?\s*"
    r"(?P<sym2>₹|\$|€|£|¥|\brs\.?|\binr|\busd|\beur|\bgbp|\baud|\bcad|\bsgd|\baed|"
    r"rupees?|dollars?|euros?|pounds?|\blpa\b)|"
    r"([\d,]{4,})\s*/-",
    re.I
)
MULT = {"lakh": 1e5, "lakhs": 1e5, "lac": 1e5, "lacs": 1e5, "crore": 1e7, "crores": 1e7, "k": 1e3, "m": 1e6, "million": 1e6, "millions": 1e6, "billion": 1e9}

MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
_MN = "jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
DATE_RES = [
    (re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MN})[a-z]*\.?,?\s+(\d{{4}})\b", re.I), "dmy"),
    (re.compile(rf"\b({_MN})[a-z]*\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b", re.I), "mdy"),
    (re.compile(r"\b(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})\b"), "ymd"),
    (re.compile(r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})\b"), "num"),
]


def sentences(text: str):
    """Return (start, end) spans of sentences. Abbreviations/decimals are masked so 'Rs. 5,000' is not split."""
    masked = re.sub(r"(?i)\b(?:rs|no|nos|e\.g|i\.e|inr|approx|dr|mr|mrs|ms)\.", lambda m: m.group(0).replace(".", "\u2024"), text)
    masked = re.sub(r"(?<=\d)\.(?=\d)", "\u2024", masked)
    out = []
    for m in re.finditer(r"[^.!?;\n]+[.!?;]?", masked):
        seg = text[m.start():m.end()]
        if seg.strip():
            lead = len(seg) - len(seg.lstrip())
            trail = len(seg) - len(seg.rstrip())
            out.append((m.start() + lead, m.end() - trail))
    return out


def _num(s: str) -> int:
    return int(s) if s.isdigit() else WORDS[s.lower()]


def _nearest(kws, sent, a, b, before=90, after=30):
    """Pick the keyword group closest to the span [a, b). A keyword just before it beats one just after."""
    bb, bb_d, ba, ba_d = None, 10 ** 6, None, 10 ** 6
    for name, pat in kws:
        lo = max(0, a - before)
        for m in re.finditer(pat, sent[lo:a], re.I):
            d = a - (lo + m.end())
            if d < bb_d:
                bb, bb_d = name, d
        m = re.search(pat, sent[b:b + after], re.I)
        if m and m.start() < ba_d:
            ba, ba_d = name, m.start()
    if bb is not None and (bb_d <= 40 or ba is None):
        return bb
    return ba or bb


def months_of(n: int, unit: str) -> float:
    unit = unit.lower()
    return {"month": n, "year": n * 12, "week": n / 4.345, "day": n / 30}[unit]


def add_duration(start: date, n: int, unit: str) -> date:
    unit = unit.lower()
    if unit in ("month", "year"):
        months = n * (12 if unit == "year" else 1)
        y, m = divmod(start.month - 1 + months, 12)
        y += start.year
        return date(y, m + 1, min(start.day, calendar.monthrange(y, m + 1)[1]))
    return start + timedelta(days=n * (7 if unit == "week" else 1))


def _parse_date(m, mode):
    try:
        g = m.groups()
        if mode == "ymd":
            return date(int(g[0]), int(g[1]), int(g[2]))
        if mode == "dmy":
            return date(int(g[2]), MONTHS[g[1][:3].lower()], int(g[0]))
        if mode == "mdy":
            return date(int(g[2]), MONTHS[g[0][:3].lower()], int(g[1]))
        return date(int(g[2]), int(g[1]), int(g[0]))
    except (ValueError, KeyError):
        return None


def _amount(m):
    val_str = m.group("val") or m.group("val2")
    if val_str:
        v = float(val_str.replace(",", "").strip(".") or 0)
        mult_str = (m.group("mult") or m.group("mult2") or "").lower()
        return v * MULT.get(mult_str, 1)
    if m.group(5):  # ([\d,]{4,})\s*/-
        return float(m.group(5).replace(",", ""))
    return 0.0


def _currency(m):
    sym_str = (m.group("sym") or m.group("sym2") or "INR").lower().strip(".")
    return CURRENCY_MAP.get(sym_str, "INR")


def _is_inside_placeholder(sent: str, start_idx: int, end_idx: int) -> bool:
    """Check if a match falls inside instructional brackets like [Start Date, e.g., 1st May 2026] or after e.g."""
    for bm in re.finditer(r"\[.*?\]", sent):
        if bm.start() <= start_idx and end_idx <= bm.end():
            return True
    prefix = sent[max(0, start_idx - 35):start_idx]
    if re.search(r"(?i)\b(?:e\.g\.|eg\b|for example|example:?)\s*$", prefix) or re.search(r"(?i)\b(?:e\.g\.|eg\b|for example)", prefix):
        return True
    return False


def extract_facts(clauses):
    facts = {k: [] for k in ["notice", "probation", "lock_in", "bond_period", "payment_days", "vacate", "non_compete", "confidentiality", "exclusivity", "warranty", "term", "renewal_notice"]}
    money, dates = [], []
    full = " ".join(c["text"] for c in clauses)
    for c in clauses:
        text = c["text"]
        for s, e in sentences(text):
            sent = text[s:e]
            for m in DUR.finditer(sent):
                if _is_inside_placeholder(sent, m.start(), m.end()):
                    continue
                context_lo = max(0, s + m.start() - 60)
                context_hi = min(len(text), s + m.end() + 120)
                ctx = text[context_lo:context_hi]
                if re.search(r"non[- ]?compete|not (?:to )?(?:directly or indirectly )?engage in|not (?:to )?(?:join|work for|consult for|compete)", ctx, re.I):
                    kind = "non_compete"
                elif re.search(r"confidential\w*|non[- ]?disclosure", ctx, re.I):
                    kind = "confidentiality"
                elif re.search(r"exclusiv\w*", ctx, re.I):
                    kind = "exclusivity"
                elif re.search(r"warranty|defect liability", ctx, re.I):
                    kind = "warranty"
                else:
                    kind = _nearest(KIND_KW, ctx, s + m.start() - context_lo, s + m.end() - context_lo)
                if not kind:
                    continue
                n, unit = _num(m.group("n")), m.group("u").lower()
                facts[kind].append({"days": n * UNIT_DAYS[unit], "n": n, "unit": unit, "clause_id": c["id"],
                                    "start": s, "end": e, "quote": sent})
            for m in MONEY.finditer(sent):
                if _is_inside_placeholder(sent, m.start(), m.end()):
                    continue
                context_lo = max(0, s + m.start() - 90)
                context_hi = min(len(text), s + m.end() + 30)
                clause_ctx = text[context_lo:context_hi]
                label = _nearest(LABEL_KW, clause_ctx, s + m.start() - context_lo, s + m.end() - context_lo, before=90, after=30)
                low = sent.lower()
                period = "annual" if re.search(r"per annum|p\.a|annual|\bctc\b|\blpa\b", low) else \
                         "monthly" if re.search(r"per month|monthly|p\.m|/month|a month", low) else None
                money.append({"label": label or "other", "amount": _amount(m), "currency": _currency(m), "period": period,
                              "clause_id": c["id"], "start": s, "end": e, "quote": sent})
            low = sent.lower()
            if re.search(r"effective|commenc|joining|start|begin|w\.e\.f|entered into as of", low):
                kind = "start"
                source_label = "Effective Date"
            elif re.search(r"deliver|draft|milestone|deploy|submission|complete by|finish by", low):
                kind = "milestone"
                source_label = "Milestone / Delivery Deadline"
            elif re.search(r"due|payable|invoice|billing", low):
                kind = "due"
                source_label = "Payment Due Date"
            elif re.search(r"terminat|expir|conclud|until|till|valid up to", low):
                kind = "end"
                source_label = "Agreement Expiration Date"
            elif re.search(r"renew|auto-renew", low):
                kind = "renew"
                source_label = "Renewal Date"
            else:
                kind = "date"
                source_label = f"{c.get('title') or 'Contract'} Date"
            for rx, mode in DATE_RES:
                for m in rx.finditer(sent):
                    if _is_inside_placeholder(sent, m.start(), m.end()):
                        continue
                    d = _parse_date(m, mode)
                    if d:
                        dates.append({"kind": kind, "source_label": source_label, "date": d.isoformat(), "clause_id": c["id"],
                                      "start": s, "end": e, "quote": sent})
    flags = {
        "prorata": bool(re.search(r"pro[- ]?rata|proportionate", full, re.I)),
        "auto_renew": bool(re.search(r"auto-?\s?renew|renew\w*\s+automatically|automatic\w*\s+(?:renew|extend)", full, re.I)),
    }
    return {**facts, "money": money, "dates": dates, "flags": flags}


def first_amount(facts, label):
    for m in facts["money"]:
        if m["label"] == label:
            return m
    return None


def monthly_salary(facts):
    m = first_amount(facts, "salary")
    if not m:
        return None
    amt = m["amount"]
    if m["period"] == "annual" or (m["period"] is None and amt >= 300000):
        return amt / 12
    return amt


def max_days(facts, kind):
    return max((f["days"] for f in facts[kind]), default=None)


def max_months(facts, kind):
    return max((months_of(f["n"], f["unit"]) for f in facts[kind]), default=None)


def inr(n) -> str:
    return format_curr(n, "INR")


def format_curr(n, currency="INR") -> str:
    if n is None:
        return ""
    curr = (currency or "INR").upper()
    n = int(round(n))
    sign = "-" if n < 0 else ""
    val = abs(n)
    if curr in ("INR", "₹", "RS", "RS."):
        s = str(val)
        if len(s) > 3:
            head, tail = s[:-3], s[-3:]
            s = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail
        return f"{sign}₹{s}"
    sym = {"USD": "$", "EUR": "€", "GBP": "£", "AUD": "A$", "CAD": "C$", "SGD": "S$", "AED": "AED ", "JPY": "¥"}.get(curr, f"{curr} ")
    return f"{sign}{sym}{val:,}"


def build_deadlines(facts, start_date: Optional[date], today: Optional[date] = None):
    """Deadlines with real dates (from the text or from the start date) plus relative ones still waiting for a start date."""
    today = today or date.today()
    LAB = {
        "start": "Effective Date",
        "milestone": "Milestone / Delivery Deadline",
        "end": "Agreement Expiration Date",
        "due": "Payment Due Date",
        "renew": "Renewal Date",
        "date": "Milestone Date"
    }
    dated, relative = [], []
    for d in facts["dates"]:
        lbl = d.get("source_label") or LAB.get(d["kind"], "Milestone Date")
        dated.append({"label": lbl, "date": d["date"], "source": d["quote"], "clause_id": d["clause_id"]})
    if start_date is None:
        starts = [d for d in facts["dates"] if d["kind"] == "start"]
        if starts:
            start_date = date.fromisoformat(starts[0]["date"])

    def add(label, fact):
        if start_date:
            due = add_duration(start_date, fact["n"], fact["unit"])
            dated.append({"label": label, "date": due.isoformat(), "source": fact["quote"], "clause_id": fact["clause_id"]})
        else:
            relative.append({"label": label, "when": f"{fact['n']} {fact['unit']}{'s' if fact['n'] != 1 else ''} after start date", "source": fact["quote"], "clause_id": fact["clause_id"]})

    if facts.get("non_compete"):
        add("Non-Compete Restriction Ends", max(facts["non_compete"], key=lambda f: f["days"]))
    if facts.get("confidentiality"):
        add("Confidentiality Obligation Expires", max(facts["confidentiality"], key=lambda f: f["days"]))
    if facts.get("exclusivity"):
        add("Exclusivity Period Ends", max(facts["exclusivity"], key=lambda f: f["days"]))
    if facts.get("warranty"):
        add("Warranty Period Ends", max(facts["warranty"], key=lambda f: f["days"]))
    if facts.get("probation"):
        add("Probation Period Ends", facts["probation"][0])
    if facts.get("lock_in"):
        add("Lock-in Period Ends", max(facts["lock_in"], key=lambda f: f["days"]))
    if facts.get("bond_period"):
        add("Service Bond Commitment Ends", max(facts["bond_period"], key=lambda f: f["days"]))
    if facts.get("term"):
        term = facts["term"][0]
        add("Contract Term Ends", term)
        if facts.get("flags", {}).get("auto_renew") and start_date:
            end = add_duration(start_date, term["n"], term["unit"])
            rn = facts["renewal_notice"][0]["days"] if facts.get("renewal_notice") else 30
            dated.append({"label": "Last Day to Stop Auto-Renewal", "date": (end - timedelta(days=rn)).isoformat(),
                          "source": term["quote"], "clause_id": term["clause_id"]})
    seen, out = set(), []
    for d in sorted(dated, key=lambda x: x["date"]):
        key = (d["label"], d["date"])
        if key in seen:
            continue
        seen.add(key)
        d["days_left"] = (date.fromisoformat(d["date"]) - today).days
        out.append(d)
    return {"dated": out, "relative": relative, "start_date": start_date.isoformat() if start_date else None}

