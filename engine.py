"""Tax engine: resident individual below 60, slab-rate income only."""
import json, os
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "rules.json")))

def presumptive_income(turnover, digital):
    """Deemed business income: 6% of digital receipts, 8% of the rest."""
    if not 0 <= digital <= turnover:
        raise ValueError("digital receipts must lie between 0 and turnover")
    cash = turnover - digital
    limit = 30000000 if cash <= 0.05 * turnover else 20000000
    if turnover > limit:
        raise ValueError("turnover above presumptive limit")
    return round(0.06 * digital + 0.08 * cash)

def compute(gross, regime, year="2026-27", salaried=True, deductions=None,
            extra=0, relief=True):
    r = RULES[year]; g = r[regime]; deductions = deductions or {}
    if gross < 0 or extra < 0 or any(v < 0 for v in deductions.values()):
        raise ValueError("amounts must not be negative")
    sd = min(g["standard_deduction"], gross) if salaried else 0
    allowed = sum(min(deductions.get(k, 0), cap) for k, cap in g["caps"].items())
    ti = max(0, gross - sd - allowed - extra)
    if ti > r["surcharge_threshold"]:
        raise ValueError("surcharge cases are not supported")
    trace = [("income", gross), ("standard_deduction", sd), ("deductions", allowed), ("taxable_income", ti)]
    ts = 0
    for lo, hi, rate in g["slabs"]:
        part = rate * max(0, min(ti, hi if hi is not None else ti) - lo)
        if part > 0: trace.append((f"slab_{lo}", part))
        ts += part
    if ti <= g["rebate_limit"]:
        tr = ts - min(ts, g["rebate_max"])
    elif relief and g["marginal_relief"]:
        tr = min(ts, ti - g["rebate_limit"])
    else:
        tr = ts
    total = round(tr * (1 + r["cess"]))
    trace += [("slab_tax", ts), ("after_rebate_or_relief", tr), ("total", total)]
    return {"ti": ti, "slab_tax": ts, "after": tr, "total": total, "trace": trace}
